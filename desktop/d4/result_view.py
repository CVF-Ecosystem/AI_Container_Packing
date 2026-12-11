"""D4 views and workbook export from one immutable desktop run."""

import base64
from decimal import Decimal
from io import BytesIO
from pathlib import Path
import sqlite3
import subprocess
import sys
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

if not Path(__file__).with_name('cargo_editor.py').is_file():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'd3'))
import cargo_editor

from import_records import validate_bundle

product = cargo_editor.product
storage = cargo_editor.storage
plan_xlsx = product.plan_xlsx

UNKNOWN = 'Chưa xác định vì sao kiện này chưa được xếp.'
NO_PLAN = 'Lần tính này chưa tìm được phương án đạt kiểm tra.'
OMISSION_LABELS = {
    'ITEM_OUT_OF_BOUNDS': 'Kích thước của kiện vượt giới hạn đã khai báo.',
    'ITEM_OVER_PAYLOAD': 'Riêng kiện này đã vượt tải cho phép của container.',
}


def selected_run(data, id, run_id):
    run = storage.dispatch(data, 'run', {'id': id, 'run_id': run_id})['run']
    job, result = run['job'], run['result']
    job_keys = ('job_id', 'job_revision', 'job_hash')
    source = {key: job[key] for key in job_keys}
    if (run['id'] != run_id or job['job_hash'] != product.checks.digest(job, 'Job')
            or result.get('run_id', run_id) != run_id or result['ok'] is not run['ok']
            or any(key in result and result[key] != value for key, value in source.items())):
        raise ValueError('Lần tính đã lưu không khớp nguồn dữ liệu của lô.')
    bundle = result['bundle'] if run['ok'] else None
    checked = None
    if bundle is not None:
        checked = validate_bundle(bundle)
        if (bundle['job'] != job or checked['run_id'] != run_id
                or checked['run_state'] != run['state']):
            raise ValueError('Phương án đã lưu không khớp lần tính và phiên bản đầu vào.')
    return run, checked, source


def report_reason(run, plan, rows, remaining):
    if plan is None:
        result = run['result']
        if run['state'] == 'CANCELED':
            return 'Đã hủy lần tính.'
        if run['state'] == 'TIMEOUT':
            return 'Đã hết thời gian tìm kiếm. ' + NO_PLAN
        return result.get('reason') or NO_PLAN
    if run['state'] == 'TIMEOUT':
        return 'Đã hết thời gian tìm kiếm. Phương án hiển thị đã qua kiểm tra.'
    outside = [row for row in rows if row['placed'] is False and row['target']]
    if not outside:
        return 'Đã xếp đủ các kiện mục tiêu.'
    if all(Decimal(row['mass_kg']) > remaining for row in outside):
        return 'Tải còn lại của phương án này không đủ cho bất kỳ kiện mục tiêu đang ở ngoài.'
    return 'Đã tìm được phương án xếp một phần. Xem lý do đã xác định theo từng kiện.'


def support_uids(top, placements):
    x, y, z = top['body_origin_mm']
    if z == 0:
        return []
    width, depth, _ = top['body_size_mm']
    supports = []
    for lower in placements:
        lx, ly, lz = lower['body_origin_mm']
        lw, ld, lh = lower['body_size_mm']
        if lz + lh == z and lx < x + width and x < lx + lw and ly < y + depth and y < ly + ld:
            supports.append(lower['uid'])
    return sorted(supports)


def replay_manifest(plan):
    ordered = sorted(plan['placements'], key=lambda p: (p['body_origin_mm'][2], p['uid']))
    steps = []
    for number, placement in enumerate(ordered, 1):
        end = placement['body_origin_mm']
        start = [-placement['body_size_mm'][0] - 100, end[1], end[2]]
        segment = {'from_mm': start, 'to_mm': end, 'duration_ms': 1200}
        steps.append({**segment, 'step': number, 'uid': placement['uid'],
                      'orientation': placement['orientation'], 'segments': [segment],
                      'motion_kind': 'AXIS_ALIGNED_TRANSLATIONS', 'path_status': 'NOT_CHECKED'})
    return {'kind': 'ReplayManifest', 'schema_version': '0.2.0',
            'source': {**plan['source'], 'plan_hash': plan['plan_hash']},
            'sequence_id': 'desktop-z-uid-v1-' + plan['plan_hash'],
            'sequence_kind': 'PRESENTATION_ORDER', 'sequence_policy_version': 'desktop-z-uid-v1',
            'scene_transform_id': 'door_front_y_up_v1', 'evidence_kind': 'DERIVED_FROM_SOLVER_PLAN',
            'path_check': {'status': 'NOT_CHECKED', 'method': 'none',
                           'limitations': ['UNVERIFIED_LOADING_PATH', 'OPERATIONAL_SAFETY_NOT_CERTIFIED']},
            'steps': steps}


