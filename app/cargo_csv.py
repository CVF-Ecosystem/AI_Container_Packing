"""Read a UTF-8 carton manifest before replacing editable rows in the local app."""
import io
import re

from cargo_manifest import normalize_rows


FIELDS = ("sku", "lot", "quantity", "length_mm", "width_mm", "height_mm", "mass_kg", "max_above_kg")
INTEGER_FIELDS = ("quantity", "length_mm", "width_mm", "height_mm")
TEMPLATE = (",".join(FIELDS) + "\r\nDEMO-CARTON,DEMO-LOT,2,500,400,300,10.000,0\r\n").encode("utf-8-sig")


def record(line, separator, line_number):
    # Retain quoting so that the decimal-comma convention is unambiguous.
    # Newlines are excluded by the manifest label and numeric contracts.
    field = re.compile(rf'(?:([^"{separator}]*)|"((?:[^"]|"")*)")(?:{separator}|$)')
    values, quoted = [], []
    position = 0
    while True:
        match = field.match(line, position)
        if match is None:
            raise ValueError(f"Dòng {line_number}: dấu ngoặc kép không hợp lệ.")
        escaped = match[2]
        quoted.append(escaped is not None)
        values.append(escaped.replace('""', '"') if escaped is not None else match[1])
        if len(values) > len(FIELDS):
            raise ValueError(f"Dòng {line_number}: số cột vượt quá tám.")
        position = match.end()
        if position == len(line):
            if line.endswith(separator):
                values.append("")
                quoted.append(False)
            return values, quoted


def read_manifest(data):
    if len(data) > 200000:
        raise ValueError("Tệp CSV vượt giới hạn 200 KB.")
    try:
        contents = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Tệp CSV phải dùng mã UTF-8.") from exc
    with io.StringIO(contents, newline=None) as stream:
        header = stream.readline().rstrip("\n")
        for separator in (",", ";"):
            try:
                names, _ = record(header, separator, 1)
            except ValueError:
                continue
            if len(names) == len(FIELDS) and set(names) == set(FIELDS):
                break
        else:
            if header.lstrip('"').startswith("UID") and "Plan_hash" in header:
                raise ValueError("Dòng 1: đây là CSV vị trí đã xếp. Hãy dùng mẫu danh sách kiện để nhập hàng.")
            raise ValueError("Dòng 1: tiêu đề CSV phải có đủ tám cột như tệp mẫu, mỗi cột một lần.")
        rows = []
        for number, line in enumerate(stream, start=2):
            if len(rows) >= 100:
                raise ValueError(f"Dòng {number}: danh sách vượt 100 dòng hàng.")
            cells, quoted = record(line.rstrip("\n"), separator, number)
            if len(cells) != len(names):
                raise ValueError(f"Dòng {number}: số cột khác tiêu đề.")
            row = dict(zip(names, cells))
            for key in INTEGER_FIELDS:
                value = row[key].strip()
                if not re.fullmatch(r"[0-9]{1,6}", value):
                    raise ValueError(f"Dòng {number}: {key} phải là số nguyên dương.")
                row[key] = int(value)
            for key in ("mass_kg", "max_above_kg"):
                if separator == ";" and quoted[names.index(key)] and "," in row[key]:
                    raise ValueError(f"Dòng {number}: bỏ ngoặc kép quanh {key} khi dùng dấu phẩy thập phân và phân cách cột bằng dấu chấm phẩy.")
                row[key] = row[key].strip().replace(",", ".")
            rows.append(row)
    try:
        return normalize_rows(rows)
    except ValueError as exc:
        match = re.fullmatch(r"Dòng ([0-9]+): (.*)", str(exc))
        if match:
            raise ValueError(f"Dòng {int(match[1])+1}: {match[2]}") from exc
        raise
