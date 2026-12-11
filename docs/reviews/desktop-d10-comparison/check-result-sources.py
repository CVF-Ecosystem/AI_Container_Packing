"""Verify exact immutable same-lot inputs for D10 installed comparison."""

import argparse
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / 'desktop-d4'))
from check_installed_rpc import InstalledRpc, checked_workbook, records

ROWS = (
    ('000101', 'Required', 1, 300, 220, 180, 10, 0, 'true'),
    ('000102', 'Optional', 2, 250, 200, 120, 10, 0, 'false'),
    ('000103', 'Excess', 1, 170, 140, 100, 25, 0, 'false'),
)


def check_case(rpc, lot_id, run, output, label):
    source = {'id': lot_id, 'run_id': run['id']}
    view = rpc.good('inspect_result', **source)['view']
    assert (view['lot_id'], view['id'], view['revision'], view['job_hash']) == (
        lot_id, run['id'], run['revision'], run['job']['job_hash'])
    assert view['state'] == run['state']
    if not run['ok']:
        assert not view['validated'] and view['rows']
        assert all(view[key] is None for key in ('placed', 'required_outside', 'plan_hash', 'mass_kg', 'remaining_kg'))
        assert all(row['placed'] is None and row['origin'] is None for row in view['rows'])
        assert not rpc('export_result', **source)['ok']
        return {'run': run['id'], 'revision': view['revision'], 'available': False,
                'state': view['state'], 'reason': view['reason'], 'export_refused': True}
    assert view['validated'] is True
    plan = run['result']['bundle']['plan']
    assert view['plan_hash'] == plan['plan_hash']
    assert view['path_status'] == 'NOT_CHECKED'
    rows = {row['uid']: row for row in view['rows']}
    raw = b64decode(rpc.good('export_result', **source)['xlsx'], validate=True)
    checked = checked_workbook(raw, lot_id, run)
    assert rows.keys() == checked.keys()
    placements = {item['uid']: item for item in plan['placements']}
    for uid, row in rows.items():
        placed = placements.get(uid)
        assert row['placed'] is bool(placed)
        assert row['origin'] == (placed['body_origin_mm'] if placed else None)
        assert row['size'] == (placed['body_size_mm'] if placed else None)
        assert row['orientation'] == (placed['orientation'] if placed else None)
    filename = label + '.xlsx'
    (output / filename).write_bytes(raw)
    return {'run': run['id'], 'revision': view['revision'], 'available': True,
            'state': view['state'], 'plan_sha256': view['plan_hash'], 'job_sha256': view['job_hash'],
            'placed': view['placed'], 'total': view['total'], 'reason': view['reason'],
            'unplaced': [row['uid'] for row in rows.values() if not row['placed']],
            'workbook': filename, 'workbook_sha256': sha256(raw).hexdigest()}


def exercise(rpc, output):
    created = rpc.create('D10 synthetic comparison sources', ROWS, 'CAN_ALL_FIT', 90)
    lot_id = created['id']
    first, _ = rpc.solve(created)
    initial = records(rpc.data, lot_id)
    opened = rpc.good('cargo_open', id=lot_id)
    edited = opened['rows']
    edited[1]['quantity'] = 3
    for row in edited[1:]:
        row['required'] = False
    partial_lot = rpc.good('cargo_save', id=lot_id, expected_revision=opened['lot']['revision'],
                           name=created['name'], preset='20DC', payload='20', rows=edited,
                           goal_mode='BEST_FEASIBLE_PARTIAL')['lot']
    second, _ = rpc.solve(partial_lot)
    opened = rpc.good('cargo_open', id=lot_id)
    missing_lot = rpc.good('cargo_save', id=lot_id, expected_revision=opened['lot']['revision'],
                           name=created['name'], preset='20DC', payload='5', rows=opened['rows'],
                           goal_mode='BEST_FEASIBLE_PARTIAL')['lot']
    missing, _ = rpc.solve(missing_lot)
    snapshots = records(rpc.data, lot_id)
    assert snapshots[0] == initial[0]
    observations = {kind: check_case(rpc, lot_id, run, output, kind)
                    for kind, run in (('full', first), ('partial', second), ('no-plan', missing))}
    assert (observations['full']['placed'], observations['full']['total']) == (4, 4)
    assert (observations['partial']['placed'], observations['partial']['total']) == (2, 5)
    assert not observations['no-plan']['available']
    first_uids = {row['uid'] for row in first['job']['cargo_units']}
    second_uids = {row['uid'] for row in second['job']['cargo_units']}
    assert second_uids - first_uids == {'CT-002-003'} and not first_uids - second_uids
    assert records(rpc.data, lot_id) == snapshots
    foreign = rpc.good('create', name='D10 unrelated synthetic lot')['lot']['id']
    for action in ('inspect_result', 'export_result'):
        assert not rpc(action, id=foreign, run_id=first['id'])['ok']
    return {'lot_id': lot_id, **observations, 'partial_only_uid': 'CT-002-003',
            'earlier_record_unchanged': True, 'cross_lot_requests_refused': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build = json.loads((HERE / 'build.json').read_bytes())
    package = args.package.resolve(strict=True)
    app = sha256((package / 'ContainerLab.exe').read_bytes()).hexdigest()
    assert app == build['app_sha256'] and package.name == build['payload_sha256'][:20]
    args.output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=HERE, prefix='.d10-source-') as scratch:
        data = Path(scratch) / 'library'
        result = exercise(InstalledRpc(package, 'desktop/d2/transfer.py', data), args.output)
    evidence = {'app_sha256': app, 'installer_sha256': build['installer_sha256'],
                'scope': 'Installed native result runtime; comparison window separately verified',
                'scratch_removed': True, **result}
    (args.output / 'installed-result-sources.json').write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + '\n',
                                                               encoding='utf-8')


if __name__ == '__main__':
    main()
