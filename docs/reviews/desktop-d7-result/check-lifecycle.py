"""Replay validated result states using an exact installed D7 payload and synthetic data."""

import argparse
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import struct
import sys
from tempfile import TemporaryDirectory
from uuid import UUID
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / 'desktop-d4'))
from check_installed_rpc import InstalledRpc, check_baseline, check_d4, records

D6 = HERE.parent / 'desktop-d6'
PACKAGE_MANIFEST = 'PACKAGE-MANIFEST.json'
ARCHIVED_VERIFICATION_SHA = 'fa94ab4796b3f0cd1f737cf89066558e788f3ca784b4364cc6913aedd4247eb2'


def digest(data):
    return sha256(data).hexdigest()


def checked_package(installer, package, build):
    raw = installer.read_bytes()
    pe_offset = struct.unpack_from('<I', raw, 0x3c)[0]
    assert raw[pe_offset:pe_offset + 6] == b'PE\x00\x00\x64\x86', 'Installer is not x64'
    assert digest(raw) == build['installer_sha256']
    with ZipFile(installer) as embedded:
        names = embedded.namelist()
        assert len(names) == len(set(names))
        manifest_raw = embedded.read(PACKAGE_MANIFEST)
        manifest = json.loads(manifest_raw)
        assert manifest['product'] == 'Container Lab Desktop D7'
        assert manifest['target'] == 'Windows x64' and manifest['version'] == build['version']
        assert manifest['files']['ContainerLab.exe']['sha256'] == build['app_sha256']
        assert set(names) == set(manifest['files']) | {PACKAGE_MANIFEST}
        end_record = raw.rfind(b'PK\x05\x06')
        payload_start = min(entry.header_offset for entry in embedded.infolist())
        payload_end = end_record + 22 + len(embedded.comment)
        assert digest(raw[payload_start:payload_end]) == build['payload_sha256']
        assert package.name == build['payload_sha256'][:20]
        for entry in embedded.infolist():
            path = package / entry.filename
            data = embedded.read(entry)
            assert path.read_bytes() == data, entry.filename
            if entry.filename != PACKAGE_MANIFEST:
                assert manifest['files'][entry.filename] == {'bytes': len(data), 'sha256': digest(data)}
    for name, expected in manifest['build_source_sha256'].items():
        assert digest((ROOT / name).read_bytes()) == expected, name
    return {'installer_sha256': digest(raw), 'payload_sha256': build['payload_sha256'],
            'application_sha256': build['app_sha256'], 'version': build['version'],
            'manifest_sha256': digest(manifest_raw), 'verified_files': len(names),
            'verified_sources': manifest['build_source_sha256']}


def check_frozen_d6():
    build = json.loads((D6 / 'build.json').read_bytes())
    original = ROOT / build['installer']
    assert digest(original.read_bytes()) == build['installer_sha256']
    verification = original.with_name(original.name.replace('-Windows-x64-Setup.exe', '-Offline-Verification.zip'))
    assert digest(verification.read_bytes()) == ARCHIVED_VERIFICATION_SHA
    with ZipFile(original) as embedded:
        manifest = json.loads(embedded.read(PACKAGE_MANIFEST))
        assert manifest['version'] == '1.0.0-rc.1'
        assert digest(embedded.read('ContainerLab.exe')) == build['app_sha256']
    return {'installer_sha256': build['installer_sha256'], 'app_sha256': build['app_sha256'],
            'verification_zip_sha256': ARCHIVED_VERIFICATION_SHA}


