"""D3 cargo editor over the existing local D2 library and manifest formats."""

from contextlib import closing
import csv
from decimal import Decimal, InvalidOperation
import io
from pathlib import Path
import re
import sqlite3
import stat
import subprocess
import sys


# In the installed app this file sits beside storage.py. In the source tree it
# sits in desktop/d3 so a D2 source build can't accidentally include it.
if not Path(__file__).with_name('storage.py').is_file():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'd2'))
import storage
from import_records import local_folder, path_info

product = storage.product
manifest, cargo_csv, cargo_xlsx = product.cargo_manifest, product.cargo_csv, product.cargo_xlsx
FIELDS = (*cargo_csv.FIELDS, 'required')
LIMIT = manifest.MAX_DIMENSION_MM
BULGE = 'physical_bulge_faces_mm'
RESERVE = 'uncertainty_reserve_faces_mm'
DIMENSIONS = manifest.DIMENSION_KEYS
LABELS = {
    'sku': 'SKU', 'lot': 'Mã lô hàng', 'quantity': 'Số lượng',
    'length_mm': 'Dài (mm)', 'width_mm': 'Rộng (mm)', 'height_mm': 'Cao (mm)',
    'mass_kg': 'Kg mỗi kiện', 'max_above_kg': 'Kg đặt lên trên', 'required': 'Bắt buộc',
    'dimension_mode': 'Cách khai kích thước', BULGE: 'Độ phồng', RESERVE: 'Khoảng chừa',
    'preset': 'Loại container', 'payload': 'Tải cho phép', 'goal_mode': 'Cách xếp',
}


class EditorError(ValueError):
    def __init__(self, reason, *, source='grid', row=None, field=None, column=None):
        self.reason, self.source, self.row, self.field, self.column = reason, source, row, field, column
        context = []
        if row is not None:
            context.append(f'Dòng {row}')
        if column:
            context.append(f'cột {column}')
        if field:
            context.append(LABELS.get(field, field))
        super().__init__(f'{", ".join(context)}: {reason}' if context else reason)

    def response(self):
        return {'ok': False, 'error': str(self), 'reason': self.reason, 'source': self.source,
                'row': self.row, 'field': self.field, 'column': self.column}


def as_integer(value, maximum, minimum=1):
    if isinstance(value, str) and re.fullmatch(r'[0-9]{1,6}', value.strip()):
        value = int(value)
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f'Nhập số nguyên từ {minimum} đến {maximum}.')
    return value


def cell(field, value):
    if field in ('sku', 'lot'):
        return manifest.label(value, LABELS[field])
    if field == 'quantity':
        return as_integer(value, 100)
    if field in DIMENSIONS:
        return as_integer(value, LIMIT)
    if field in ('mass_kg', 'max_above_kg'):
        if isinstance(value, str):
            value = value.strip().replace(',', '.')
        if field == 'max_above_kg' and value in ('', None):
            return None
        return manifest.kilograms(value, allow_zero=field == 'max_above_kg')
    if type(value) is bool:
        return value
    if isinstance(value, str):
        token = value.strip().casefold()
        if token in ('1', 'true', 'có', 'x'):
            return True
        if token in ('', '0', 'false', 'không'):
            return False
    raise ValueError('Chọn Bắt buộc hoặc nhập Có/Không (1/0).')


def parse_row(data, number, *, source='grid', header=()):
    row = {}
    for field in FIELDS:
        try:
            row[field] = cell(field, data.get(field, False if field == 'required' else None))
        except ValueError as exc:
            column = chr(65 + header.index(field)) if field in header else None
            raise EditorError(str(exc), source=source, row=number, field=field, column=column) from exc
    return row


def faces(field, values, number):
    try:
        if not isinstance(values, list) or len(values) != 6:
            raise ValueError('Nhập đủ sáu mặt theo thứ tự X−, X+, Y−, Y+, Z−, Z+.')
        values = [as_integer(value, LIMIT, 0) for value in values]
        if field == RESERVE and values[4:] != [0, 0]:
            raise ValueError('Nhập 0 mm cho hai mặt Z.')
        return values
    except ValueError as exc:
        raise EditorError(str(exc), row=number, field=field) from exc


