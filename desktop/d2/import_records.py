"""Validate and import copied D1 and portable ZIP records without writing to them."""

from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import uuid

import container_app as product
from active_job import revision_key


JSON_LIMIT = 64 << 20
LOT_NAMESPACE = uuid.UUID('54487495-f044-4a27-848b-54e53a5d115b')
IMPORT_ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError,
                 AssertionError, ArithmeticError, RecursionError)


def reject_constant(token):
    raise ValueError('Số không hợp lệ trong JSON: ' + token)


def read_json(data):
    if len(data) > JSON_LIMIT:
        raise ValueError('Tệp JSON vượt quá 64 MB.')
    if isinstance(data, bytes):
        data = data.decode('utf-8-sig')
    return json.loads(data, object_pairs_hook=product.unique_fields, parse_constant=reject_constant)


def path_info(path):
    entry = path.lstat()
    if stat.S_ISLNK(entry.st_mode) or (getattr(entry, 'st_file_attributes', 0)
                                      & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError('Chỉ dùng thư mục và tệp cục bộ, không dùng liên kết.')
    return entry


def local_folder(value):
    folder = Path(os.path.abspath(value))
    if os.name == 'nt':
        if not re.fullmatch('[A-Za-z]:', folder.drive):
            raise ValueError('Chọn thư mục bản sao trên ổ đĩa cục bộ.')
        import ctypes
        if ctypes.windll.kernel32.GetDriveTypeW(folder.anchor) not in (2, 3, 5, 6):
            raise ValueError('Chọn thư mục bản sao trên ổ đĩa cục bộ.')
    for component in reversed((folder, *folder.parents)):
        if not stat.S_ISDIR(path_info(component).st_mode):
            raise ValueError('Chọn thư mục chứa bản sao hồ sơ.')
    return folder


def read_record(path):
    if not stat.S_ISREG(path_info(path).st_mode):
        raise ValueError('Chọn tệp JSON thông thường.')
    with path.open('rb') as source:
        obj = read_json(source.read(JSON_LIMIT + 1))
    if not isinstance(obj, dict):
        raise ValueError('Tệp không chứa hồ sơ JSON.')
    return obj


def timestamp(value):
    time = datetime.fromisoformat(value)
    if time.tzinfo is None:
        raise ValueError('Thời điểm lưu thiếu múi giờ.')
    return time.astimezone(timezone.utc).isoformat(timespec='milliseconds')


def file_timestamp(path):
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec='milliseconds')


def validate_job(job):
    if not isinstance(job.get('job_id'), str) or not job['job_id'] or len(job['job_id']) > 512:
        raise ValueError('Mã dữ liệu đầu vào không hợp lệ.')
    product.checks.validate_job(job)
    product.compatible_job_rows(job)


