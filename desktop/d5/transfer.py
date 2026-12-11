"""Versioned, local transfer and additive recovery for the SQLite lot library."""

from contextlib import closing
from decimal import Decimal
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
import tempfile

if not Path(__file__).with_name('result_view.py').is_file():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'd4'))
import result_view

from import_records import IMPORT_ERRORS, JSON_LIMIT, local_folder, path_info, timestamp, validate_job

storage = result_view.storage
product = result_view.product
LOT_FORMAT = 'container-lab-lot'
BACKUP_FORMAT = 'container-lab-library'
EXTENSIONS = {LOT_FORMAT: '.cllot', BACKUP_FORMAT: '.clbackup'}
VERSION = 1
MAX_LOTS = 2048
MAX_RECORDS = 20_000
MAX_NODES = 750_000
MAX_DEPTH = 32
MAX_INTEGER = (1 << 63) - 1

LOT_FIELDS = ('id', 'name', 'created_utc', 'updated_utc', 'revision', 'draft_version',
              'd1_fingerprint', 'legacy_job_id')
INPUT_FIELDS = ('version', 'job', 'legacy_revision')
RUN_FIELDS = ('id', 'input_version', 'request_revision', 'created_utc', 'ok', 'result')
FAILURE_FIELDS = frozenset({
    'status', 'job_id', 'job_revision', 'job_hash', 'reason', 'outside', 'outside_reasons', 'checks',
    'run', 'rejected_plan', 'solver_options', 'search_attempts', 's02_per_uid', 'native_certificate',
    'native_result', 'error',
})


def require(condition):
    if not condition:
        raise ValueError('Nội dung tệp không khớp cấu trúc hoặc hồ sơ đã lưu.')


def integer(value, minimum=1):
    return type(value) is int and minimum <= value <= MAX_INTEGER


def fields(value, names):
    require(type(value) is dict and value.keys() == set(names))


def text(value, maximum, minimum=1):
    return type(value) is str and minimum <= len(value) <= maximum and '\x00' not in value


def bounded_tree(root):
    stack = [(iter((root,)), 0)]
    nodes = 0
    while stack:
        items, depth = stack[-1]
        for value in items:
            nodes += 1
            require(nodes <= MAX_NODES and depth <= MAX_DEPTH)
            if type(value) is dict:
                require(all(text(key, 512) for key in value))
                stack.append((iter(value.values()), depth + 1))
                break
            if type(value) is list:
                require(len(value) <= MAX_RECORDS)
                stack.append((iter(value), depth + 1))
                break
            if type(value) is str:
                require(text(value, 4 << 20, minimum=0))
                value.encode('utf-8')  # Also rejects unpaired JSON surrogates.
            elif type(value) is float:
                require(math.isfinite(value))
            elif type(value) is int:
                require(-MAX_INTEGER - 1 <= value <= MAX_INTEGER)
        else:
            stack.pop()


