"""Verify native Excel output against the exact installed backend and archived plan."""

import base64
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import sys
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'desktop-d4'))
from check_installed_rpc import InstalledRpc, checked_workbook


def read_parts(workbook):
    with ZipFile(BytesIO(workbook)) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


def main():
    build = json.loads((HERE / 'build.json').read_bytes())
    proof = json.loads((HERE / 'worker-display.json').read_bytes())
    fixture = json.loads((HERE / 'worker-seed.json').read_bytes())
    assert build['app_sha256'] == proof['app_sha256'] == fixture['app_sha256']
    assert proof['test_library'] == fixture['library'] and proof['run'] == fixture['run']
    base = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D11-RC2'
    package = base / 'app' / build['payload_sha256'][:20]
    data = base / 'test-libraries' / fixture['library'] / 'data'
    rpc = InstalledRpc(package, 'desktop/d2/transfer.py', data)
    [lot] = rpc.good('list', query='')['lots']
    source_keys = {'id': lot['id'], 'run_id': fixture['run']}
    run = rpc.good('run', **source_keys)['run']
    view = rpc.good('inspect_result', **source_keys)['view']
    assert view['plan_hash'] == fixture['snapshot']['plan_sha256']
    assert view['job_hash'] == fixture['snapshot']['job_sha256']
    expected = base64.b64decode(rpc.good('export_result', **source_keys)['xlsx'], validate=True)
    [compact] = [item for item in proof['cases'] if item['mode'] == 'compact']
    native = (HERE / compact['workbook']).read_bytes()
    assert sha256(native).hexdigest() == compact['workbook_sha256']
    assert len(checked_workbook(native, lot['id'], run)) == 5
    expected_parts = read_parts(expected)
    assert read_parts(native) == expected_parts
    print(json.dumps({
        'app_sha256': build['app_sha256'], 'workbook': compact['workbook'],
        'native_sha256': compact['workbook_sha256'], 'rpc_sha256': sha256(expected).hexdigest(),
        'run': fixture['run'], 'plan_hash': view['plan_hash'], 'verified_positions': 5,
        'byte_identical_workbook_parts': sorted(expected_parts),
    }, indent=2))


if __name__ == '__main__':
    main()
