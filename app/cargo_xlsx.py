"""Read a bounded, value-only SpreadsheetML manifest without starting Excel."""
from copy import copy
import io
import posixpath
import re
import zipfile
import zlib
from decimal import Decimal, InvalidOperation
from xml.etree import ElementTree as ET

from cargo_csv import FIELDS, INTEGER_FIELDS
from cargo_manifest import normalize_rows

MAX_UPLOAD = 2_000_000
MAX_PART = 5_000_000
MAX_TOTAL = 10_000_000
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PACKAGE_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
PARTS = re.compile(r"(?:\[Content_Types\]\.xml|_rels/\.rels|docProps/(?:app|core|custom)\.xml|xl/(?:workbook|styles|sharedStrings)\.xml|xl/_rels/workbook\.xml\.rels|xl/theme/theme[0-9]+\.xml|xl/worksheets/[^/]+\.xml)")
BAD_PACKAGE = "Chỉ hỗ trợ tệp .xlsx thông thường, gồm một trang tính và các ô giá trị."


class LimitedTree(ET.TreeBuilder):
    def __init__(self):
        super().__init__()
        self.nodes = self.depth = 0

    def start(self, tag, attrs):
        self.nodes += 1
        self.depth += 1
        if self.depth > 64 or self.nodes > 60000:
            raise ValueError("Cấu trúc XML quá lớn.")
        return super().start(tag, attrs)

    def end(self, tag):
        self.depth -= 1
        return super().end(tag)

    def doctype(self, name, pubid, system):
        raise ValueError("Tệp Excel có kiểu tài liệu XML không được hỗ trợ.")


def read_parts(data):
    if not 0 < len(data) <= MAX_UPLOAD:
        raise ValueError("Tệp Excel phải nằm trong giới hạn 2 MB.")
    result = {}
    total = 0
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        if len(entries) > 100 or sum(x.file_size for x in entries) > MAX_TOTAL:
            raise ValueError("Tệp Excel vượt giới hạn giải nén.")
        seen = set()
        for item in entries:
            path = item.filename
            if (item.orig_filename != path or path.casefold() in seen or
                any(v in ("", ".", "..") for v in path.rstrip("/").split("/")) or
                any(ch in path for ch in "\\:%") or item.flag_bits & 1 or item.file_size > MAX_PART):
                raise ValueError(BAD_PACKAGE)
            seen.add(path.casefold())
            if item.is_dir() and not item.file_size:
                continue
            if not PARTS.fullmatch(path):
                raise ValueError(BAD_PACKAGE)
            if item.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError(BAD_PACKAGE)
            # ZipExtFile normally stops at the member size claimed in the directory.
            # Read one extra byte under our own cap so a short declaration is detectable.
            cap = min(MAX_PART, MAX_TOTAL - total) + 1
            bounded = copy(item)
            bounded.file_size = cap
            with archive.open(bounded) as member:
                content = member.read(cap)
            total += len(content)
            if len(content) != item.file_size or len(content) > MAX_PART or total > MAX_TOTAL:
                raise ValueError("Dữ liệu giải nén không hợp lệ.")
            result[path] = ET.fromstring(content, parser=ET.XMLParser(target=LimitedTree()))
    return result


def relationships(parts, name, base):
    links = {}
    for item in parts[name]:
        target = item.get("Target", "")
        if (item.tag != PACKAGE_REL+"Relationship" or item.get("TargetMode", "Internal") != "Internal"
                or re.search(r"[:\\%?#]", target) or ".." in target.split("/")):
            raise ValueError("Tệp chứa liên kết ngoài hoặc đường dẫn chưa hỗ trợ.")
        path = target[1:] if target.startswith("/") else posixpath.join(base, target)
        key = item.get("Id")
        if not key or key in links or path not in parts:
            raise ValueError(BAD_PACKAGE)
        links[key] = (item.get("Type", "").rsplit("/", 1)[-1], path)
    return links


def excel_text(value):
    # OOXML escapes a literal "_x0041_" as "_x005F_x0041_"; decode just once.
    decoded = re.sub(r"_x([0-9a-fA-F]{4})_", lambda m: chr(int(m[1], 16)), value)
    try:
        return decoded.encode("utf-16-le", errors="surrogatepass").decode("utf-16-le")
    except UnicodeError as exc:
        raise ValueError("Ô văn bản chứa mã Unicode không hợp lệ.") from exc


def text_value(node):
    if node is None:
        raise ValueError("Thiếu dữ liệu trong ô văn bản.")
    return "".join(excel_text(t.text or "") for t in node.findall(NS+"t") + node.findall(NS+"r/"+NS+"t"))


def number_styles(styles):
    if styles is None:
        return [True]
    custom = {int(x.attrib["numFmtId"]): x.attrib["formatCode"]
              for x in styles.findall(NS+"numFmts/"+NS+"numFmt")}
    xfs = styles.findall(NS+"cellXfs/"+NS+"xf")
    allowed = []
    for xf in xfs:
        fmt = int(xf.get("numFmtId", "0"))
        # Accept General and plain numeric formats. Dates, times and percentages
        # have different semantics from millimetres and kilograms.
        allowed.append(fmt in (0, 1, 2, 3, 4, 11, 48) or
                       bool(re.fullmatch(r"[0#,.]+", custom.get(fmt, ""))))
    return allowed or [True]