def check_result(row, job):
    result = row['result']
    require(type(result) is dict and result['ok'] is row['ok'])
    run_id, state = row['id'], result['run_state']
    require(result.get('run_id', run_id) == run_id)
    source = {key: job[key] for key in ('job_id', 'job_revision', 'job_hash')}
    require(all(key not in result or product.canonical(result[key]) == product.canonical(expected)
                for key, expected in source.items()))

    if row['ok']:
        allowed = {'ok', 'run_state', 'run_id', 'bundle', 'units', 'target_units', 'mass_kg'}
        require(result.keys() <= allowed and result['run_id'] == run_id)
        bundle = result['bundle']
        require(type(bundle) is dict and product.canonical(bundle['job']) == product.canonical(job))
        run = bundle['run']
        plan = bundle['plan']
        require(state in ('COMPLETED', 'TIMEOUT') and run['run_state'] == state)
        check_run_link(run, source, run_id)
        require(product.canonical(plan['source']) == product.canonical(dict(source, run_id=run_id)))
        require(type(plan['placements']) is list and type(plan['unplaced']) is list
                and len(plan['placements']) + len(plan['unplaced']) == len(job['cargo_units']))
        require(type(plan['checks']) is list and len(plan['checks']) <= 32
                and all(type(check['required']) is bool for check in plan['checks']))
        checked = result_view.validate_bundle(bundle)
        for key in ('units', 'target_units'):
            require(integer(result[key], minimum=0) and result[key] == checked[key])
        require(text(result['mass_kg'], 40) and Decimal(result['mass_kg']) == Decimal(checked['mass_kg']))
        return

    require(result.keys() <= FAILURE_FIELDS | {'ok', 'run_id', 'run_state'}
            and state in ('FAILED', 'TIMEOUT', 'CANCELED', 'ERROR'))
    require(all(key not in result or text(result[key], 32_768, minimum=0)
                for key in ('reason', 'status', 'error')))
    targets = set(job['goal']['target_uids'])
    if 'outside' in result:
        outside = result['outside']
        require(type(outside) is list and len(outside) == len(set(outside)) and set(outside) <= targets)
    if 'outside_reasons' in result:
        reasons = result['outside_reasons']
        require(type(reasons) is dict and reasons.keys() <= targets
                and all(reason in result_view.OMISSION_LABELS for reason in reasons.values()))
    if 'checks' in result:
        require(type(result['checks']) is list and len(result['checks']) <= 32
                and all(type(check) is dict and text(check['id'], 32) and text(check['status'], 32)
                        for check in result['checks']))
    if 'run' in result:
        check_run_link(result['run'], source, run_id)
    if 'rejected_plan' in result:
        plan = result['rejected_plan']
        require('run' in result and plan['kind'] == 'Plan'
                and product.canonical(plan['source']) == product.canonical(dict(source, run_id=run_id))
                and plan['plan_hash'] == product.checks.digest(plan, 'Plan'))


def check_run_link(run, source, run_id):
    require(run['kind'] == 'RunRecord' and run['run_id'] == run_id
            and product.canonical(run['job_ref']) == product.canonical(source))
    timestamp(run['started_at'])
    timestamp(run['ended_at'])


def check_lot(snapshot):
    fields(snapshot, ('lot', 'inputs', 'runs'))
    lot = snapshot['lot']
    fields(lot, LOT_FIELDS)
    require(type(lot['id']) is str and re.fullmatch(r'[0-9a-f]{32}', lot['id']))
    storage.name_for_lot(lot['name'])
    require(text(lot['name'], 120) and lot['name'] == lot['name'].strip())
    for key in ('created_utc', 'updated_utc'):
        require(text(lot[key], 64))
        timestamp(lot[key])
    require(integer(lot['revision']) and integer(lot['draft_version']))
    fingerprint, legacy = lot['d1_fingerprint'], lot['legacy_job_id']
    require(fingerprint is None or (type(fingerprint) is str and re.fullmatch(r'[0-9a-f]{64}', fingerprint)))
    require(legacy is None or text(legacy, 512))
    require(fingerprint is None or legacy is None)
    inputs, runs = snapshot['inputs'], snapshot['runs']
    require(type(inputs) is list and inputs and type(runs) is list)
    versions, legacy_versions = {}, set()
    for version, item in enumerate(inputs, 1):
        fields(item, INPUT_FIELDS)
        require(type(item['version']) is int and item['version'] == version)
        job = item['job']
        require(type(job) is dict)
        validate_job(job)
        require(job['job_hash'] == product.checks.digest(job, 'Job'))
        versions[version] = job
        revision = item['legacy_revision']
        if revision is not None:
            require(integer(revision, minimum=0) and revision not in legacy_versions
                    and job['job_id'] == legacy and job['job_revision'] == revision)
            legacy_versions.add(revision)
    require(lot['draft_version'] in versions and (legacy is None or legacy_versions))
    for run in runs:
        fields(run, RUN_FIELDS)
        require(type(run['id']) is str and re.fullmatch(r'[A-Za-z0-9_-]{1,128}', run['id']))
        require(integer(run['input_version']) and run['input_version'] in versions)
        revision = run['request_revision']
        require(revision is None or (integer(revision) and revision <= lot['revision']))
        require(type(run['ok']) is bool and text(run['created_utc'], 64))
        timestamp(run['created_utc'])
        check_result(run, versions[run['input_version']])


