"""Verify the independently exercised D8 transfer, additive restore and workbook."""

from contextlib import closing
from hashlib import sha256
import json
from os import environ
from pathlib import Path
import sqlite3
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'desktop-d5/receiver'))
from verify_received import workbook_facts

FIXTURE = HERE.parent / 'desktop-d5/receiver/example.cllot'
FIXTURE_FACTS = HERE.parent / 'desktop-d5/receiver/expected.json'
LIBRARIES = Path(environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D8/test-libraries'


def read_library(test_id, lot_id):
    database = (LIBRARIES / test_id / 'data/library.sqlite3').resolve()
    with closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchone() == ('ok',)
        lot = db.execute('select draft_version, revision from lots where id=?', (lot_id,)).fetchone()
        inputs = db.execute('select version, job from input_versions where lot_id=? order by version', (lot_id,)).fetchall()
        runs = db.execute('select id, input_version, result from runs where lot_id=? order by id', (lot_id,)).fetchall()
        names = {name for name, in db.execute('select name from lots')}
        return lot, inputs, runs, names


def main():
    proof = json.loads((HERE / 'independent-window.json').read_bytes())
    build = json.loads((HERE / 'build.json').read_bytes())
    assert proof['candidate_sha256'] == build['app_sha256']
    fixture_raw = FIXTURE.read_bytes()
    expected = json.loads(FIXTURE_FACTS.read_bytes())
    assert sha256(fixture_raw).hexdigest() == expected['file_sha256']
    lot = expected['id']
    archived = json.loads(fixture_raw)['lots'][0]
    selected = next(item for item in expected['workbooks'] if item['run'] == proof['archived_run'])

    sender = read_library(proof['source_library'], lot)
    receiver = read_library(proof['receiver_library'], lot)
    assert sender[:3] == receiver[:3], 'Recovered lot/input versions/history differ from sender.'
    assert receiver[3] == sender[3] | {'D8 reviewer retained receiver'}, (sender[3], receiver[3])
    version, revision = sender[0]
    assert version == revision == archived['lot']['revision'] + 1
    saved = json.loads(dict(sender[1])[version])
    assert saved['container']['payload_kg'] == '987.000'
    for earlier in archived['inputs']:
        assert json.loads(dict(sender[1])[earlier['version']]) == earlier['job']
    result_by_run = {run_id: json.loads(result) for run_id, input_version, result in sender[2]}
    assert result_by_run == {item['id']: item['result'] for item in archived['runs']}

    transfer = (HERE / proof['transfer']).read_bytes()
    backup = (HERE / proof['backup']).read_bytes()
    assert json.loads(transfer)['lots'][0]['lot']['id'] == lot
    assert lot in {item['lot']['id'] for item in json.loads(backup)['lots']}
    workbook = (HERE / proof['workbook']).read_bytes()
    observed = workbook_facts(workbook)
    assert observed == selected, 'Workbook does not match exact older D6 run after additive restore.'
    evidence = {
        'application_sha256': build['app_sha256'],
        'fixture_sha256': expected['file_sha256'],
        'saved_revision': version,
        'draft_payload_kg': saved['container']['payload_kg'],
        'archived_versions_and_runs_preserved': True,
        'transferred_lot_sha256': sha256(transfer).hexdigest(),
        'backup_sha256': sha256(backup).hexdigest(),
        'receiver_lot_names': sorted(receiver[3]),
        'workbook_sha256': sha256(workbook).hexdigest(),
        'workbook_facts': observed,
    }
    (HERE / 'independent-readback.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
