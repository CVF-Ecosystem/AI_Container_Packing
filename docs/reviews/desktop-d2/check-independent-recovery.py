"""Terminate the packaged storage process after its changes and before commit."""

import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import queue
import sqlite3
import subprocess
import sys
import threading
import uuid


def resolve_installation(executable):
    root = executable.resolve().parent
    worker = root / 'desktop/d2/storage.py'
    bundled = root / 'runtime/python/python.exe'
    assert worker.is_file() and bundled.is_file()
    return worker, bundled


def rpc(bundled, worker, data, action, **args):
    result = subprocess.run([str(bundled), '-E', '-s', '-B', str(worker), '--rpc', str(data)],
                            input=json.dumps({'action': action, 'args': args}).encode('utf-8'),
                            capture_output=True, check=True, timeout=25)
    return json.loads(result.stdout)


def crash_at_commit(worker, data, lot):
    sys.path.insert(0, str(worker.parent))
    from storage import Store

    class ObservedConnection(sqlite3.Connection):
        armed = False

        def commit(self):
            if self.armed:
                row = self.execute('SELECT name, draft_version, revision FROM lots WHERE id = ?',
                                   (lot['id'],)).fetchone()
                version_count = self.execute('SELECT COUNT(*) FROM input_versions WHERE lot_id = ?',
                                             (lot['id'],)).fetchone()[0]
                observation = dict(row, versions=version_count, began=self.in_transaction)
                print(json.dumps(observation), flush=True)
                sys.stdin.buffer.read(1)
                raise RuntimeError('Parent should terminate the writer before releasing commit.')
            return super().commit()

    with closing(sqlite3.connect(data / 'library.sqlite3', factory=ObservedConnection)) as db:
        store = Store(data, db)
        db.armed = True
        store.save(lot['id'], lot['revision'], 'Interrupted revision', '333')


def recovery(executable, data, output):
    worker, bundled = resolve_installation(executable)
    data.mkdir(parents=True, exist_ok=False)
    created = rpc(bundled, worker, data, 'create', name='Committed before kill', payload='222')
    assert created['ok'], created
    initial = created['lot']
    solved = rpc(bundled, worker, data, 'solve', id=initial['id'], expected_revision=initial['revision'],
                 request_id=uuid.uuid4().hex)
    assert solved['ok'] and solved['run']['ok'] and solved['run']['units'] == 5, solved
    baseline = solved['lot']
    reading = queue.Queue()
    request = [str(bundled), '-E', '-s', '-B', str(Path(__file__).resolve()), '--interrupt-child',
               str(worker), str(data), json.dumps(baseline)]
    with subprocess.Popen(request, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
        reader = threading.Thread(target=lambda: reading.put(child.stdout.readline()), daemon=True)
        reader.start()
        try:
            mark = reading.get(timeout=20)
            if not mark:
                raise RuntimeError(child.stderr.read().decode('utf-8', errors='replace'))
            before_commit = json.loads(mark)
            assert before_commit == {'name': 'Interrupted revision', 'draft_version': 2, 'revision': 2,
                                     'versions': 2, 'began': True}, before_commit
            terminated_pid = child.pid
        finally:
            if child.poll() is None:
                child.kill()
            child.communicate(timeout=10)
        assert child.returncode != 0

    recovered = rpc(bundled, worker, data, 'open', id=baseline['id'])
    assert recovered['ok'] and recovered['lot'] == baseline, recovered
    historical = rpc(bundled, worker, data, 'run', id=baseline['id'], run_id=solved['run']['id'])
    assert historical['ok'] and historical['run']['job']['container']['payload_kg'] == '222.000'
    db_path = data / 'library.sqlite3'
    with closing(sqlite3.connect(db_path.resolve().as_uri() + '?mode=ro', uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []
        seen = db.execute('SELECT COUNT(*) FROM input_versions WHERE lot_id = ?', (baseline['id'],)).fetchone()[0]
        assert seen == 1
    # First rollback, then a successful save, then one genuinely stale writer.
    saved = rpc(bundled, worker, data, 'save', id=baseline['id'], expected_revision=baseline['revision'],
                name='Committed after recovery', payload='444')
    assert saved['ok'] and saved['lot']['payload'] == '444.000', saved
    stale = rpc(bundled, worker, data, 'save', id=baseline['id'], expected_revision=baseline['revision'],
                name='Stale write', payload='777')
    assert not stale['ok'] and stale['code'] == 'CONFLICT', stale
    assert rpc(bundled, worker, data, 'open', id=baseline['id']) == saved
    report = {
        'app_sha256': hashlib.sha256(executable.read_bytes()).hexdigest(),
        'packaged_storage_sha256': hashlib.sha256(worker.read_bytes()).hexdigest(),
        'baseline': baseline,
        'written_inside_transaction_immediately_before_termination': before_commit,
        'terminated_pid': terminated_pid,
        'reopened': recovered['lot'],
        'reopened_run': historical['run']['id'],
        'reopened_run_input_payload': historical['run']['job']['container']['payload_kg'],
        'integrity': 'ok',
        'foreign_key_violations': 0,
        'versions_before_successful_retry': seen,
        'successful_retry': saved['lot'],
        'stale_save': stale,
    }
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--interrupt-child']:
        crash_at_commit(Path(sys.argv[2]), Path(sys.argv[3]), json.loads(sys.argv[4]))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument('executable', type=Path)
        parser.add_argument('scratch', type=Path)
        parser.add_argument('evidence', type=Path)
        args = parser.parse_args()
        recovery(args.executable, args.scratch, args.evidence)
