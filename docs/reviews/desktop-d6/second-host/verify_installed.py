"""Replay the installed Windows candidate using its own runtime and synthetic fixtures."""
import argparse
import base64
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
from uuid import uuid4

from verify_received import records, workbook_facts


ROOT = Path(__file__).resolve().parent
TABLES = {'lots': 'id', 'input_versions': 'lot_id,version', 'runs': 'id'}
D5_EXE = '41d970154d2b59d258a5ca53afd9c6a0923093e5176ce1ef9fb3fd05950b840d'
HEADER = ('sku', 'lot', 'quantity', 'length_mm', 'width_mm', 'height_mm', 'mass_kg', 'max_above_kg', 'required')
ROWS = [('000601', 'REQUIRED', 1, 300, 220, 180, 10, 0, 'true'),
        ('000602', 'OPTIONAL', 2, 250, 200, 120, 10, 0, 'false')]
REQUIRED = 'CT-001-001'
OPTIONAL = {'CT-002-001', 'CT-002-002'}
GUARD_REOPEN = '''
import pathlib, runpy, sys
script = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(script.parent))
sys.argv = sys.argv[1:]
def guard(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.exec', 'os.spawn'):
        raise SystemExit('Reopening a saved result attempted to run another process')
sys.addaudithook(guard)
runpy.run_path(str(script), run_name='__main__')
'''


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def digest(raw):
    return sha256(raw).hexdigest()


class InstalledLibrary:
    def __init__(self, package, data):
        self.package = package
        self.data = data

    def call(self, action, *, no_solver=False, **arguments):
        command = [str(self.package / 'runtime/python/python.exe'), '-E', '-s', '-B']
        if no_solver:
            command.extend(['-c', GUARD_REOPEN])
        command.extend([str(self.package / 'desktop/d2/transfer.py'), '--rpc', str(self.data)])
        result = subprocess.run(command, cwd=self.package, input=json.dumps({'action': action, 'args': arguments}).encode(),
                                capture_output=True, timeout=90, check=True)
        return json.loads(result.stdout)

    def good(self, action, **arguments):
        result = self.call(action, **arguments)
        assert result['ok'], (action, result)
        return result

    def snapshot(self):
        database = self.data / 'library.sqlite3'
        assert database.is_file()
        with closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)) as db:
            assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
            assert db.execute('PRAGMA foreign_key_check').fetchall() == []
            assert db.execute('PRAGMA user_version').fetchone() == (1,)
            return {table: db.execute(f'SELECT * FROM {table} ORDER BY {order}').fetchall()
                    for table, order in TABLES.items()}

    def export(self, keys, path):
        raw = base64.b64decode(self.good('export_result', no_solver=True, **keys)['xlsx'], validate=True)
        path.write_bytes(raw)
        return raw


def check_historical(library, expected, output, phase):
    original = library.snapshot()
    all_workbooks = []
    for sample in expected['workbooks']:
        keys = {'id': expected['id'], 'run_id': sample['run']}
        view = library.good('inspect_result', no_solver=True, **keys)['view']
        run = library.good('run', no_solver=True, **keys)['run']
        assert view['id'] == sample['run'] and str(view['revision']) == sample['revision']
        assert view['validated'] and run['result']['bundle']['plan']['plan_hash'] == sample['plan']
        path = output / f"{phase}-historical-r{sample['revision']}.xlsx"
        raw = library.export(keys, path)
        assert workbook_facts(raw) == sample, path
        all_workbooks.append({'file': path.name, 'sha256': digest(raw), 'source': sample})
    assert library.snapshot() == original
    return all_workbooks


def snapshot_facts(library):
    return {table: {'rows': len(rows), 'sha256': digest(json.dumps(rows).encode())}
            for table, rows in library.snapshot().items()}