def inspect_result(data, id, run_id):
    run, checked, source = selected_run(data, id, run_id)
    job = run['job']
    container = job['container']
    payload = Decimal(container['payload_kg'])
    plan = checked['bundle']['plan'] if checked else None
    mass = Decimal(checked['mass_kg']) if checked else None
    remaining = payload - mass if mass is not None else None
    target = set(job['goal']['target_uids'])
    placed = {item['uid']: item for item in plan['placements']} if plan else {}
    omissions = ({item['uid']: item['reason_code'] for item in plan['unplaced']} if plan
                 else run['result'].get('outside_reasons', {}))
    cargo = {item['cargo_type_id']: item for item in job['cargo_types']}
    rows = []
    for unit in sorted(job['cargo_units'], key=lambda unit: unit['uid']):
        uid = unit['uid']
        item = cargo[unit['cargo_type_id']]
        placement = placed.get(uid)
        reason_code = omissions.get(uid)
        reason = OMISSION_LABELS.get(reason_code)
        if plan and not placement and not reason:
            reason = UNKNOWN if uid in target else 'Kiện nằm ngoài mục tiêu lần tính.'
        rows.append({
            'uid': uid, 'sku': item['sku'], 'lot': item['lot'],
            'required': unit['required'], 'target': uid in target,
            'placed': bool(placement) if plan else None, 'reason': reason, 'reason_code': reason_code,
            'input_size': product.cargo_manifest.body_size_mm(item),
            'measured_outer_mm': item.get('measured_outer_mm'),
            'origin': placement['body_origin_mm'] if placement else None,
            'orientation': placement['orientation'] if placement else None,
            'supporters': support_uids(placement, placed.values()) if placement else [],
            'size': placement['body_size_mm'] if placement else None,
            'mass_kg': item['gross_mass_kg'],
        })
    required_uids = [row['uid'] for row in rows if row['required'] and row['placed'] is False]
    return {'view': {
        'id': run['id'], 'lot_id': id, 'revision': run['revision'], 'created_utc': run['created_utc'],
        **source, 'state': run['state'], 'reason': report_reason(run, plan, rows, remaining),
        'replay': replay_manifest(plan) if plan else None,
        'plan_hash': plan['plan_hash'] if plan else None,
        'path_status': 'NOT_CHECKED' if plan else None,
        'validated': plan is not None, 'container': container['interior_mm'],
        'container_id': container['container_id'], 'payload_kg': format(payload, '.3f'),
        'placed': len(placed.keys() & target) if plan else None, 'total': len(target),
        'required_outside': len(required_uids) if plan else None,
        'required_outside_uids': required_uids if plan else None,
        'remaining_kg': format(remaining, '.3f') if remaining is not None else None,
        'mass_kg': format(mass, '.3f') if mass is not None else None, 'rows': rows,
    }}


def worksheet_cell(row, ref, value, style):
    tag = f'{{{plan_xlsx.MAIN}}}'
    cell = ElementTree.fromstring(plan_xlsx.cell(ref, value, style))
    for element in cell.iter():
        element.tag = tag + element.tag
    row.append(cell)


