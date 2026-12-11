"""Exercise the D2 RPC with the bundled Python runtime and real native solver."""

from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import uuid


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / 'desktop/d2/storage.py'
CASES = ROOT / 'docs/reviews/m3-datamock-comparison'
REPORT = Path(__file__).with_name('storage-results.json')
PYTHON = Path(sys.argv[1]).resolve()


def call(data, action, **args):
    response = subprocess.run(
        [PYTHON, '-E', '-s', '-B', SCRIPT, '--rpc', data],
        input=json.dumps({'action': action, 'args': args}).encode(), capture_output=True,
        cwd=ROOT, check=True, timeout=90,
    )
    return json.loads(response.stdout)


def ok(data, action, **args):
    result = call(data, action, **args)
    assert result['ok'], result
    return result


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding='utf-8')


def inventory_hashes(folder):
    return {path.name: sha256(path.read_bytes()).hexdigest() for path in folder.glob('*.json')}


def assert_atomic_after_kill(data, lot):
    program = """
import sqlite3
import storage
import sys
import time
from pathlib import Path
data, lot_id, revision = sys.argv[1:]
with sqlite3.connect(Path(data) / 'library.sqlite3') as connection:
    store = storage.Store(Path(data), connection)
    connection.execute('PRAGMA cache_size = 4')
    def hold_commit(action, arg1, arg2, db_name, trigger):
        if action == sqlite3.SQLITE_TRANSACTION and arg1 == 'COMMIT':
            print('before_commit', flush=True)
            time.sleep(30)
        return sqlite3.SQLITE_OK
    connection.set_authorizer(hold_commit)
    store.save(lot_id, int(revision), 'Uncommitted name', '999')
"""
    code = f'import sys; sys.path.insert(0, {str(SCRIPT.parent)!r}); exec({program!r})'
    with subprocess.Popen(
        [PYTHON, '-E', '-s', '-B', '-c', code, data, lot['id'], str(lot['revision'])],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT,
    ) as child:
        try:
            assert child.stdout.readline().strip() == b'before_commit'
            assert (data / 'library.sqlite3-journal').is_file()
        finally:
            child.kill()
            child.communicate(timeout=10)
    assert ok(data, 'open', id=lot['id'])['lot'] == lot
    with sqlite3.connect(data / 'library.sqlite3') as connection:
        assert connection.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        assert connection.execute('PRAGMA foreign_key_check').fetchall() == []
        count = connection.execute(
            'SELECT COUNT(*) FROM input_versions WHERE lot_id = ?', (lot['id'],),
        ).fetchone()[0]
        assert count == 1, count


def assert_d1_import(data, source, scratch):
    d1 = scratch / 'd1'
    d1.mkdir()
    solved_source = None
    for item in sorted(source.glob('*.json')):
        record = json.loads(item.read_bytes())
        if record.get('result'):
            shutil.copyfile(item, d1 / item.name)
            solved_source = record
            break
    assert solved_source is not None, 'D1 synthetic verified sample is missing'
    draft_source = dict(id=uuid.uuid4().hex, name='D1 chưa tính', result=None,
                        created_utc='2026-12-11T01:00:00Z')
    write_json(d1 / (draft_source['id'] + '.json'), draft_source)
    (d1 / 'damaged.json').write_bytes(b'{')
    before = inventory_hashes(d1)
    first = ok(data, 'import_d1', path=str(d1))['report']
    assert (first['imported'], first['skipped'], first['conflicts']) == (2, 1, 0), first
    old = ok(data, 'open', id=solved_source['id'])['lot']
    original = solved_source['result']
    imported = ok(data, 'run', id=old['id'], run_id=original['run_id'])['run']
    assert imported['result'] == original
    assert imported['job'] == original['bundle']['job']
    draft = ok(data, 'open', id=draft_source['id'])['lot']
    assert draft['runs'] == []
    second = ok(data, 'import_d1', path=str(d1))['report']
    assert (second['imported'], second['skipped'], second['conflicts']) == (0, 3, 0), second
    assert inventory_hashes(d1) == before
    conflict = scratch / 'd1-conflict'
    conflict.mkdir()
    write_json(conflict / (draft_source['id'] + '.json'), dict(draft_source, name='Tên khác'))
    duplicate_id = ok(data, 'import_d1', path=str(conflict))['report']
    assert duplicate_id['conflicts'] == 1, duplicate_id
    assert ok(data, 'open', id=draft['id'])['lot'] == draft
    return {'first': first, 'second': second, 'source_unchanged': True, 'conflict_preserved': True}