def check_package(package, kind):
    fields(package, ('format', 'version', 'lots'))
    if package['format'] != kind or type(package['version']) is not int or package['version'] != VERSION:
        raise ValueError('Tệp không đúng loại hoặc dùng phiên bản chưa được hỗ trợ.')
    lots = package['lots']
    require(type(lots) is list and len(lots) <= MAX_LOTS and (kind != LOT_FORMAT or len(lots) == 1))
    bounded_tree(package)
    lot_ids, run_ids, legacy_keys = set(), set(), set()
    count = 0
    for snapshot in lots:
        check_lot(snapshot)
        lot = snapshot['lot']
        count += len(snapshot['inputs']) + len(snapshot['runs'])
        require(count <= MAX_RECORDS and lot['id'] not in lot_ids)
        lot_ids.add(lot['id'])
        if lot['legacy_job_id'] is not None:
            require(lot['legacy_job_id'] not in legacy_keys)
            legacy_keys.add(lot['legacy_job_id'])
        for run in snapshot['runs']:
            require(run['id'] not in run_ids)
            run_ids.add(run['id'])


def transfer_path(data, path, kind):
    requested = Path(path)
    if not requested.is_absolute() or requested.suffix.lower() != EXTENSIONS[kind]:
        raise ValueError('Chọn tệp cục bộ có đuôi ' + EXTENSIONS[kind] + '.')
    if ':' in requested.name or re.fullmatch(
            r'(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?', requested.name, re.I):
        raise ValueError('Tên tệp đã chọn không hợp lệ.')
    folder = local_folder(requested.parent)
    protected = [data.resolve()]
    if os.name == 'nt' and os.environ.get('LOCALAPPDATA'):
        appdata = Path(os.environ['LOCALAPPDATA'])
        protected.extend((appdata / folder_name).resolve() for folder_name in (
            'ContainerLabDesktop-D1', 'ContainerLabDesktop-D2',
        ))
    if any(folder == root or root in folder.parents for root in protected):
        raise ValueError('Chọn nơi lưu bên ngoài thư mục cài đặt và dữ liệu của ứng dụng.')
    return folder / requested.name


def regular_file(path):
    info = path_info(path)
    if not stat.S_ISREG(info.st_mode):
        raise ValueError('Chọn một tệp thông thường trên ổ đĩa cục bộ.')
    return info


def file_token(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def read_package(path, kind):
    original = file_token(regular_file(path))
    with path.open('rb') as source:
        if original != file_token(os.fstat(source.fileno())):
            raise ValueError('Tệp đã thay đổi. Hãy chọn lại tệp.')
        try:
            package = storage.read_json(source.read(JSON_LIMIT + 1))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError('Tệp không đọc được hoặc chưa đầy đủ. Hãy chọn lại bản đã xuất từ Container Lab.') from exc
        if original != file_token(os.fstat(source.fileno())):
            raise ValueError('Tệp đã thay đổi. Hãy chọn lại tệp.')
    check_package(package, kind)
    return package, original


def write_package(path, kind, package):
    check_package(package, kind)
    content = product.canonical(package)
    if len(content) > JSON_LIMIT:
        raise ValueError('Tệp JSON vượt quá 64 MB.')
    original = None
    try:
        _, original = read_package(path, kind)
    except FileNotFoundError:
        pass

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.container-lab-', suffix='.tmp',
                                         delete=False) as output:
            temp_path = Path(output.name)
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
        if original is None:
            # Publish only if there is still no file at the destination.
            if os.name == 'nt':
                os.rename(temp_path, path)
            else:
                os.link(temp_path, path)
        else:
            if original != file_token(regular_file(path)):
                raise ValueError('Tệp đã thay đổi. Hãy chọn lại tệp.')
            os.replace(temp_path, path)
    finally:
        if temp_path:
            temp_path.unlink(missing_ok=True)


class CaptureBudget:
    """Limit SQLite reads before accumulating a decoded snapshot."""

    def __init__(self):
        self.records = 0
        self.bytes = 0

    def decode(self, raw):
        self.records += 1
        self.bytes += len(raw.encode('utf-8'))
        require(self.records <= MAX_RECORDS and self.bytes <= JSON_LIMIT)
        return storage.read_json(raw)


