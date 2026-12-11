"""Verify frozen history and additive recovery through the exact installed D8 runtime."""

import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
D5_RECEIVER = HERE.parent / 'desktop-d5/receiver'
sys.path.insert(0, str(D5_RECEIVER))
sys.path.insert(0, str(HERE.parent / 'desktop-d6/second-host'))
from verify_installed import InstalledLibrary, check_historical, digest, read, snapshot_facts, write


def check_package(package, build):
    installer = ROOT / build['installer']
    assert build['version'] == '1.2.0-rc.1'
    assert digest(installer.read_bytes()) == build['installer_sha256']
    assert digest((package / 'ContainerLab.exe').read_bytes()) == build['app_sha256']
    assert package.name == build['payload_sha256'][:20]
    installed_root = (Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D8/app').resolve()
    assert package.parent == installed_root
    manifest = read(package / 'PACKAGE-MANIFEST.json')
    assert manifest['product'] == 'Container Lab Desktop D8' and manifest['version'] == build['version']
    for name, facts in manifest['files'].items():
        raw = (package / name).read_bytes()
        assert facts == {'bytes': len(raw), 'sha256': digest(raw)}, name
    assert len(manifest['files']) > 600
    return {'verified_files': len(manifest['files']), **build}


def preserved_releases():
    expected = read(HERE / 'action-baseline.json')['prior_release_and_review_files_sha256']
    actual = {name: digest((ROOT / name).read_bytes()) for name in expected}
    assert actual == expected, 'Inherited D6/D7 artifact changed'
    return actual


def exercise(package, folder, output):
    sender = InstalledLibrary(package, folder / 'sender')
    receiver = InstalledLibrary(package, folder / 'receiver')
    assert sender.good('list')['lots'] == receiver.good('list')['lots'] == []
    source = D5_RECEIVER / 'example.cllot'
    expected = read(D5_RECEIVER / 'expected.json')
    assert digest(source.read_bytes()) == expected['file_sha256']
    keys = {'id': expected['id']}
    imported = sender.good('import_lot', no_solver=True, path=str(source))
    assert imported['id'] == expected['id'] and imported['inserted'] == 1
    sent = folder / 'sent.cllot'
    sender.good('export_lot', no_solver=True, path=str(sent), **keys)
    received = receiver.good('import_lot', no_solver=True, path=str(sent))
    assert received['id'] == expected['id'] and received['inserted'] == 1
    repeat = receiver.good('import_lot', no_solver=True, path=str(sent))
    assert repeat['inserted'] == 0 and repeat['skipped'] == 1
    assert receiver.snapshot() == sender.snapshot()
    historical = check_historical(receiver, expected, output, 'transferred')

    extra = sender.good('create', name='D8 source-only synthetic lot')['lot']['id']
    local = receiver.good('create', name='D8 receiver-only synthetic lot')['lot']['id']
    assert extra != local
    sender_before, receiver_before = sender.snapshot(), receiver.snapshot()
    backup = folder / 'whole.clbackup'
    sender.good('backup_library', no_solver=True, path=str(backup))
    invalid = folder / 'invalid.clbackup'
    invalid.write_bytes(b'{"format":')
    refused = receiver.call('restore_library', no_solver=True, path=str(invalid))
    assert not refused['ok'] and refused.get('error') and receiver.snapshot() == receiver_before
    restored = receiver.good('restore_library', no_solver=True, path=str(backup))
    assert (restored['inserted'], restored['skipped']) == (1, 1)
    merged = receiver.snapshot()
    for table, rows in sender_before.items():
        expected_rows = set(rows).union(receiver_before[table])
        assert set(merged[table]) == expected_rows, table
    repeat_restore = receiver.good('restore_library', no_solver=True, path=str(backup))
    assert (repeat_restore['inserted'], repeat_restore['skipped']) == (0, 2)
    assert sender.snapshot() == sender_before and receiver.snapshot() == merged
    recovered = check_historical(receiver, expected, output, 'recovered')
    assert [item['source'] for item in historical] == [item['source'] for item in recovered]
    return {'source_fixture_sha256': expected['file_sha256'], 'transfer_sha256': digest(sent.read_bytes()),
            'backup_sha256': digest(backup.read_bytes()), 'sent_and_received_exact_records': True,
            'duplicate_transfer': repeat, 'restored': restored, 'duplicate_restore': repeat_restore,
            'malformed_restore_refused_without_record_changes': True,
            'additive_preserved_receiver_lot': local, 'new_source_lot': extra,
            'reconciled_sqlite': snapshot_facts(receiver), 'transferred_workbooks': historical,
            'restored_workbooks': recovered}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('build', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    package = args.package.resolve(strict=True)
    args.output.mkdir(exist_ok=True, parents=True)
    identity = check_package(package, read(args.build))
    earlier = preserved_releases()
    with TemporaryDirectory(prefix='.d8-recovery-', dir=HERE) as scratch:
        result = exercise(package, Path(scratch), args.output)
    assert preserved_releases() == earlier
    write(args.output / 'installed-recovery.json', {
        'scope': 'Installed D8 transfer RPC, SQLite and historical workbook readback; Windows menu and dialogs are separate evidence',
        'package': identity, 'preserved_d6_d7_files': earlier, 'scratch_removed': True, **result,
    })


if __name__ == '__main__':
    main()