def draft_rows(job):
    compatible = product.compatible_job_rows(job)
    rows = compatible if compatible is not None else manifest.rows_from_job(job)
    for row, cargo in zip(rows, job['cargo_types'], strict=True):
        row['required'] = job['goal']['mode'] == 'CAN_ALL_FIT' or row.get('required', False)
        row['dimension_mode'] = cargo['dimension_mode']
        row[BULGE] = cargo[BULGE]
        row[RESERVE] = cargo[RESERVE]
    return {f"{job['job_hash']}:{cargo['cargo_type_id']}": row
            for cargo, row in zip(job['cargo_types'], rows, strict=True)}


def public_row(row, key=None):
    exposed = {field: value for field, value in row.items()
               if field not in ('profile_revision', 'measurement_source')}
    if key is not None:
        exposed.update(row_key=key, measurement_locked='profile_revision' in row)
    return exposed


def view(store, record, job):
    return {'lot': store.lot_view(record, full=True), 'presets': list(product.PRESETS),
            'goal_mode': job['goal']['mode'],
            'rows': [public_row(row, key) for key, row in draft_rows(job).items()]}


def edit_row(data, old_rows, used, number):
    if not isinstance(data, dict):
        raise EditorError('Cần một hàng có đủ các cột hàng hóa.', row=number)
    key = data.get('row_key')
    if key is not None and (not isinstance(key, str) or key not in old_rows or key in used):
        raise EditorError('Mã dòng đã cũ hoặc bị lặp. Mở lại lô rồi sửa dòng này.', row=number)
    if key is not None:
        used.add(key)
    old = old_rows.get(key, {})
    row = parse_row(data, number)
    mode = data.get('dimension_mode', old.get('dimension_mode', 'MEASURED'))
    if mode not in manifest.DIMENSION_MODES:
        raise EditorError('Chọn kích thước phủ bì, danh nghĩa hoặc có độ phồng.',
                          row=number, field='dimension_mode')
    if 'profile_revision' in old:
        for field in ('sku', 'lot', *DIMENSIONS, 'dimension_mode'):
            if old[field] != (mode if field == 'dimension_mode' else row[field]):
                raise EditorError('Giá trị gắn với hồ sơ đo. Thêm dòng mới để khai kích thước khác.',
                                  row=number, field=field)
        row.update(profile_revision=old['profile_revision'], measurement_source=old['measurement_source'])
    row['dimension_mode'] = mode
    for field in (BULGE, RESERVE):
        row[field] = faces(field, data.get(field, old.get(field, [0] * 6)), number)
    try:
        manifest.dimension_data(row)
    except ValueError as exc:
        raise EditorError(str(exc), row=number, field=BULGE) from exc
    return row


def check_total(total, row, number, source='grid', header=()):
    total += row['quantity']
    if total > 100:
        column = chr(65 + header.index('quantity')) if 'quantity' in header else None
        raise EditorError('Giảm số lượng để tổng không vượt 100 kiện.', source=source,
                          row=number, field='quantity', column=column)
    return total


def make_job(old, preset, payload, mode, rows):
    original = draft_rows(old)
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise EditorError('Nhập từ 1 đến 100 dòng hàng, tổng tối đa 100 kiện.', field='quantity')
    edited, used, total = [], set(), 0
    for number, data in enumerate(rows, start=1):
        row = edit_row(data, original, used, number)
        if mode == 'CAN_ALL_FIT':
            row['required'] = True
        total = check_total(total, row, number)
        edited.append(row)
    same_inventory = edited == list(original.values()) and mode == old['goal']['mode']
    if same_inventory and preset == old['container']['container_id'] and payload == old['container']['payload_kg']:
        return old
    if preset not in product.PRESETS:
        if same_inventory and preset == old['container']['container_id']:
            return storage.revise_job(old, payload)
        raise EditorError('Chọn một container ISO để lưu thay đổi cho lô mẫu đã nhập.', field='preset')
    if same_inventory and old['policy']['synthetic_fixture']:
        return product.preset_job(preset, payload)
    return product.preset_job(preset, payload, edited, mode)


def cargo_open(store, id):
    with store.transaction():
        record = store.lot_row(id)
        return view(store, record, store.input_job(id, record['draft_version']))