def assert_legacy_import(data, scratch):
    legacy = scratch / 'portable' / 'app' / 'local-runs'
    legacy.mkdir(parents=True)
    inputs = legacy / 'inputs'
    inputs.mkdir()
    originals = {}
    for path in sorted(CASES.glob('*-snapshot.json')):
        record = json.loads(path.read_bytes())
        shutil.copyfile(path, legacy / path.name)
        originals[record['run']['run_id']] = record
    assert len(originals) == 2
    old_job = next(iter(originals.values()))['job']
    job = dict(old_job, job_id='ACTIVE-' + uuid.uuid4().hex, job_revision=2)
    write_json(inputs / 'active.json', {'job': job, 'known': {
        json.dumps([job['job_id'], 2], separators=(',', ':')): job['job_hash'],
    }})
    bad = json.loads(next(iter(CASES.glob('*-snapshot.json'))).read_bytes())
    bad['plan']['placements'][0]['uid'] = 'nonexistent-uid'
    write_json(legacy / 'corrupted-placement.json', bad)
    before = (inventory_hashes(legacy), inventory_hashes(inputs))
    first = ok(data, 'import_legacy', path=str(scratch / 'portable'))['report']
    assert (first['imported'], first['skipped'], first['conflicts']) == (3, 1, 0), first
    assert any(row['status'] == 'invalid' and row['file'].endswith('corrupted-placement.json')
               for row in first['files'])
    matches = [lot for lot in ok(data, 'list')['lots']
               if lot['latest_run'] and lot['latest_run']['id'] in originals]
    assert len(matches) == 2
    for lot in matches:
        run = ok(data, 'run', id=lot['id'], run_id=lot['latest_run']['id'])['run']
        assert run['result']['bundle'] == originals[run['id']]
    second = ok(data, 'import_legacy', path=str(legacy))['report']
    assert (second['imported'], second['skipped'], second['conflicts']) == (0, 4, 0), second
    assert before == (inventory_hashes(legacy), inventory_hashes(inputs))
    unc = call(data, 'import_legacy', path=r'\\invalid.invalid\network')
    assert not unc['ok'] and 'cục bộ' in unc['error'], unc
    return {'first': first, 'second': second, 'source_unchanged': True, 'unc_refused': True}


def main():
    with tempfile.TemporaryDirectory(prefix='.verify-storage-', dir=REPORT.parent) as temporary:
        scratch = Path(temporary)
        data = scratch / 'data'
        lot = ok(data, 'create', name='Hai lô trùng tên')['lot']
        another = ok(data, 'create', name=lot['name'], payload='300')['lot']
        assert {row['id'] for row in ok(data, 'list', query='TRÙNG')['lots']} == {lot['id'], another['id']}
        assert lot['preset'] == '20DC' and lot['payload'] == '1000.000' and another['payload'] == '300.000'
        assert ok(data, 'open', id=lot['id'])['lot'] == lot
        clone = ok(data, 'clone', id=lot['id'], expected_revision=lot['revision'], name='Lô con')['lot']
        assert clone['id'] != lot['id'] and clone['runs'] == []
        clone = ok(data, 'save', id=clone['id'], expected_revision=clone['revision'], name='Đã sửa', payload='145')['lot']
        assert ok(data, 'open', id=clone['id'])['lot'] == clone
        assert ok(data, 'open', id=lot['id'])['lot'] == lot
        stale = call(data, 'save', id=clone['id'], expected_revision=1, name='Sửa cũ', payload='70')
        assert not stale['ok'] and stale['code'] == 'CONFLICT', stale
        assert_atomic_after_kill(data, another)
        req_one = uuid.uuid4().hex
        first = ok(data, 'solve', id=lot['id'], expected_revision=lot['revision'], request_id=req_one)
        assert first['run']['ok'] and first['run']['units'] == 5, first
        draft = ok(data, 'save', id=lot['id'], expected_revision=lot['revision'], name=lot['name'], payload='60')['lot']
        second = ok(data, 'solve', id=lot['id'], expected_revision=draft['revision'], request_id=uuid.uuid4().hex)
        assert second['run']['ok'] and second['run']['payload'] == '60.000', second
        retry = ok(data, 'solve', id=lot['id'], expected_revision=lot['revision'], request_id=req_one)
        assert retry['run'] == first['run'] and len(retry['lot']['runs']) == 2, retry
        draft = ok(data, 'save', id=lot['id'], expected_revision=draft['revision'], name=lot['name'], payload='20')['lot']
        no_plan = ok(data, 'solve', id=lot['id'], expected_revision=draft['revision'], request_id=uuid.uuid4().hex)
        assert not no_plan['run']['ok'] and no_plan['run']['state'] == 'FAILED', no_plan
        assert no_plan['lot']['latest_success'] == second['run']
        reopened = ok(data, 'run', id=lot['id'], run_id=first['run']['id'])['run']
        assert reopened['job']['container']['payload_kg'] == '1000.000'
        assert len(reopened['result']['bundle']['plan']['placements']) == 5
        d1 = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D1' / 'data' / 'lots'
        evidence = {
            'L01': {'same_name_distinct_lots': True, 'filter_and_reopen': True},
            'L02': {'clone_edit_restore': True, 'original_unchanged': True, 'stale_edit_refused': True},
            'L03': {'first': first['run'], 'second': second['run'], 'failure': no_plan['run'],
                    'retry_idempotent': True, 'older_snapshot_reopened': True},
            'L04': {'killed_at_commit': True, 'reopen_exact': True, 'sqlite_integrity': 'ok'},
            'L05': {'d1': assert_d1_import(data, d1, scratch), 'legacy': assert_legacy_import(data, scratch)},
        }
        evidence['runtime'] = subprocess.check_output(
            [PYTHON, '-E', '-s', '-B', '-c',
             'import sys, sqlite3; print(sys.version.split()[0], sqlite3.sqlite_version)'],
            text=True,
        ).strip()
        evidence['source_sha256'] = {path.name: sha256(path.read_bytes()).hexdigest()
                                     for path in SCRIPT.parent.glob('*.py')}
    write_json(REPORT, evidence)
    print(REPORT)


if __name__ == '__main__':
    main()