def check_archived_stack(rpc, folder):
    source = HERE.parent / 'iso-presets/20DC.json'
    raw = source.read_bytes()
    assert digest(raw) == 'ba6a61ab0be08f42f1b86d8acab7cf64f882afbcb892cc604df972f06e8a10cd'
    source_plan = json.loads(raw)['plan']
    import_folder = folder / 'ISO-native-synthetic'
    import_folder.mkdir()
    (import_folder / source.name).write_bytes(raw)
    assert rpc.good('import_legacy', path=str(import_folder))['report']['imported'] == 1
    [lot] = [lot for lot in rpc.good('list', query='')['lots'] if lot['name'] == '20DC']
    source_run = source_plan['source']['run_id']
    keys = {'id': lot['id'], 'run_id': source_run}
    view = rpc.good('inspect_result', **keys)['view']
    assert view['id'] == 'PACK-dbca16c9281340e28328ada7c12d9909'
    assert view['plan_hash'] == source_plan['plan_hash']
    assert (view['placed'], view['total'], view['required_outside']) == (5, 5, 0)
    rows = {row['uid']: row for row in view['rows']}
    for placement in source_plan['placements']:
        actual = rows[placement['uid']]
        assert actual['origin'] == placement['body_origin_mm']
        assert actual['size'] == placement['body_size_mm']
        assert actual['orientation'] == placement['orientation']
    assert rows['STACK-B-002']['origin'][2] == 300
    assert rows['STACK-B-002']['supporters'] == ['STACK-A-001']
    before = records(rpc.data, lot['id'])
    workbook = base64.b64decode(rpc.good('export_result', **keys)['xlsx'], validate=True)
    assert records(rpc.data, lot['id']) == before
    return {'run_id': source_run, 'plan_sha256': view['plan_hash'], 'job_sha256': view['job_hash'],
            'top': rows['STACK-B-002'], 'workbook_sha256': digest(workbook)}


def check_unavailable(rpc, cases):
    for key in ('no_plan', 'deadline-rejected'):
        lot, detail = cases[key]
        params = {'id': lot['id'], 'run_id': detail['id']}
        view = rpc.good('inspect_result', **params)['view']
        assert view['validated'] is False and view['total'] > 0
        assert all(view[field] is None for field in ('placed', 'mass_kg', 'remaining_kg',
                                                     'required_outside', 'required_outside_uids', 'plan_hash'))
        assert rpc('export_result', **params)['ok'] is False


def cancel_library(package, identifier, lot_id):
    validated_id = UUID(identifier).hex
    assert validated_id == identifier
    library = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D7/test-libraries' / validated_id
    rpc = InstalledRpc(package, 'desktop/d2/transfer.py', library / 'data')
    if lot_id is None:
        initial = rpc.create('D7 native cancel synthetic',
                             [('small', 'synthetic', 1, 100, 100, 100, 8, 0, 'true')],
                             'CAN_ALL_FIT', 2200)
        previous, _ = rpc.solve(initial)
        assert previous['ok']
        draft = rpc.good('open', id=initial['id'])['lot']
        heavy_fixture = HERE.parent / 'cancel-timeout/native-timeout-plan.json'
        rows = json.loads(heavy_fixture.read_bytes())['cargo_rows']
        lot_id = rpc.good('cargo_save', id=initial['id'], expected_revision=draft['revision'],
                          name=initial['name'], preset='20DC', payload='2200', rows=rows,
                          goal_mode='BEST_FEASIBLE_PARTIAL')['lot']['id']
    opened = rpc.good('open', id=lot_id)
    history = records(rpc.data, lot_id)
    return {'lot_id': lot_id, 'name': opened['lot']['name'], 'revision': opened['lot']['revision'],
            'draft_revision': opened['lot']['draft_revision'],
            'history_run_ids': [row[0] for row in history],
            'history_sha256': digest(repr(history).encode())}


def main(args):
    build = json.loads(args.build.read_bytes())
    installer = ROOT / build['installer']
    package = args.package.resolve(strict=True)
    exact = checked_package(installer, package, build)
    frozen_before = check_frozen_d6()
    with TemporaryDirectory(dir=HERE, prefix='.d7-lifecycle-') as scratch:
        folder = Path(scratch)
        rpc = InstalledRpc(package, 'desktop/d2/transfer.py', folder / 'library')
        stack = check_archived_stack(rpc, folder)
        observed, cases = check_baseline(rpc, folder)
        check_d4(rpc, cases, observed, args.workbooks)
        check_unavailable(rpc, cases)
    assert check_frozen_d6() == frozen_before
    return {'scope': 'Installed D7 payload and one-request RPC; the window Cancel action is checked separately.',
            'platform': platform.platform(), 'package': exact, 'frozen_d6': frozen_before,
            'native_archived_stack': stack, **observed}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('build', type=Path, nargs='?')
    parser.add_argument('workbooks', type=Path, nargs='?')
    parser.add_argument('--cancel-library')
    parser.add_argument('--lot-id')
    args = parser.parse_args()
    if args.cancel_library is not None:
        outcome = cancel_library(args.package, args.cancel_library, args.lot_id)
    else:
        if args.build is None or args.workbooks is None:
            parser.error('build and workbooks are required for the installed lifecycle replay')
        outcome = main(args)
    print(json.dumps(outcome, indent=2, ensure_ascii=True))