def cargo_save(store, id, expected_revision, name, preset, payload, goal_mode, rows):
    name = storage.name_for_lot(name)
    try:
        payload = storage.payload_text(payload)
    except ValueError as exc:
        raise EditorError(str(exc), field='payload') from exc
    if not isinstance(preset, str):
        raise EditorError('Chọn loại container.', field='preset')
    if goal_mode not in ('CAN_ALL_FIT', 'BEST_FEASIBLE_PARTIAL'):
        raise EditorError('Chọn xếp đủ hoặc cho phép xếp một phần.', field='goal_mode')
    with store.transaction(write=True):
        record = store.expected(id, expected_revision)
        version = record['draft_version']
        old = store.input_job(id, version)
        job = make_job(old, preset, payload, goal_mode, rows)
        changed = old != job
        if changed:
            product.compatible_job_rows(job)
            version = store.db.execute(
                'SELECT MAX(version) + 1 FROM input_versions WHERE lot_id = ?', (id,),
            ).fetchone()[0]
            store.db.execute('INSERT INTO input_versions VALUES (?, ?, ?, NULL)', (id, version, storage.encode(job)))
        if changed or name != record['name']:
            store.db.execute('''UPDATE lots SET name = ?, updated_utc = ?, revision = revision + 1,
                               draft_version = ? WHERE id = ?''', (name, storage.utc_now(), version, id))
        return view(store, store.lot_row(id), job)


def paste_rows(value):
    if not isinstance(value, str) or len(value.encode('utf-8')) > 200_000:
        raise EditorError('Chia dữ liệu dán thành các phần dưới 200 KB.', source='paste')
    stream = io.StringIO(value.lstrip('\ufeff').rstrip('\r\n'), newline='')
    reader = csv.reader(stream, dialect='excel-tab', strict=True)
    rows, fields, total = [], None, 0
    while True:
        number = reader.line_num + 1
        try:
            values = next(reader)
        except StopIteration:
            break
        except csv.Error as exc:
            raise EditorError('Sửa dấu ngoặc kép trong ô rồi dán lại.', source='paste', row=number) from exc
        if fields is None:
            names = tuple(name.strip().casefold() for name in values)
            if len(names) in (8, 9) and set(names) in (set(FIELDS[:8]), set(FIELDS)):
                fields = names
                continue
            fields = FIELDS if len(values) == 9 else FIELDS[:8]
        if len(values) != len(fields):
            raise EditorError(f'Dán đủ {len(fields)} cột, giữ cả ô trống ở cuối dòng.', source='paste',
                              row=number, column=chr(65 + min(len(values), len(fields))))
        row = parse_row(dict(zip(fields, values)), number, source='paste', header=fields)
        total = check_total(total, row, number, 'paste', fields)
        rows.append(row)
    if not rows:
        raise EditorError('Sao chép ít nhất một dòng hàng từ Excel rồi dán lại.', source='paste')
    return rows


def csv_location(data, number):
    lines = data.decode('utf-8-sig').splitlines()
    for separator in (',', ';'):
        try:
            fields, _ = cargo_csv.record(lines[0], separator, 1)
        except ValueError:
            continue
        if len(fields) == len(cargo_csv.FIELDS) and set(fields) == set(cargo_csv.FIELDS):
            if number > 1:
                line = lines[number - 1]
                try:
                    values, _ = cargo_csv.record(line, separator, number)
                except ValueError:
                    # The released parser stops at the first extra column.
                    # Read the invalid line only to locate that column.
                    try:
                        values = next(csv.reader([line], delimiter=separator, strict=True))
                    except csv.Error:
                        return fields, {}, None
                return fields, dict(zip(fields, values)), len(values) if len(values) != len(fields) else None
            return fields, {}, None
    return (), {}, None


def xlsx_location(parts, number):
    xs = cargo_xlsx
    links = xs.relationships(parts, 'xl/_rels/workbook.xml.rels', 'xl')
    tab = parts['xl/workbook.xml'].find(xs.NS + 'sheets/' + xs.NS + 'sheet')
    _, sheet = links[tab.attrib[xs.REL + 'id']]
    records = parts[sheet].findall(xs.NS + 'sheetData/' + xs.NS + 'row')
    strings = [xs.text_value(item) for item in parts.get('xl/sharedStrings.xml', [])]
    styles = xs.number_styles(parts.get('xl/styles.xml'))
    header = [None] * 8
    values = {}
    for index in (1, number) if number > 1 else (1,):
        seen = set()
        for entry in records[index - 1].findall(xs.NS + 'c'):
            address = entry.get('r', '')
            if (not re.fullmatch(r'[A-H][1-9][0-9]{0,2}', address)
                    or address[1:] != str(index) or address in seen):
                return header, values, address[:1] or None
            seen.add(address)
            offset = ord(address[0]) - 65
            field = header[offset]
            try:
                value = xs.cell_value(entry, strings, styles)
            except (ValueError, IndexError, InvalidOperation) as exc:
                raise EditorError(str(exc), source='file', row=index, field=field, column=address[0]) from exc
            if index == 1:
                header[offset] = value
            elif field:
                values[field] = format(value, 'f') if isinstance(value, Decimal) else value
    return header, values, None


