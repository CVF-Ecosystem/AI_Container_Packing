"""Compare persisted runs to the prior D1 and portable ZIP source records."""

import argparse
import json
from pathlib import Path
import sqlite3

from importlib.util import module_from_spec, spec_from_file_location


fixture_spec = spec_from_file_location(
    'desktop_d2_fixtures', Path(__file__).with_name('prepare-independent-fixtures.py'))
fixtures = module_from_spec(fixture_spec)
fixture_spec.loader.exec_module(fixtures)


def select_run(db, run_id):
    rows = db.execute('''
        SELECT runs.id, lots.id AS lot_id, runs.result, input_versions.job
        FROM runs
        JOIN lots ON lots.id = runs.lot_id
        JOIN input_versions ON input_versions.lot_id = runs.lot_id
            AND input_versions.version = runs.input_version
        WHERE runs.id = ?
        ''', (run_id,)).fetchall()
    assert len(rows) == 1, (run_id, len(rows))
    return rows[0]


def check(db_path, folder):
    expected = json.loads((folder / 'expected.json').read_bytes())
    originals = json.loads((folder / 'd1-copy' / (fixtures.VALID_D1_ID + '.json')).read_bytes())
    copied = fixtures.directory_hashes(folder)
    copied.pop('expected.json')
    assert copied == expected['source_hashes']
    observed = []
    with sqlite3.connect(db_path.resolve().as_uri() + '?mode=ro', uri=True) as db:
        db.row_factory = sqlite3.Row
        assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []
        original_lot = db.execute('SELECT name FROM lots WHERE id = ?', (fixtures.VALID_D1_ID,)).fetchone()
        assert original_lot['name'] == originals['name']
        draft = db.execute('SELECT name FROM lots WHERE id = ?', (fixtures.DRAFT_D1_ID,)).fetchone()
        assert draft['name'] == 'D2 independent imported draft'
        assert db.execute('SELECT id FROM runs WHERE lot_id = ?', (fixtures.DRAFT_D1_ID,)).fetchall() == []
        d1_run = select_run(db, expected['d1_run']['run_id'])
        assert d1_run['lot_id'] == fixtures.VALID_D1_ID
        assert json.loads(d1_run['result']) == originals['result']
        assert json.loads(d1_run['job']) == originals['result']['bundle']['job']
        assert fixtures.run_expectation(json.loads(d1_run['result'])['bundle']) == expected['d1_run']
        observed.append(expected['d1_run'])
        for snapshot in sorted((folder / 'zip-copy/app/local-runs').glob('*.json')):
            if snapshot.name == 'broken-zip.json':
                continue
            original = json.loads(snapshot.read_bytes())
            prior = fixtures.run_expectation(original)
            assert prior in expected['zip_runs']
            row = select_run(db, prior['run_id'])
            stored = json.loads(row['result'])
            assert stored['bundle'] == original and json.loads(row['job']) == original['job']
            assert stored['mass_kg'] == prior['mass_kg']
            observed.append(fixtures.run_expectation(stored['bundle']))
        draft_identity = expected['zip_job_without_run']
        copies = db.execute('''
            SELECT lots.id, input_versions.job
            FROM lots JOIN input_versions ON input_versions.lot_id = lots.id
                AND input_versions.version = lots.draft_version
            WHERE lots.legacy_job_id = ?
            ''', (draft_identity['job_id'],)).fetchall()
        assert len(copies) == 1
        job = json.loads(copies[0]['job'])
        assert {key: job[key] for key in draft_identity} == draft_identity
        assert db.execute('SELECT id FROM runs WHERE lot_id = ?', (copies[0]['id'],)).fetchall() == []
    assert len(observed) == 3
    return {
        'database_integrity': 'ok',
        'foreign_key_violations': 0,
        'source_hashes_match': copied,
        'd1_draft_id': fixtures.DRAFT_D1_ID,
        'd1_conflict_original_name': originals['name'],
        'zip_standalone_job': draft_identity,
        'reopened_unchanged': observed,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database', type=Path)
    parser.add_argument('fixtures', type=Path)
    parser.add_argument('evidence', type=Path)
    args = parser.parse_args()
    report = check(args.database, args.fixtures)
    args.evidence.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
