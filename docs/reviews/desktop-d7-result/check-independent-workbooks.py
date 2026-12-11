"""Verify exported D7 workbooks against the archived data and local saved run."""

import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ISOLATED_FIXTURE = ROOT / 'docs/reviews/iso-presets/20DC.json'
ISOLATED_FIXTURE_SHA = 'ba6a61ab0be08f42f1b86d8acab7cf64f882afbcb892cc604df972f06e8a10cd'
sys.path.insert(0, str(HERE.parent / 'desktop-d5/receiver'))
from verify_received import records, workbook_facts


def read_saved_run(database, run_id):
    uri = database.resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        match = db.execute(
            'SELECT lot_id, input_version, ok, result FROM runs WHERE id=?', (run_id,)
        ).fetchall()
        assert len(match) == 1, (run_id, len(match))
        [(lot_id, version, okay, result)] = match
        assert okay, 'The reference run was not retained as a validated run.'
        job, = db.execute(
            'SELECT job FROM input_versions WHERE lot_id=? AND version=?', (lot_id, version)
        ).fetchone()
        return lot_id, version, json.loads(job), json.loads(result)['bundle']


def check_stack(workbook, fixture, lot_id, version):
    raw = workbook.read_bytes()
    summary = {row.get('A'): row.get('B') for row in records(raw, 1)}
    expected_summary = {
        'Mã lô trong thư viện Desktop': lot_id,
        'Phiên bản đầu vào trong thư viện': str(version),
        'Mã Job': fixture['job']['job_id'],
        'Phiên bản Job': str(fixture['job']['job_revision']),
        'Job SHA-256': fixture['job']['job_hash'],
        'Mã lần chạy': fixture['run']['run_id'],
        'Plan SHA-256': fixture['plan']['plan_hash'],
        'Kiện mục tiêu đã xếp / tổng': '5/5',
        'Kiểm tra phương án': 'VALIDATED_DECLARED_CHECKS',
    }
    for key, value in expected_summary.items():
        assert summary[key] == value, (workbook, key, summary[key], value)

    raw_rows = list(records(raw, 2))
    assert raw_rows[1]['A'] == fixture['run']['run_id']
    rows = {}
    for row in raw_rows[3:]:
        uid = row['A']
        assert uid not in rows and row['F'] == 'Đã xếp', (workbook, uid)
        rows[uid] = {
            'body_origin_mm': [int(row[c]) for c in 'NOP'],
            'body_size_mm': [int(row[c]) for c in 'KLM'],
            'orientation': row['Q'],
        }
    expected_rows = {
        placement['uid']: {key: placement[key] for key in ('body_origin_mm', 'body_size_mm', 'orientation')}
        for placement in fixture['plan']['placements']
    }
    assert rows == expected_rows, (workbook, rows, expected_rows)
    return {'workbook': workbook.name, 'sha256': sha256(raw).hexdigest(), 'summary': expected_summary, 'rows': rows}


def check_d6(workbook):
    reference = json.loads((HERE.parent / 'desktop-d6/ui-readback.json').read_bytes())['workbooks']['upgraded']
    raw = workbook.read_bytes()
    observed = workbook_facts(raw)
    assert observed == reference['facts'], (workbook, observed, reference['facts'])
    assert all(row['P'] == '0' for row in observed['uids'])
    return {'workbook': workbook.name, 'sha256': sha256(raw).hexdigest(), 'facts': observed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--d6-workbook', type=Path)
    parser.add_argument('stacked_workbooks', type=Path, nargs='+')
    args = parser.parse_args()
    fixture_raw = ISOLATED_FIXTURE.read_bytes()
    assert sha256(fixture_raw).hexdigest() == ISOLATED_FIXTURE_SHA
    fixture = json.loads(fixture_raw)
    lot_id, version, archived_job, stored = read_saved_run(args.database, fixture['run']['run_id'])
    assert archived_job == fixture['job']
    assert all(stored[key] == fixture[key] for key in ('job', 'run', 'plan'))
    print(json.dumps({
        'installed_app_sha256': sha256(args.app.read_bytes()).hexdigest(),
        'stacked_fixture_sha256': ISOLATED_FIXTURE_SHA,
        'stacked_workbooks': [check_stack(workbook, fixture, lot_id, version) for workbook in args.stacked_workbooks],
        'd6_continuity_workbook': check_d6(args.d6_workbook) if args.d6_workbook else None,
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
