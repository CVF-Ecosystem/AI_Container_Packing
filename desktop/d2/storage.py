"""Local SQLite library and one-request desktop bridge."""

from contextlib import contextmanager, closing
from datetime import datetime, timezone
from decimal import Decimal
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'app'))
import container_app as product

from import_records import import_d1, import_legacy, read_json, validate_bundle


SCHEMA = (
    """CREATE TABLE lots (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, created_utc TEXT NOT NULL,
        updated_utc TEXT NOT NULL, revision INTEGER NOT NULL,
        draft_version INTEGER NOT NULL, d1_fingerprint TEXT,
        legacy_job_id TEXT UNIQUE,
        FOREIGN KEY (id, draft_version) REFERENCES input_versions(lot_id, version)
            DEFERRABLE INITIALLY DEFERRED
    )""",
    """CREATE TABLE input_versions (
        lot_id TEXT NOT NULL REFERENCES lots(id),
        version INTEGER NOT NULL, job TEXT NOT NULL,
        legacy_revision INTEGER,
        PRIMARY KEY (lot_id, version), UNIQUE (lot_id, legacy_revision)
    )""",
    """CREATE TABLE runs (
        sequence INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE,
        lot_id TEXT NOT NULL, input_version INTEGER NOT NULL,
        request_revision INTEGER, created_utc TEXT NOT NULL,
        ok INTEGER NOT NULL, result TEXT NOT NULL,
        FOREIGN KEY (lot_id, input_version) REFERENCES input_versions(lot_id, version)
    )""",
    'CREATE INDEX runs_by_lot ON runs(lot_id, created_utc DESC, sequence DESC)',
)


class Conflict(ValueError):
    pass


def encode(obj):
    return product.canonical(obj).decode('utf-8')


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def name_for_lot(value):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 120:
        raise ValueError('Vui lòng nhập tên lô từ 1 đến 120 ký tự.')
    return value.strip()


def payload_text(value):
    if not isinstance(value, str) or not re.fullmatch(r'(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,3})?', value.strip()):
        raise ValueError('Nhập tải cho phép theo kg, dùng dấu chấm và tối đa ba chữ số thập phân.')
    result = format(Decimal(value.strip()), '.3f')
    product.validate_payload(result)
    return result


def revise_job(job, payload):
    payload = payload_text(payload)
    if payload == job['container']['payload_kg']:
        return job
    code = job['container']['container_id']
    rows = product.compatible_job_rows(job)
    if code in product.PRESETS:
        return product.preset_job(code, payload, rows, job['goal']['mode'])
    if code == product.FIXTURE['container']['container_id']:
        if payload == product.FIXTURE['container']['payload_kg']:
            return product.FIXTURE
        if Decimal(payload) < 54:
            return product.job_from_payload({'job': product.FIXTURE, 'payload': payload})
        raise ValueError('Mẫu D1 chỉ hỗ trợ tải gốc hoặc tải dưới 54 kg. Hãy tạo lô 20DC mới để dùng tải khác.')
    raise ValueError('Không chỉnh được tải của cấu hình đã nhập.')


def job_fields(job):
    return {
        'preset': job['container']['container_id'],
        'payload': job['container']['payload_kg'],
    }