def capture_lot(store, id, budget):
    lot = dict(store.lot_row(id))
    inputs = []
    for row in store.db.execute(
            'SELECT version, job, legacy_revision FROM input_versions WHERE lot_id = ? ORDER BY version',
            (id,)):
        inputs.append({'version': row['version'], 'job': budget.decode(row['job']),
                       'legacy_revision': row['legacy_revision']})
    runs = []
    for row in store.db.execute(
            'SELECT id, input_version, request_revision, created_utc, ok, result '
            'FROM runs WHERE lot_id = ? ORDER BY sequence', (id,)):
        run = dict(row)
        run['ok'] = bool(run['ok'])
        run['result'] = budget.decode(run['result'])
        runs.append(run)
    return {'lot': lot, 'inputs': inputs, 'runs': runs}


def capture(store, kind, id):
    with store.transaction():
        if kind == LOT_FORMAT:
            ids = [id]
        else:
            ids = [row[0] for row in store.db.execute('SELECT id FROM lots ORDER BY id LIMIT ?', (MAX_LOTS + 1,))]
            require(len(ids) <= MAX_LOTS)
        budget = CaptureBudget()
        lots = [capture_lot(store, lot_id, budget) for lot_id in ids]
    return {'format': kind, 'version': VERSION, 'lots': lots}


def add_lot(store, snapshot):
    lot = snapshot['lot']
    id = lot['id']
    legacy = lot['legacy_job_id']
    if legacy is not None and store.db.execute('SELECT 1 FROM lots WHERE legacy_job_id = ?', (legacy,)).fetchone():
        raise storage.Conflict('Mã hồ sơ nguồn đã thuộc một lô khác trong thư viện.')
    for run in snapshot['runs']:
        if store.db.execute('SELECT 1 FROM runs WHERE id = ?', (run['id'],)).fetchone():
            raise storage.Conflict('Mã lần tính đã thuộc một lô khác trong thư viện.')
    store.db.execute('INSERT INTO lots VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                     tuple(lot[key] for key in LOT_FIELDS))
    for item in snapshot['inputs']:
        store.db.execute('INSERT INTO input_versions VALUES (?, ?, ?, ?)',
                         (id, item['version'], storage.encode(item['job']), item['legacy_revision']))
    for run in snapshot['runs']:
        store.add_run(id, run['input_version'], run['id'], run['result'], run['created_utc'], run['request_revision'])


def merge(store, package):
    inserted = skipped = 0
    with store.transaction(write=True):
        for snapshot in package['lots']:
            id = snapshot['lot']['id']
            if store.db.execute('SELECT 1 FROM lots WHERE id = ?', (id,)).fetchone():
                current = capture_lot(store, id, CaptureBudget())
                if product.canonical(current) != product.canonical(snapshot):
                    raise storage.Conflict('Cùng mã lô nhưng dữ liệu khác. Thư viện vẫn nguyên vẹn.')
                skipped += 1
            else:
                add_lot(store, snapshot)
                inserted += 1
    return {'inserted': inserted, 'skipped': skipped}


COMMANDS = {
    'export_lot': (LOT_FORMAT, False),
    'import_lot': (LOT_FORMAT, True),
    'backup_library': (BACKUP_FORMAT, False),
    'restore_library': (BACKUP_FORMAT, True),
}


def transfer(data, kind, reading, path, id=None):
    path = transfer_path(data, path, kind)
    if reading:
        package, _ = read_package(path, kind)
    data.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(data / 'library.sqlite3', timeout=10)) as database:
        store = storage.Store(data, database)
        if reading:
            result = merge(store, package)
        else:
            package = capture(store, kind, id)
    if not reading:
        write_package(path, kind, package)
        result = {'lots': len(package['lots'])}
    if kind == LOT_FORMAT:
        result['id'] = package['lots'][0]['lot']['id']
    return result


def dispatch(data, action, args):
    if action not in COMMANDS:
        return result_view.dispatch(data, action, args)
    try:
        return {'ok': True, **transfer(data, *COMMANDS[action], **args)}
    except (storage.Conflict, ValueError) as exc:
        raise
    except IMPORT_ERRORS as exc:
        raise ValueError('Không đọc hoặc lưu được tệp. Kiểm tra dữ liệu và quyền truy cập.') from exc


if __name__ == '__main__':
    result_view.main(dispatch)
