"""Run the D4 RPC against a disposable local library and read its Excel output."""

from base64 import b64decode
from contextlib import closing
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DEFAULT_ENTRY = ROOT / 'desktop/d4/result_view.py'
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def call(data, entry, action, *, success=True, **args):
    request = json.dumps({'action': action, 'args': args}).encode()
    response = subprocess.run(
        [sys.executable, '-E', '-s', '-B', str(entry), '--rpc', str(data)],
        input=request, capture_output=True, cwd=ROOT, check=True, timeout=70,
    )
    result = json.loads(response.stdout)
    assert result['ok'] is success, result
    return result


def cell_value(cell):
    return cell.findtext(NS + 'is/' + NS + 't', cell.findtext(NS + 'v'))


def read_workbook(encoded):
    with ZipFile(BytesIO(b64decode(encoded, validate=True))) as workbook:
        assert workbook.testzip() is None
        assert not any('externalLinks' in name or 'vbaProject' in name for name in workbook.namelist())
        sheets = [ET.fromstring(workbook.read(f'xl/worksheets/sheet{number}.xml')) for number in (1, 2)]
    assert not any(sheet.findall('.//' + NS + 'f') for sheet in sheets)
    summary, details = (sheet.find(NS + 'sheetData') for sheet in sheets)
    summary_values = {cell_value(row[0]): cell_value(row[1]) for row in summary if len(row) >= 2}
    headers = [cell_value(cell) for cell in details[2]]
    detail_values = {}
    for row in details[3:]:
        assert row[0].attrib['t'] == 'inlineStr'
        values = dict(zip(headers, (cell_value(cell) for cell in row), strict=True))
        uid = values['UID']
        assert uid not in detail_values
        detail_values[uid] = values
    return summary_values, detail_values


def verify_export(rpc, lot, view):
    result = rpc('export_result', id=lot, run_id=view['id'])
    summary, details = read_workbook(result['xlsx'])
    assert summary['Mã lô trong thư viện Desktop'] == lot
    assert summary['Phiên bản đầu vào trong thư viện'] == str(view['revision'])
    assert summary['Mã lần chạy'] == view['id']
    assert summary['Job SHA-256'] == view['job_hash']
    assert details.keys() == {row['uid'] for row in view['rows']}
    for row in view['rows']:
        detail = details[row['uid']]
        assert detail['SKU'] == row['sku'] and detail['Lô'] == row['lot']
        assert [int(detail[f'{axis} thân đầu vào (mm)']) for axis in ('Dài', 'Rộng', 'Cao')] == row['input_size']
        assert [detail[f'{axis} phủ bì đo được (mm)'] for axis in ('Dài', 'Rộng', 'Cao')] == (
            list(map(str, row['measured_outer_mm'])) if row['measured_outer_mm'] else [None] * 3
        )
        assert [detail[f'{axis} (mm)'] for axis in 'XYZ'] == (
            list(map(str, row['origin'])) if row['placed'] else [None] * 3
        )
        assert detail['Lý do'] == row['reason_code']
    return sha256(b64decode(result['xlsx'])).hexdigest()


def main(entry):
    with TemporaryDirectory(dir=HERE, prefix='.result-backend-') as scratch:
        data = Path(scratch) / 'library'

        def rpc(action, **args):
            return call(data, entry, action, **args)

        def save(lot, rows, payload='1000', goal_mode='CAN_ALL_FIT'):
            return rpc('cargo_save', id=lot['id'], expected_revision=lot['revision'], name=lot['name'],
                       preset='20DC', payload=payload, rows=rows, goal_mode=goal_mode)['lot']

        def solve(lot):
            run = rpc('solve', id=lot['id'], expected_revision=lot['revision'], request_id=uuid4().hex)['run']
            return rpc('inspect_result', id=lot['id'], run_id=run['id'])['view']

        lot = rpc('create', name='D4 synthetic comparison')['lot']
        rows = rpc('cargo_preview', paste='001\tLOT-X\t1\t100\t90\t80\t8\t0\ttrue\n'
                                         '002\tLOT-Y\t1\t110\t90\t80\t12\t0\tfalse\n'
                                         '003\tLOT-Z\t1\t120\t90\t80\t21\t0\tfalse')['rows']
        lot = save(lot, rows)
        first = solve(lot)
        assert (first['placed'], first['total'], first['mass_kg'], first['remaining_kg'], first['required_outside']) == (3, 3, '41.000', '959.000', 0), first
        first_book = verify_export(rpc, lot['id'], first)

        edited = deepcopy(rows)
        edited[0]['length_mm'] = 125
        lot = save(lot, edited, payload='20', goal_mode='BEST_FEASIBLE_PARTIAL')
        second = solve(lot)
        assert (second['placed'], second['total'], second['mass_kg'], second['remaining_kg']) == (2, 3, '20.000', '0.000')
        by_sku = {row['sku']: row for row in second['rows']}
        assert by_sku['003']['reason_code'] == 'ITEM_OVER_PAYLOAD' and not by_sku['003']['placed']
        old_uid = next(row['uid'] for row in first['rows'] if row['sku'] == '001')
        assert by_sku['001']['uid'] == old_uid
        assert by_sku['001']['input_size'] == by_sku['001']['measured_outer_mm'] == [125, 90, 80]
        assert second['revision'] > first['revision'] and second['job_hash'] != first['job_hash']
        assert rpc('inspect_result', id=lot['id'], run_id=first['id'])['view'] == first
        second_book = verify_export(rpc, lot['id'], second)

        lot = save(lot, edited, payload='15', goal_mode='BEST_FEASIBLE_PARTIAL')
        partial = solve(lot)
        assert partial['placed'] == 1 and partial['remaining_kg'] == '7.000'
        unknown = next(row for row in partial['rows'] if row['sku'] == '002')
        assert unknown['placed'] is False and unknown['reason_code'] == 'UNKNOWN'
        assert 'Chưa xác định' in unknown['reason']

        lot = save(lot, edited, payload='7', goal_mode='BEST_FEASIBLE_PARTIAL')
        no_plan = solve(lot)
        assert no_plan['validated'] is False and no_plan['placed'] is None
        assert no_plan['remaining_kg'] is None and all(row['placed'] is None for row in no_plan['rows'])
        rpc('export_result', id=lot['id'], run_id=no_plan['id'], success=False)

        other = rpc('create', name='D4 different lot')['lot']
        for action in ('inspect_result', 'export_result'):
            rpc(action, id=other['id'], run_id=first['id'], success=False)
        with closing(sqlite3.connect(data / 'library.sqlite3')) as db:
            # Create a cross-version mismatch in the disposable library only.
            db.execute('UPDATE runs SET input_version = ? WHERE id = ?', (second['revision'], first['id']))
            db.commit()
        for action in ('inspect_result', 'export_result'):
            rpc(action, id=lot['id'], run_id=first['id'], success=False)
        return {'entry_sha256': sha256(entry.read_bytes()).hexdigest(),
                'first_view': first, 'second_view': second, 'partial_view': partial, 'no_plan_view': no_plan,
                'xlsx_sha256': [first_book, second_book], 'cross_lot_refused': True,
                'cross_version_mismatch_refused': True, 'no_plan_export_refused': True}


if __name__ == '__main__':
    selected_entry = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else DEFAULT_ENTRY
    print(json.dumps(main(selected_entry), ensure_ascii=True, indent=2))