class Store:
    def __init__(self, data, db):
        self.data = data
        self.db = db
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys = ON')
        db.execute('PRAGMA synchronous = FULL')
        with self.transaction(write=True):
            version = db.execute('PRAGMA user_version').fetchone()[0]
            if version == 0:
                for statement in SCHEMA:
                    db.execute(statement)
                db.execute('PRAGMA user_version = 1')
            elif version != 1:
                raise ValueError('Thư viện được lưu với phiên bản ứng dụng khác.')

    @contextmanager
    def transaction(self, *, write=False):
        self.db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
        try:
            yield
            self.db.commit()
        finally:
            if self.db.in_transaction:
                self.db.rollback()

    def lot_row(self, id):
        row = self.db.execute('SELECT * FROM lots WHERE id = ?', (id,)).fetchone()
        if row is None:
            raise ValueError('Không tìm thấy lô đã chọn.')
        return row

    def expected(self, id, revision):
        row = self.lot_row(id)
        if type(revision) is not int or revision != row['revision']:
            raise Conflict('Lô đã thay đổi trong thư viện. Hãy mở lại lô trước khi tiếp tục.')
        return row

    def input_job(self, id, version):
        return read_json(self.db.execute(
            'SELECT job FROM input_versions WHERE lot_id = ? AND version = ?', (id, version)
        ).fetchone()['job'])

    def run_row(self, id, run_id):
        return self.db.execute(
            'SELECT * FROM runs WHERE lot_id = ? AND id = ?', (id, run_id)
        ).fetchone()

    def run_view(self, row, *, full=False):
        job = self.input_job(row['lot_id'], row['input_version'])
        result = read_json(row['result'])
        view = {
            'id': row['id'], 'revision': row['input_version'],
            'created_utc': row['created_utc'], 'ok': bool(row['ok']),
            'state': result['run_state'], 'reason': result.get('reason'),
            **job_fields(job),
        }
        for field in ('units', 'target_units', 'mass_kg'):
            if field in result:
                view[field] = result[field]
        if full:
            view.update(job=job, result=result)
        return view

    def lot_view(self, row, *, full=False):
        id = row['id']
        job = self.input_job(id, row['draft_version'])
        recent_runs = self.db.execute(
            'SELECT * FROM runs WHERE lot_id = ? ORDER BY created_utc DESC, sequence DESC'
            + ('' if full else ' LIMIT 1'),
            (id,),
        )
        runs = [self.run_view(run) for run in recent_runs]
        latest = runs[0] if runs else None
        success = latest if latest and latest['ok'] else None
        if latest and success is None:
            last_success = self.db.execute(
                'SELECT * FROM runs WHERE lot_id = ? AND ok = 1 ORDER BY created_utc DESC, sequence DESC LIMIT 1',
                (id,),
            ).fetchone()
            if last_success:
                success = self.run_view(last_success)
        view = {
            'id': id, 'name': row['name'], 'created_utc': row['created_utc'],
            'updated_utc': row['updated_utc'], 'revision': row['revision'],
            'draft_revision': row['draft_version'], **job_fields(job),
            'latest_run': latest, 'latest_success': success,
        }
        if full:
            view['runs'] = runs
        return view

    def add_lot(self, id, name, job, created, updated, *, fingerprint=None, legacy=False):
        self.db.execute('INSERT INTO lots VALUES (?, ?, ?, ?, 1, 1, ?, ?)',
                        (id, name, created, updated, fingerprint, job['job_id'] if legacy else None))
        self.db.execute('INSERT INTO input_versions VALUES (?, 1, ?, ?)',
                        (id, encode(job), job['job_revision'] if legacy else None))

    def add_run(self, id, version, run_id, result, created, request_revision=None):
        self.db.execute(
            """INSERT INTO runs (id, lot_id, input_version, request_revision, created_utc, ok, result)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (run_id, id, version, request_revision, created, int(result['ok']), encode(result)),
        )

    def list(self, query=''):
        needle = query.strip().casefold()
        with self.transaction():
            return {'lots': [self.lot_view(row) for row in self.db.execute(
                'SELECT * FROM lots ORDER BY updated_utc DESC, id'
            ) if needle in row['name'].casefold()]}

    def open(self, id):
        with self.transaction():
            return {'lot': self.lot_view(self.lot_row(id), full=True)}

    def run(self, id, run_id):
        with self.transaction():
            row = self.run_row(id, run_id)
            if row is None:
                raise ValueError('Không tìm thấy lần tính đã chọn.')
            return {'run': self.run_view(row, full=True)}

    def create(self, name, payload='1000'):
        now = utc_now()
        id = uuid.uuid4().hex
        with self.transaction(write=True):
            self.add_lot(id, name_for_lot(name), product.preset_job('20DC', payload_text(payload)), now, now)
            return {'lot': self.lot_view(self.lot_row(id), full=True)}

    def clone(self, id, expected_revision, name):
        now = utc_now()
        clone_id = uuid.uuid4().hex
        with self.transaction(write=True):
            parent = self.expected(id, expected_revision)
            job = self.input_job(id, parent['draft_version'])
            self.add_lot(clone_id, name_for_lot(name), job, now, now)
            return {'lot': self.lot_view(self.lot_row(clone_id), full=True)}

    def save(self, id, expected_revision, name, payload):
        name = name_for_lot(name)
        with self.transaction(write=True):
            row = self.expected(id, expected_revision)
            version = row['draft_version']
            old = self.input_job(id, version)
            job = revise_job(old, payload)
            if old != job:
                version = self.db.execute(
                    'SELECT MAX(version) FROM input_versions WHERE lot_id = ?', (id,)
                ).fetchone()[0] + 1
                self.db.execute('INSERT INTO input_versions VALUES (?, ?, ?, NULL)', (id, version, encode(job)))
            if old != job or name != row['name']:
                self.db.execute(
                    'UPDATE lots SET name = ?, updated_utc = ?, revision = revision + 1, draft_version = ? WHERE id = ?',
                    (name, utc_now(), version, id),
                )
            return {'lot': self.lot_view(self.lot_row(id), full=True)}

    def solve(self, id, expected_revision, request_id):
        if not isinstance(request_id, str) or not re.fullmatch('[0-9a-f]{32}', request_id):
            raise ValueError('Mã yêu cầu tính không hợp lệ.')
        run_id = 'PACK-' + request_id
        with self.transaction():
            previous = self.prior_solve(id, expected_revision, run_id)
            if previous:
                return previous
            lot = self.expected(id, expected_revision)
            version = lot['draft_version']
            job = self.input_job(id, version)
        result = solve_in_runtime(self.data, job, run_id)
        with self.transaction(write=True):
            previous = self.prior_solve(id, expected_revision, run_id)
            if previous:
                return previous
            self.expected(id, expected_revision)
            now = utc_now()
            self.add_run(id, version, run_id, result, now, expected_revision)
            self.db.execute('UPDATE lots SET updated_utc = ? WHERE id = ?', (now, id))
            return self.solve_response(id, self.run_row(id, run_id))

    def prior_solve(self, id, revision, run_id):
        previous = self.db.execute('SELECT * FROM runs WHERE id = ?', (run_id,)).fetchone()
        if previous:
            if previous['lot_id'] != id or previous['request_revision'] != revision:
                raise Conflict('Mã lần tính trùng với một yêu cầu khác.')
            return self.solve_response(id, previous)
        return None

    def solve_response(self, id, row):
        return {'lot': self.lot_view(self.lot_row(id), full=True), 'run': self.run_view(row)}


def solve_in_runtime(data, job, run_id):
    sys.path.insert(0, str(ROOT / 'desktop'))
    from solver_bridge import prepare_runtime

    scratch = data / 'runtime' / ROOT.name / 'tmp'
    scratch.mkdir(parents=True, exist_ok=True)
    os.environ.update(TEMP=str(scratch), TMP=str(scratch))
    tempfile.tempdir = str(scratch)
    python = prepare_runtime(data)
    try:
        completed = subprocess.run(
            [str(python), '-E', '-s', '-B', str(Path(__file__)), '--solve'],
            input=product.canonical({'job': job, 'run_id': run_id}), capture_output=True,
            timeout=22, creationflags=subprocess.CREATE_NO_WINDOW, check=True,
        )
    except subprocess.TimeoutExpired:
        return {'ok': False, 'run_state': 'TIMEOUT', 'reason': 'Bộ giải đã hết thời gian.'}
    result = read_json(completed.stdout)
    if result['ok']:
        validate_bundle(result['bundle'])
        if result['bundle']['job'] != job or result['bundle']['run']['run_id'] != run_id:
            raise ValueError('Kết quả không khớp dữ liệu đã dùng cho lần tính.')
    return result


def solve_worker(job, run_id):
    try:
        product.compatible_job_rows(job)
        result = product.run_job(job, run_id)
        result['run_state'] = (result.get('run_state') or result.get('run', {}).get('run_state')
                               or ('COMPLETED' if result['ok'] else 'FAILED'))
        if result['ok']:
            validate_bundle(result['bundle'])
            result['units'] = len(result['bundle']['plan']['placements'])
        result['run_id'] = run_id
        return result
    except (OSError, ValueError, TypeError, KeyError, AssertionError, RuntimeError) as exc:
        return {'ok': False, 'run_state': 'ERROR',
                'reason': str(exc) or 'Bộ giải không thể kiểm tra phương án này.'}


def dispatch(data, action, args):
    data.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(data / 'library.sqlite3', timeout=10)) as db:
        store = Store(data, db)
        commands = {
            'list': store.list, 'open': store.open, 'run': store.run, 'create': store.create,
            'clone': store.clone, 'save': store.save, 'solve': store.solve,
            'import_d1': lambda path=None: import_d1(store, path, Conflict),
            'import_legacy': lambda path: import_legacy(store, path, Conflict),
        }
        if action not in commands:
            raise ValueError('Thao tác thư viện không hợp lệ.')
        return {'ok': True, **commands[action](**args)}


def main():
    try:
        request = read_json(sys.stdin.buffer.read((64 << 20) + 1))
        if sys.argv[1:] == ['--solve']:
            response = solve_worker(**request)
        elif len(sys.argv) == 3 and sys.argv[1] == '--rpc':
            response = dispatch(Path(sys.argv[2]), **request)
        else:
            raise ValueError('Không mở được thư viện lô hàng.')
    except Conflict as exc:
        response = {'ok': False, 'code': 'CONFLICT', 'error': str(exc)}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, AssertionError, RuntimeError,
            sqlite3.Error, subprocess.SubprocessError) as exc:
        response = {'ok': False, 'error': str(exc) or 'Không thể hoàn tất thao tác.'}
    sys.stdout.buffer.write(product.canonical(response))


if __name__ == '__main__':
    main()
