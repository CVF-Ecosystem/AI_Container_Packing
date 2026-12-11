"""Replay D11 recovery and native lifecycle fixtures using already reviewed harnesses."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from uuid import UUID

HERE = Path(__file__).resolve().parent
RECOVERY = HERE.parent / 'desktop-d8-library/check-installed-recovery.py'
LIFECYCLE = HERE.parent / 'desktop-d7-result/check-lifecycle.py'
INSTALLS = {'1.5.0-rc.1': 'D11', '1.5.0-rc.2': 'D11-RC2'}

def verify_identity(package, build):
    edition = INSTALLS[build['version']]
    app_hash = sha256((package / 'ContainerLab.exe').read_bytes()).hexdigest()
    assert app_hash == build['app_sha256']
    assert package.name == build['payload_sha256'][:20]
    root = (Path(os.environ['LOCALAPPDATA']) / f'ContainerLabDesktop-{edition}').resolve()
    assert package.parent == root / 'app'
    manifest = json.loads((package / 'PACKAGE-MANIFEST.json').read_bytes())
    assert manifest['product'] == f'Container Lab Desktop {edition}'
    assert manifest['version'] == build['version']
    return root

def cancel_case(package, lifecycle, installed_root, library_id, lot_id):
    assert UUID(library_id).hex == library_id
    data = installed_root / 'test-libraries' / library_id / 'data'
    rpc = lifecycle['InstalledRpc'](package, 'desktop/d2/transfer.py', data)
    if lot_id is None:
        lot = rpc.create('D11 solver cancellation synthetic',
                         [('small', 'synthetic', 1, 100, 100, 100, 8, 0, 'true')], 'CAN_ALL_FIT', 2200)
        previous, _ = rpc.solve(lot)
        assert previous['ok']
        draft = rpc.good('open', id=lot['id'])['lot']
        heavy = HERE.parent / 'cancel-timeout/native-timeout-plan.json'
        rows = json.loads(heavy.read_bytes())['cargo_rows']
        saved = rpc.good('cargo_save', id=lot['id'], expected_revision=draft['revision'], name=lot['name'],
                         preset='20DC', payload='2200', rows=rows, goal_mode='BEST_FEASIBLE_PARTIAL')['lot']
        lot_id = saved['id']
    opened = rpc.good('open', id=lot_id)['lot']
    history = lifecycle['records'](data, lot_id)
    return {'lot_id': lot_id, 'name': opened['name'], 'revision': opened['revision'],
            'draft_revision': opened['draft_revision'], 'history_run_ids': [row[0] for row in history],
            'history_sha256': sha256(repr(history).encode()).hexdigest()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('output', type=Path, nargs='?')
    parser.add_argument('--build-record', type=Path, default=HERE / 'build.json')
    parser.add_argument('--cancel-library')
    parser.add_argument('--lot-id')
    args = parser.parse_args()
    package = args.package.resolve(strict=True)
    build = json.loads(args.build_record.read_bytes())
    installed_root = verify_identity(package, build)
    lifecycle = runpy.run_path(str(LIFECYCLE))
    if args.cancel_library:
        outcome = cancel_case(package, lifecycle, installed_root, args.cancel_library, args.lot_id)
        print(json.dumps(outcome, indent=2, ensure_ascii=False))
        return
    if args.output is None:
        parser.error('output directory required for installed regression')
    args.output.mkdir(parents=True, exist_ok=True)
    recovery_output = args.output / 'recovery'
    recovery_output.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=HERE, prefix='.d11-readiness-') as scratch:
        folder = Path(scratch)
        recovery = runpy.run_path(str(RECOVERY))['exercise'](package, folder, recovery_output)
        rpc = lifecycle['InstalledRpc'](package, 'desktop/d2/transfer.py', folder / 'lifecycle')
        stack = lifecycle['check_archived_stack'](rpc, folder)
        observed, cases = lifecycle['check_baseline'](rpc, folder)
        lifecycle['check_d4'](rpc, cases, observed, args.output / 'lifecycle')
        lifecycle['check_unavailable'](rpc, cases)
    result = {'scope': 'Installed Windows D11 embedded runtime; UI comparison/cancel separate evidence',
              'package': build, 'scratch_removed': True, 'recovery': recovery,
              'archived_stack': stack, 'native_lifecycle': observed}
    (args.output / 'installed-regression.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n',
                                                          encoding='utf-8')

if __name__ == '__main__':
    main()
