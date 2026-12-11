"""Verify a received synthetic lot using only the installed Python runtime and stdlib."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from io import BytesIO
from zipfile import ZipFile
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
XML = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'

def rpc(package, data, action, **args):
    response = subprocess.run(
        [str(package/'runtime/python/python.exe'), '-E', '-s', '-B',
         str(package/'desktop/d2/transfer.py'), '--rpc', str(data)],
        cwd=package, input=json.dumps({'action': action, 'args': args}).encode('utf-8'),
        capture_output=True, check=True, timeout=180)
    result = json.loads(response.stdout)
    if not result['ok']:
        raise ValueError(result)
    return result

def records(raw, sheet):
    with ZipFile(BytesIO(raw)) as f:
        root = ET.fromstring(f.read(f'xl/worksheets/sheet{sheet}.xml'))
    for row in root.findall(f'{XML}sheetData/{XML}row'):
        fields = {}
        for cell in row.findall(f'{XML}c'):
            col = cell.attrib['r'].rstrip('0123456789')
            fields[col] = ''.join(cell.itertext()) or None
        yield fields

def workbook_facts(raw):
    overview = {r.get('A'): r.get('B') for r in records(raw,1)}
    rows = list(records(raw,2))
    return {
        'lot':overview['Mã lô trong thư viện Desktop'], 'revision':overview['Phiên bản đầu vào trong thư viện'],
        'run':overview['Mã lần chạy'], 'plan':overview['Plan SHA-256'], 'mass':overview['Tải trọng đã xếp (kg)'],
        'payload':overview['Tải hàng cho phép (kg)'],
        'uids':[{k:r.get(k) for k in ('A','B','F','N','O','P')} for r in rows[3:]],
    }

def verify(package, scratch):
    expected = json.loads((HERE/'expected.json').read_bytes())
    source = HERE/'example.cllot'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == expected['file_sha256'], 'Transfer file mismatch'
    assert hashlib.sha256((package/'ContainerLab.exe').read_bytes()).hexdigest() == expected['exe_sha256'], 'Unexpected executable'
    with tempfile.TemporaryDirectory(dir=scratch, prefix='d5-receiver-') as temp:
        data = Path(temp)/'library'
        imported = rpc(package, data, 'import_lot', path=str(source))
        assert imported['id'] == expected['id'] and imported['inserted'] == 1
        for run in expected['workbooks']:
            workbook = rpc(package, data, 'export_result', id=expected['id'], run_id=run['run'])
            assert workbook_facts(base64.b64decode(workbook['xlsx'],validate=True)) == run, 'Workbook source mismatch'
        again = rpc(package,data,'import_lot',path=str(source))
        assert again['inserted'] == 0 and again['skipped'] == 1
        return {'verified_runs':[r['run'] for r in expected['workbooks']], 'repeat_import_skipped':True,
                'temporary_library_removed_on_exit':True}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('package',type=Path)
    parser.add_argument('--scratch',type=Path,default=HERE)
    args=parser.parse_args()
    print(json.dumps(verify(args.package.resolve(),args.scratch.resolve()),indent=2))