def add_source_dimensions(data, job):
    tag = f'{{{plan_xlsx.MAIN}}}'
    root = ElementTree.fromstring(data)
    rows = root.find(tag + 'sheetData')
    columns = root.find(tag + 'cols')
    unit_types = {unit['uid']: unit['cargo_type_id'] for unit in job['cargo_units']}
    sizes = {
        cargo['cargo_type_id']: (*product.cargo_manifest.body_size_mm(cargo),
                                 *(cargo.get('measured_outer_mm') or (None, None, None)))
        for cargo in job['cargo_types']
    }
    headings = ('Dài thân đầu vào (mm)', 'Rộng thân đầu vào (mm)', 'Cao thân đầu vào (mm)',
                'Dài phủ bì đo được (mm)', 'Rộng phủ bì đo được (mm)', 'Cao phủ bì đo được (mm)')
    first_column = len(columns) + 1
    added_columns = [plan_xlsx.column_name(first_column + offset) for offset in range(len(headings))]
    for number, (column, label) in enumerate(zip(added_columns, headings, strict=True), first_column):
        width = {'min': str(number), 'max': str(number), 'width': '24', 'customWidth': '1'}
        ElementTree.SubElement(columns, tag + 'col', width)
        worksheet_cell(rows[2], column + '3', label, 1)
    for row, uid in zip(rows[3:], sorted(unit_types), strict=True):
        number = row.attrib['r']
        expected = ElementTree.fromstring(plan_xlsx.cell('A' + number, uid, 0)).find('is/t')
        if row.find(f'{tag}c/{tag}is/{tag}t').text != expected.text:
            raise ValueError('Mã kiện trong bảng Excel không khớp nguồn phương án.')
        for column, size in zip(added_columns, sizes[unit_types[uid]], strict=True):
            worksheet_cell(row, column + number, size, 0)
    root.find(tag + 'autoFilter').set('ref', f'A3:{added_columns[-1]}{len(rows)}')
    return ElementTree.tostring(root, encoding='utf-8', xml_declaration=True)


def add_desktop_provenance(workbook, lot_id, version, job):
    """Extend the existing workbook with library metadata and unpacked dimensions."""
    output = BytesIO()
    with ZipFile(BytesIO(workbook)) as source, ZipFile(output, 'w', compression=ZIP_DEFLATED) as target:
        for name in source.namelist():
            data = source.read(name)
            if name == 'xl/worksheets/sheet1.xml':
                root = ElementTree.fromstring(data)
                sheet_data = root.find(f'{{{plan_xlsx.MAIN}}}sheetData')
                tag = f'{{{plan_xlsx.MAIN}}}'
                for index, (label, value) in enumerate([
                    ('Mã lô trong thư viện Desktop', lot_id), ('Phiên bản đầu vào trong thư viện', version),
                ], len(sheet_data) + 1):
                    row = ElementTree.SubElement(sheet_data, tag + 'row', {'r': str(index)})
                    worksheet_cell(row, f'A{index}', label, 0)
                    worksheet_cell(row, f'B{index}', value, 0)
                data = ElementTree.tostring(root, encoding='utf-8', xml_declaration=True)
            elif name == 'xl/worksheets/sheet2.xml':
                data = add_source_dimensions(data, job)
            target.writestr(name, data)
    return output.getvalue()


def export_result(data, id, run_id):
    run, checked, _ = selected_run(data, id, run_id)
    if checked is None:
        raise ValueError('Chỉ xuất Excel khi có phương án đã qua kiểm tra.')
    bundle = checked['bundle']
    projection = product.row_margin.build_projection(
        bundle['job'], bundle['run'], bundle['plan'], product.checks.digest,
    )
    workbook = add_desktop_provenance(plan_xlsx.export_plan(bundle, projection), id, run['revision'], bundle['job'])
    return {'xlsx': base64.b64encode(workbook).decode('ascii')}


def dispatch(data, action, args):
    if action == 'inspect_result':
        return {'ok': True, **inspect_result(data, **args)}
    if action == 'export_result':
        return {'ok': True, **export_result(data, **args)}
    return cargo_editor.dispatch(data, action, args)


def main(dispatcher=dispatch):
    try:
        if len(sys.argv) != 3 or sys.argv[1] != '--rpc':
            raise ValueError('Không mở được thư viện lô hàng.')
        request = storage.read_json(sys.stdin.buffer.read((64 << 20) + 1))
        result = dispatcher(Path(sys.argv[2]), **request)
    except cargo_editor.EditorError as exc:
        result = exc.response()
    except storage.Conflict as exc:
        result = {'ok': False, 'code': 'CONFLICT', 'error': str(exc)}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, AssertionError, RuntimeError,
            sqlite3.Error, subprocess.SubprocessError) as exc:
        result = {'ok': False, 'error': str(exc) or 'Không thể hoàn tất thao tác.'}
    sys.stdout.buffer.write(product.canonical(result))


if __name__ == '__main__':
    main()