def diagnostic(exc, locate):
    match = re.fullmatch(r'Dòng (\d+): (.+)', str(exc), re.S)
    if not match:
        return EditorError(str(exc), source='file')
    number, reason = int(match[1]), match[2]
    field = next((name for name in cargo_csv.FIELDS if name in reason), None)
    if field is None and 'Tổng số kiện' in reason:
        field = 'quantity'
    column = None
    try:
        header, values, offset = locate(number)
        if field is None and number > 1 and values and offset is None:
            parse_row(values, number, source='file', header=header)
        if field is not None and field in header:
            column = chr(65 + header.index(field))
        elif isinstance(offset, int):
            column = chr(65 + min(offset, len(header)))
        elif isinstance(offset, str):
            column = offset
    except EditorError as detailed:
        return detailed
    except (ValueError, IndexError, KeyError, TypeError, AttributeError):
        pass
    return EditorError(reason, source='file', row=number, field=field, column=column)


def file_rows(path):
    try:
        requested = Path(path)
        suffix = requested.suffix.lower()
        if suffix not in ('.csv', '.xlsx'):
            raise ValueError('Chọn tệp danh sách hàng .csv hoặc .xlsx.')
        file = local_folder(requested.parent) / requested.name
        if not stat.S_ISREG(path_info(file).st_mode):
            raise ValueError('Chọn một tệp danh sách hàng thông thường trên ổ cục bộ.')
        with file.open('rb') as source:
            data = source.read((200_000 if suffix == '.csv' else cargo_xlsx.MAX_UPLOAD) + 1)
    except OSError as exc:
        raise EditorError('Không đọc được tệp. Kiểm tra đường dẫn và quyền mở tệp.', source='file') from exc
    except (ValueError, TypeError) as exc:
        raise EditorError(str(exc), source='file') from exc
    if suffix == '.csv':
        try:
            return cargo_csv.read_manifest(data)
        except ValueError as exc:
            raise diagnostic(exc, lambda number: csv_location(data, number)) from exc
    try:
        return cargo_xlsx.read_manifest(data)
    except ValueError as exc:
        raise diagnostic(exc, lambda number: xlsx_location(cargo_xlsx.read_parts(data), number)) from exc


def cargo_preview(path=None, paste=None):
    if (path is None) == (paste is None):
        raise ValueError('Chọn một tệp hoặc dán một bảng dữ liệu.')
    rows = paste_rows(paste) if path is None else file_rows(path)
    return {'rows': [public_row(dict(row, required=row.get('required', False))) for row in rows]}


def dispatch(data, action, args):
    if action == 'cargo_preview':
        result = cargo_preview(**args)
    elif action in ('cargo_open', 'cargo_save'):
        data.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(data / 'library.sqlite3', timeout=10)) as db:
            store = storage.Store(data, db)
            command = cargo_open if action == 'cargo_open' else cargo_save
            result = command(store, **args)
    else:
        return storage.dispatch(data, action, args)
    return {'ok': True, **result}


def main():
    try:
        if len(sys.argv) != 3 or sys.argv[1] != '--rpc':
            raise ValueError('Không mở được thư viện lô hàng.')
        request = storage.read_json(sys.stdin.buffer.read((64 << 20) + 1))
        result = dispatch(Path(sys.argv[2]), **request)
    except EditorError as exc:
        result = exc.response()
    except storage.Conflict as exc:
        result = {'ok': False, 'code': 'CONFLICT', 'error': str(exc)}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, AssertionError, RuntimeError,
            sqlite3.Error, subprocess.SubprocessError) as exc:
        result = {'ok': False, 'error': str(exc) or 'Không thể hoàn tất thao tác.'}
    sys.stdout.buffer.write(product.canonical(result))


if __name__ == '__main__':
    main()