def native_cases(library, output):
    assert library.good('list')['lots'] == [], 'Fresh synthetic library was not empty'
    created = library.good('create', name='D6 SYNTHETIC CAPACITY')['lot']
    paste = '\n'.join('\t'.join(map(str, row)) for row in (HEADER, *ROWS))
    rows = library.good('cargo_preview', paste=paste)['rows']
    lot = library.good('cargo_save', id=created['id'], expected_revision=created['revision'], name=created['name'],
                       preset='20DC', payload='20', rows=rows, goal_mode='BEST_FEASIBLE_PARTIAL')['lot']
    run = library.good('solve', id=lot['id'], expected_revision=lot['revision'], request_id=uuid4().hex)['run']
    keys = {'id': lot['id'], 'run_id': run['id']}
    reopened = InstalledLibrary(library.package, library.data)
    historical = reopened.good('run', no_solver=True, **keys)['run']
    view = reopened.good('inspect_result', no_solver=True, **keys)['view']
    job = historical['job']
    plan = historical['result']['bundle']['plan']
    assert {unit['uid'] for unit in job['cargo_units'] if unit['required']} == {REQUIRED}
    assert set(job['goal']['target_uids']) == {REQUIRED, *OPTIONAL}
    assert plan['source']['run_id'] == run['id'] and plan['source']['job_hash'] == job['job_hash']
    assert plan['plan_validation'] == 'VALIDATED_DECLARED_CHECKS'
    assert all(check['status'] == 'PASS' for check in plan['checks'] if check['required'])
    placed = {entry['uid']: entry['body_origin_mm'] for entry in plan['placements']}
    assert REQUIRED in placed and len(set(placed) & OPTIONAL) == 1
    assert len(placed) == 2 and view['placed'] == 2 and view['total'] == 3
    assert view['validated'] and view['required_outside_uids'] == [] and view['revision'] == lot['revision']
    assert view['job_hash'] == job['job_hash']
    for row in view['rows']:
        assert row['placed'] is (row['uid'] in placed) and row['origin'] == placed.get(row['uid'])
    raw = reopened.export(keys, output / 'native-partial.xlsx')
    facts = workbook_facts(raw)
    assert (facts['lot'], facts['run'], facts['revision'], facts['plan']) == (lot['id'], run['id'], str(lot['revision']), plan['plan_hash'])
    assert facts['mass'] == facts['payload'] == '20.000'
    source_labels = {REQUIRED: '000601', **dict.fromkeys(OPTIONAL, '000602')}
    assert len(facts['uids']) == 3 and {row['A'] for row in facts['uids']} == set(source_labels)
    for row in facts['uids']:
        uid = row['A']
        assert row['B'] == source_labels[uid]
        assert row['F'] == ('Đã xếp' if uid in placed else 'Chưa xếp')
        expected_origin = [str(item) for item in placed[uid]] if uid in placed else [None] * 3
        assert [row[axis] for axis in 'NOP'] == expected_origin
    summary = {row.get('A'): row.get('B') for row in records(raw, 1)}
    assert summary['Job SHA-256'] == job['job_hash']

    impossible = library.good('save', id=lot['id'], expected_revision=lot['revision'], name=lot['name'], payload='5')['lot']
    failed = library.good('solve', id=lot['id'], expected_revision=impossible['revision'], request_id=uuid4().hex)['run']
    failed_keys = {'id': lot['id'], 'run_id': failed['id']}
    bad_view = reopened.good('inspect_result', no_solver=True, **failed_keys)['view']
    assert failed['id'] != run['id'] and bad_view['revision'] == impossible['revision']
    assert not bad_view['validated'] and bad_view['placed'] is None and bad_view['required_outside_uids'] is None
    assert [row['uid'] for row in bad_view['rows'] if row['uid'] == REQUIRED] == [REQUIRED]
    assert all(row['placed'] is None and row['origin'] is None for row in bad_view['rows'])
    assert not reopened.call('export_result', no_solver=True, **failed_keys)['ok']
    assert reopened.good('run', no_solver=True, **keys)['run'] == historical
    return {'input_rows': ROWS, 'required_uid': REQUIRED, 'valid': {'workbook': facts, 'sha256': digest(raw),
            'placements': placed, 'job_sha256': job['job_hash'], 'validated': True},
            'impossible': {'payload_kg': 5, 'required_mass_kg': 10, 'run': failed['id'], 'input_version': bad_view['revision'],
                           'required_visible_as_placed': False, 'export_refused': True, 'earlier_run_unchanged': True}}


def backup_recovery(source, clean, output, expected):
    archive = output / 'd6-synthetic.clbackup'
    source.good('backup_library', path=str(archive))
    assert clean.good('list')['lots'] == []
    restored = clean.good('restore_library', path=str(archive))
    before = clean.snapshot()
    assert before == source.snapshot()
    malformed = output / 'truncated.clbackup'
    malformed.write_bytes(b'{"format":')
    refused = clean.call('restore_library', path=str(malformed))
    assert not refused['ok'] and refused.get('error') and clean.snapshot() == before
    retry = clean.good('restore_library', path=str(archive))
    assert retry['inserted'] == 0 and retry['skipped'] == restored['inserted']
    assert clean.snapshot() == before
    return {'sha256': digest(archive.read_bytes()), 'restored': restored, 'retry': retry,
            'refusal': refused['error'], 'records_preserved': True,
            'restored_workbooks': check_historical(clean, expected, output, 'recovered')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('d5-seed', 'd6-fresh', 'd6-upgrade'))
    parser.add_argument('package', type=Path)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    package, data, output = map(Path.resolve, (args.package, args.data, args.output))
    expected = read(ROOT / 'expected.json')
    sample = ROOT / 'example.cllot'
    assert digest(sample.read_bytes()) == expected['file_sha256']
    evidence = {'installed_executable_sha256': digest((package / 'ContainerLab.exe').read_bytes())}
    library = InstalledLibrary(package, data)
    if args.mode == 'd5-seed':
        assert evidence['installed_executable_sha256'] == D5_EXE == expected['exe_sha256']
        assert library.good('list')['lots'] == []
        assert library.good('import_lot', path=str(sample))['id'] == expected['id']
        evidence['pre_upgrade_records'] = snapshot_facts(library)
        evidence['historical_workbooks'] = check_historical(library, expected, output, 'before')
    else:
        identity = read(ROOT / 'identity.json')
        assert evidence['installed_executable_sha256'] == identity['d6_app_sha256']
        if args.mode == 'd6-upgrade':
            assert snapshot_facts(library) == read(output / 'd5-seed.json')['pre_upgrade_records']
            evidence['post_upgrade_records'] = snapshot_facts(library)
        else:
            assert library.good('list')['lots'] == []
            assert library.good('import_lot', path=str(sample))['id'] == expected['id']
        repeat = library.good('import_lot', path=str(sample), no_solver=True)
        assert repeat['inserted'] == 0 and repeat['skipped'] == 1
        evidence['historical_workbooks'] = check_historical(library, expected, output, 'after')
        library.good('create', name='D6 SYNTHETIC BACKUP SECOND LOT')
        evidence['native_cases'] = native_cases(InstalledLibrary(package, output / 'native-library'), output)
        evidence['backup_recovery'] = backup_recovery(library, InstalledLibrary(package, output / 'restored-library'), output, expected)
    write(output / f'{args.mode}.json', evidence)


if __name__ == '__main__':
    main()