def validate_bundle(bundle):
    if bundle['format'] != 'packing-m1':
        raise ValueError('Định dạng phương án cũ không được hỗ trợ.')
    job, run, plan = bundle['job'], bundle['run'], bundle['plan']
    validate_job(job)
    run_id = run['run_id']
    if not isinstance(run_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', run_id):
        raise ValueError('Mã lần tính không hợp lệ.')
    if run['kind'] != 'RunRecord' or plan['kind'] != 'Plan':
        raise ValueError('Hồ sơ lần tính thiếu bản ghi Run hoặc Plan.')
    timestamp(run['ended_at'])
    product.validate_result_snapshot(job, run, plan, run_id)
    units = {unit['uid']: unit['cargo_type_id'] for unit in job['cargo_units']}
    masses = {item['cargo_type_id']: Decimal(item['gross_mass_kg']) for item in job['cargo_types']}
    placed = plan['placements']
    return {
        'ok': True, 'run_state': run['run_state'], 'run_id': run_id, 'bundle': bundle,
        'units': len(placed), 'target_units': len(job['goal']['target_uids']),
        'mass_kg': format(sum(masses[units[item['uid']]] for item in placed), '.3f'),
    }


def d1_files(folder):
    return set(folder.glob('*.json'))


def legacy_files(folder):
    paths = d1_files(folder)
    for relative in ('inputs', 'app/local-runs', 'app/local-runs/inputs'):
        candidate = folder / relative
        try:
            candidate = local_folder(candidate)
        except FileNotFoundError:
            continue
        except ValueError:
            paths.add(candidate)
        else:
            paths.update(d1_files(candidate))
    return paths


def report_for(folder, files, store, load, apply_record, conflict):
    report = {'imported': 0, 'skipped': 0, 'conflicts': 0, 'files': []}
    records = []

    def add(path, status, message):
        field = 'conflicts' if status == 'conflict' else 'imported' if status == 'imported' else 'skipped'
        report[field] += 1
        report['files'].append({
            'file': path.relative_to(folder).as_posix(), 'status': status, 'message': message,
        })

    for path in sorted(files):
        try:
            records.append((path, load(path)))
        except IMPORT_ERRORS as exc:
            add(path, 'invalid', 'Không đọc được hồ sơ: ' + (str(exc) or 'dữ liệu không đạt kiểm tra.'))

    # Portable histories can contain several versions. Apply the oldest source
    # revision first so that only the latest imported one becomes the draft.
    records.sort(key=lambda item: item[1]['source_revision'])
    for path, record in records:
        try:
            with store.transaction(write=True):
                changed = apply_record(store, record, conflict)
            if changed:
                add(path, 'imported', 'Đã nhập hồ sơ.')
            else:
                add(path, 'duplicate', 'Hồ sơ đã có trong thư viện.')
        except conflict as exc:
            add(path, 'conflict', str(exc))
        except IMPORT_ERRORS as exc:
            add(path, 'invalid', 'Không nhập được hồ sơ: ' + (str(exc) or 'dữ liệu không đạt kiểm tra.'))
    report['files'].sort(key=lambda entry: entry['file'])
    return {'report': report}


def read_d1(path):
    record = read_record(path)
    id = record['id']
    if not isinstance(id, str) or not re.fullmatch('[0-9a-f]{32}', id) or path.stem != id:
        raise ValueError('Tên tệp và mã lô D1 không khớp.')
    name = record['name']
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 120:
        raise ValueError('Tên lô D1 không hợp lệ.')
    result = record['result']
    job = product.FIXTURE
    if result is not None:
        checked = validate_bundle(result['bundle'])
        if (result['ok'] is not True or result['run_id'] != checked['run_id']
                or result['units'] != checked['units'] or result['target_units'] != checked['target_units']
                or Decimal(result['mass_kg']) != Decimal(checked['mass_kg'])
                or result['run_state'] != checked['run_state']):
            raise ValueError('Thông tin tóm tắt không khớp bản ghi phương án D1.')
        if result['bundle']['job'] != job:
            raise ValueError('Đầu vào của phương án không khớp mẫu D1.')
    return {
        'id': id, 'name': name.strip(), 'result': result, 'job': job,
        'created': timestamp(record['created_utc']), 'updated': file_timestamp(path),
        'fingerprint': hashlib.sha256(product.canonical(record)).hexdigest(), 'source_revision': 0,
    }


def apply_d1(store, record, conflict):
    id = record['id']
    known = store.db.execute('SELECT d1_fingerprint FROM lots WHERE id = ?', (id,)).fetchone()
    if known:
        if known['d1_fingerprint'] == record['fingerprint']:
            return False
        raise conflict('Cùng mã lô D1 nhưng nội dung khác. Thư viện và tệp nguồn vẫn nguyên vẹn.')
    result = record['result']
    if result and store.db.execute('SELECT 1 FROM runs WHERE id = ?', (result['run_id'],)).fetchone():
        raise conflict('Mã lần tính D1 đã thuộc một lô khác trong thư viện.')
    store.add_lot(id, record['name'], record['job'], record['created'], record['updated'],
                  fingerprint=record['fingerprint'])
    if result:
        created = timestamp(result['bundle']['run']['ended_at'])
        store.add_run(id, 1, result['run_id'], result, created)
    return True


def import_d1(store, path, conflict):
    if path:
        folder = local_folder(path)
    else:
        path = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D1' / 'data' / 'lots'
        try:
            folder = local_folder(path)
        except FileNotFoundError:
            return report_for(path, set(), store, read_d1, apply_d1, conflict)
    return report_for(folder, d1_files(folder), store, read_d1, apply_d1, conflict)


def read_legacy(path):
    obj = read_record(path)
    result = None
    if obj.get('format') == 'packing-m1':
        result = validate_bundle(obj)
        job = obj['job']
    elif obj.get('kind') == 'Job':
        job = obj
        validate_job(job)
    elif set(obj) == {'job', 'known'}:
        job = obj['job']
        validate_job(job)
        if obj['known'].get(revision_key(job)) != job['job_hash']:
            raise ValueError('Mã bản nháp không khớp sổ phiên bản của bản ZIP.')
    else:
        raise ValueError('Cần tệp Job hoặc hồ sơ phương án có đủ Job, Run và Plan.')
    created = timestamp(result['bundle']['run']['ended_at']) if result else file_timestamp(path)
    stem = path.stem
    if stem == 'active' or re.fullmatch(r'[0-9a-f]{64}', stem):
        stem = job['job_id']
    return {'job': job, 'name': stem[:120], 'result': result, 'created': created,
            'source_revision': job['job_revision']}


def apply_legacy(store, record, conflict):
    job, result = record['job'], record['result']
    id = uuid.uuid5(LOT_NAMESPACE, job['job_id']).hex
    existing = store.db.execute('SELECT * FROM lots WHERE id = ?', (id,)).fetchone()
    if existing and existing['legacy_job_id'] != job['job_id']:
        raise conflict('Mã hồ sơ nguồn đã thuộc lô khác trong thư viện.')
    known_run = None
    if result:
        known_run = store.db.execute('SELECT * FROM runs WHERE id = ?', (result['run_id'],)).fetchone()
        if known_run and (known_run['lot_id'] != id or read_json(known_run['result']) != result):
            raise conflict('Cùng mã lần tính nhưng nội dung khác. Hãy đối chiếu tệp nguồn.')
    known_input = store.db.execute(
        'SELECT * FROM input_versions WHERE lot_id = ? AND legacy_revision = ?', (id, job['job_revision'])
    ).fetchone()
    added_input = known_input is None
    if known_input:
        if read_json(known_input['job']) != job:
            raise conflict('Cùng mã và phiên bản đầu vào nhưng nội dung khác. Hãy đối chiếu tệp nguồn.')
        version = known_input['version']
    elif existing:
        version = add_legacy_input(store, id, existing, record)
    else:
        created = record['created']
        store.add_lot(id, record['name'], job, created, created, legacy=True)
        version = 1
    if result and not known_run:
        store.add_run(id, version, result['run_id'], result, record['created'])
        store.db.execute('UPDATE lots SET updated_utc = MAX(updated_utc, ?) WHERE id = ?',
                         (record['created'], id))
        return True
    return added_input


def add_legacy_input(store, id, existing, record):
    version = store.db.execute('SELECT MAX(version) FROM input_versions WHERE lot_id = ?', (id,)).fetchone()[0] + 1
    source_revision = record['source_revision']
    store.db.execute('INSERT INTO input_versions VALUES (?, ?, ?, ?)',
                     (id, version, product.canonical(record['job']).decode('utf-8'), source_revision))
    current_source = store.db.execute(
        'SELECT legacy_revision FROM input_versions WHERE lot_id = ? AND version = ?',
        (id, existing['draft_version']),
    ).fetchone()['legacy_revision']
    if current_source is not None and source_revision > current_source:
        store.db.execute(
            """UPDATE lots SET draft_version = ?, revision = revision + 1,
                updated_utc = MAX(updated_utc, ?) WHERE id = ?""", (version, record['created'], id),
        )
    return version


def import_legacy(store, path, conflict):
    folder = local_folder(path)
    return report_for(folder, legacy_files(folder), store, read_legacy, apply_legacy, conflict)
