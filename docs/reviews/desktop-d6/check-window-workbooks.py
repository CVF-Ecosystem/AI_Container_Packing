"""Match UI workbooks to the saved Windows library and the frozen D5 sender."""
from contextlib import closing
from hashlib import sha256
import json
from os import environ
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'desktop-d5/receiver'))
from verify_received import records, workbook_facts


def read_database(library_id):
    data = Path(environ['LOCALAPPDATA'], 'ContainerLabDesktop-D2', 'test-libraries', library_id, 'data/library.sqlite3')
    with closing(sqlite3.connect(data.as_uri() + '?mode=ro', uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        return {
            'versions': db.execute('SELECT lot_id, version, job FROM input_versions ORDER BY lot_id,version').fetchall(),
            'runs': db.execute('SELECT id, lot_id, input_version, ok, result FROM runs ORDER BY id').fetchall(),
        }


def main(folder):
    receipt = json.loads((folder / 'ui-flow.json').read_bytes())
    sender = json.loads((HERE.parent / 'desktop-d5/receiver/expected.json').read_bytes())
    input_db = read_database(receipt['fresh_library_id'])
    recovered = read_database(receipt['restored_library_id'])
    assert recovered == input_db
    _, lot, version, ok, result = next(row for row in input_db['runs'] if row[0] == receipt['first']['run'])
    assert ok and len(input_db['runs']) == 2
    job = json.loads(next(row[2] for row in input_db['versions'] if row[:2] == (lot, version)))
    plan = json.loads(result)['bundle']['plan']
    assert {item['uid'] for item in job['cargo_units'] if item['required']} == {'CT-001-001'}
    assert plan['plan_validation'] == 'VALIDATED_DECLARED_CHECKS'
    assert plan['source']['run_id'] == receipt['first']['run'] and plan['source']['job_hash'] == job['job_hash']
    placements = {item['uid']: item['body_origin_mm'] for item in plan['placements']}
    assert len(placements) == 2 and 'CT-001-001' in placements
    assert set(placements) <= {'CT-001-001', 'CT-002-001', 'CT-002-002'}

    comparisons = {}
    for check in ('upgraded', 'first', 'reopened', 'restored'):
        raw = (folder / receipt[check]['workbook']).read_bytes()
        facts = workbook_facts(raw)
        if check == 'upgraded':
            assert facts == sender['workbooks'][1]
        else:
            assert (facts['lot'], int(facts['revision']), facts['run'], facts['plan']) == (lot, version, receipt['first']['run'], plan['plan_hash'])
            metadata = {row.get('A'): row.get('B') for row in records(raw, 1)}
            assert (metadata['Job SHA-256'], facts['mass'], facts['payload']) == (job['job_hash'], '20.000', '20.000')
            assert len(facts['uids']) == 3 and {row['A'] for row in facts['uids']} == {'CT-001-001', 'CT-002-001', 'CT-002-002'}
            for row in facts['uids']:
                uid = row['A']
                if uid in placements:
                    assert row['F'] == 'Đã xếp' and [row[c] for c in 'NOP'] == list(map(str, placements[uid]))
                else:
                    assert row['F'] == 'Chưa xếp' and all(row[c] is None for c in 'NOP')
        comparisons[check] = {'workbook': receipt[check]['workbook'], 'sha256': sha256(raw).hexdigest(), 'facts': facts}
    _, _, _, negative_ok, negative_result = next(row for row in input_db['runs'] if row[0] == receipt['impossible']['run'])
    assert not negative_ok and not json.loads(negative_result).get('bundle')
    assert not receipt['impossible']['required_uid_has_shape'] and not receipt['impossible']['export_enabled']
    evidence = {'installed_app_sha256': receipt['app_sha256'], 'expected_required_uid': 'CT-001-001',
                'workbooks': comparisons, 'impossible_view_matches_saved_run': True, 'restored_database_matches': True}
    (folder / 'ui-readback.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