def cell_value(cell, strings, styles):
    kind = cell.get("t", "n")
    value = cell.findtext(NS+"v")
    if cell.find(NS+"f") is not None:
        raise ValueError("Cần giá trị tĩnh thay cho công thức.")
    if kind == "str" and value is not None:
        return excel_text(value)
    if kind == "inlineStr":
        return text_value(cell.find(NS+"is"))
    if kind == "s" and value is not None and re.fullmatch("[0-9]{1,6}", value):
        return strings[int(value)]
    if kind != "n":
        raise ValueError("Kiểu ô không được hỗ trợ. Dùng văn bản hoặc số.")
    if value is None:
        return None
    style = cell.get("s", "0")
    if not re.fullmatch("[0-9]{1,5}", style) or not styles[int(style)]:
        raise ValueError("Ô số phải dùng định dạng số thông thường.")
    if len(value) > 48 or not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]{1,3})?", value):
        raise ValueError("Số trong ô không hợp lệ.")
    return Decimal(value)


def cargo_row(values, keys):
    row = dict(zip(keys, values))
    for key in ("sku", "lot"):
        if not isinstance(row[key], str):
            raise ValueError(f"{key} phải là ô văn bản.")
    for key in INTEGER_FIELDS:
        n = row[key]
        if isinstance(n, str) and re.fullmatch(r"[0-9]{1,6}", n.strip()):
            n = Decimal(n.strip())
        if not isinstance(n, Decimal) or n != n.to_integral_value() or not 1 <= n <= 100000:
            raise ValueError(f"{key} phải là ô số nguyên dương.")
        row[key] = int(n)
    for key in ("mass_kg", "max_above_kg"):
        n = row[key]
        if isinstance(n, str):
            n = n.strip()
            if re.fullmatch(r"(?:0|[1-9][0-9]{0,5})(?:[.,][0-9]{1,3})?", n):
                n = Decimal(n.replace(",", "."))
        if key == "max_above_kg" and n in (None, ""):
            row[key] = None
        elif not isinstance(n, Decimal) or not 0 <= n <= Decimal("999999.999") or n != n.quantize(Decimal(".001")):
            raise ValueError(f"{key} cần ô số kg với tối đa ba chữ số thập phân.")
        else:
            row[key] = "0.000" if n.is_zero() else format(n, ".3f")
    return row


def read_sheet(parts):
    root_links = relationships(parts, "_rels/.rels", "")
    if ("officeDocument", "xl/workbook.xml") not in root_links.values():
        raise ValueError(BAD_PACKAGE)
    book = parts["xl/workbook.xml"]
    normal_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"
    content_types = parts["[Content_Types].xml"]
    overrides = [x.get("ContentType") for x in content_types if x.get("PartName") == "/xl/workbook.xml"]
    defaults = [x.get("ContentType") for x in content_types if x.get("Extension") == "xml"]
    if (overrides or defaults) != [normal_type]:
        raise ValueError(BAD_PACKAGE)
    tabs = book.findall(NS+"sheets/"+NS+"sheet")
    if len(tabs) != 1 or tabs[0].get("state", "visible") != "visible":
        raise ValueError("Tệp phải có đúng một trang tính đang hiển thị.")
    links = relationships(parts, "xl/_rels/workbook.xml.rels", "xl")
    kind, path = links[tabs[0].attrib[REL+"id"]]
    if kind != "worksheet" or [p for p in parts if p.startswith("xl/worksheets/")] != [path]:
        raise ValueError(BAD_PACKAGE)
    sheet = parts[path]
    if book.find(NS+"externalReferences") is not None or book.findall(NS+"definedNames/"+NS+"definedName"):
        raise ValueError("Mẫu Excel cần dữ liệu tĩnh, không có tham chiếu ngoài hoặc tên công thức.")
    if any(sheet.find(NS+tag) is not None for tag in ("oleObjects", "controls", "drawing", "hyperlinks")):
        raise ValueError(BAD_PACKAGE)
    if sheet.tag != NS+"worksheet" or sheet.find(NS+"mergeCells") is not None:
        raise ValueError("Trang tính phải là bảng dữ liệu, không gộp ô.")
    strings = [text_value(item) for item in parts.get("xl/sharedStrings.xml", [])]
    styles = number_styles(parts.get("xl/styles.xml"))
    keys = None
    rows = []
    for i, row in enumerate(sheet.findall(NS+"sheetData/"+NS+"row"), 1):
        try:
            if i > 101 or row.get("r", str(i)) != str(i):
                raise ValueError("Hàng trống, không liên tục hoặc vượt giới hạn 100 dòng hàng.")
            values = [None]*8
            used = set()
            for cell in row.findall(NS+"c"):
                ref = re.fullmatch(r"([A-H])([1-9][0-9]{0,2})", cell.get("r", ""))
                if not ref or int(ref[2]) != i or ref[1] in used:
                    raise ValueError("Địa chỉ ô trùng hoặc nằm ngoài tám cột.")
                used.add(ref[1])
                values[ord(ref[1])-65] = cell_value(cell, strings, styles)
            if keys is None:
                if set(values) != set(FIELDS):
                    raise ValueError("Tiêu đề phải khớp tám cột trong mẫu Excel.")
                keys = values
            else:
                rows.append(cargo_row(values, keys))
        except (ValueError, IndexError, InvalidOperation) as exc:
            raise ValueError(f"Dòng {i}: {exc}") from exc
    try:
        return normalize_rows(rows)
    except ValueError as exc:
        match = re.fullmatch(r"Dòng ([0-9]+): (.*)", str(exc))
        if match:
            raise ValueError(f"Dòng {int(match[1]) + 1}: {match[2]}") from exc
        raise


def read_manifest(data):
    try:
        return read_sheet(read_parts(data))
    except (ET.ParseError, zipfile.BadZipFile, LookupError, OSError, EOFError, RuntimeError, zlib.error) as exc:
        raise ValueError(BAD_PACKAGE) from exc
