"""Write an offline Excel report from the selected immutable packing snapshot."""
from datetime import date
from decimal import Decimal
from io import BytesIO
from math import prod
import re
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
CONTENT_TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"
SHEET_NAMES = ("Tổng quan", "Review_hien_truong")
MODES = {
    "MEASURED": "Theo kích thước phủ bì",
    "NOMINAL": "Danh nghĩa",
    "CONSERVATIVE": "Danh nghĩa cộng phồng",
}


def column_name(number):
    letters = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def cell(ref, value, style):
    if value is None:
        return f'<c r="{ref}" s="{style}"/>'
    if isinstance(value, (int, Decimal)):
        return f'<c r="{ref}" s="{style}"><v>{value}</v></c>'
    # Explicit text cells preserve leading zeros, punctuation and formula-like labels.
    text = escape(re.sub(r'_(?=x[0-9a-fA-F]{4}_)', '_x005F_', str(value)))
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{text}</t></is></c>'


def worksheet(rows, widths, header, feedback_from=None):
    columns = "".join(f'<col min="{i}" max="{i}" width="{width}" customWidth="1"/>'
                      for i, width in enumerate(widths, 1))
    data = []
    for index, values in enumerate(rows, 1):
        fields = []
        for column, value in enumerate(values, 1):
            style = 1 if index in (1, header) else 0
            if index > header and feedback_from is not None and feedback_from <= column < feedback_from + 5:
                style = 2
            fields.append(cell(column_name(column) + str(index), value, style))
        data.append(f'<row r="{index}">{"".join(fields)}</row>')
    view = ""
    filter_range = ""
    if feedback_from is not None:
        view = (f'<sheetViews><sheetView workbookViewId="0"><pane xSplit="1" ySplit="{header}" '
                f'topLeftCell="B{header+1}" activePane="bottomRight" state="frozen"/></sheetView></sheetViews>')
        filter_range = f'<autoFilter ref="A{header}:{column_name(len(widths))}{len(rows)}"/>'
    return (f'<worksheet xmlns="{MAIN}">{view}<cols>{columns}</cols>'
            f'<sheetData>{"".join(data)}</sheetData>{filter_range}</worksheet>')


STYLES = f'''<styleSheet xmlns="{MAIN}">
<fonts count="2">
  <font><sz val="11"/><name val="Calibri"/></font>
  <font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
</fonts>
<fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>
  <fill><patternFill patternType="solid"><fgColor rgb="FF174437"/><bgColor indexed="64"/></patternFill></fill>
  <fill><patternFill patternType="solid"><fgColor rgb="FFEAF4FB"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="3">
  <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
  <xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFill="1" applyFont="1"/>
  <xf numFmtId="49" fontId="0" fillId="3" borderId="0" xfId="0" applyFill="1" applyNumberFormat="1"/>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>'''


def make_workbook(summary, details):
    content_types = (
        f'<Types xmlns="{CONTENT_TYPES}">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
    )
    stem = "application/vnd.openxmlformats-officedocument.spreadsheetml"
    parts = [("workbook.xml", "sheet.main"), ("styles.xml", "styles"),
             ("worksheets/sheet1.xml", "worksheet"), ("worksheets/sheet2.xml", "worksheet")]
    content_types += "".join(f'<Override PartName="/xl/{path}" ContentType="{stem}.{kind}+xml"/>'
                             for path, kind in parts) + "</Types>"
    workbook = (
        f'<workbook xmlns="{MAIN}" xmlns:r="{REL}"><bookViews><workbookView/></bookViews><sheets>'
        + "".join(f'<sheet name="{name}" sheetId="{i}" r:id="rId{i}"/>'
                  for i, name in enumerate(SHEET_NAMES, 1)) + "</sheets></workbook>"
    )
    relations = "".join(f'<Relationship Id="rId{i}" Type="{REL}/{kind}" Target="{target}"/>'
                        for i, (kind, target) in enumerate(
                            (("worksheet", "worksheets/sheet1.xml"), ("worksheet", "worksheets/sheet2.xml"),
                             ("styles", "styles.xml")), 1))
    files = {
        "[Content_Types].xml": content_types,
        "_rels/.rels": (f'<Relationships xmlns="{PACKAGE_REL}"><Relationship Id="rId1" '
                        f'Type="{REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>'),
        "xl/workbook.xml": workbook,
        "xl/_rels/workbook.xml.rels": f'<Relationships xmlns="{PACKAGE_REL}">{relations}</Relationships>',
        "xl/styles.xml": STYLES,
        "xl/worksheets/sheet1.xml": summary,
        "xl/worksheets/sheet2.xml": details,
    }
    output = BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for path, xml in files.items():
            archive.writestr(path, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + xml)
    return output.getvalue()


def export_plan(bundle, projection):
    job, run, plan = (bundle[key] for key in ("job", "run", "plan"))
    container = job["container"]
    cargo_types = {item["cargo_type_id"]: item for item in job["cargo_types"]}
    units = {item["uid"]: item for item in job["cargo_units"]}
    placed = {item["uid"]: item for item in plan["placements"]}
    unplaced = {item["uid"]: item for item in plan["unplaced"]}
    targets = set(job["goal"]["target_uids"])
    required = {uid for uid, item in units.items() if item["required"]}
    mass = sum((Decimal(cargo_types[units[uid]["cargo_type_id"]]["gross_mass_kg"]) for uid in placed), Decimal(0))
    volume = sum(prod(item["body_size_mm"]) for item in placed.values())
    route = "Chưa kiểm tra đường đưa kiện qua cửa. Vị trí dưới đây là phương án bố trí."
    summary = [
        ["PHƯƠNG ÁN ĐÓNG HÀNG · MỘT CONTAINER"],
        ["Ghi quan sát theo UID tại vùng màu xanh nhạt trong Review_hien_truong."],
        ["Thông tin", "Giá trị"],
        ["Ngày xuất", date.today().strftime("%d-%m-%Y")],
        ["Container", container["container_id"]],
        ["Lọt lòng D × R × C (mm)", " × ".join(map(str, container["interior_mm"]))],
        ["Nguồn kích thước container", container["source"]["reference"]],
        ["Phiên bản nguồn container", container["source"]["revision"]],
        ["Kiện mục tiêu đã xếp / tổng", f"{len(targets & placed.keys())}/{len(targets)}"],
        ["Kiện bắt buộc đã xếp / tổng", f"{len(required & placed.keys())}/{len(required)}"],
        ["Kiện chưa xếp trong mục tiêu", len(targets - placed.keys())],
        ["Kiện ngoài mục tiêu", len(units.keys() - targets)],
        ["Tải trọng đã xếp (kg)", mass],
        ["Tải hàng cho phép (kg)", Decimal(container["payload_kg"])],
        ["Thể tích thân kiện đã xếp (m³)", Decimal(volume) / 10**9],
        ["Thể tích lọt lòng (m³)", Decimal(prod(container["interior_mm"])) / 10**9],
        ["Mục tiêu", job["goal"]["mode"]],
        ["Kết quả mục tiêu", plan["goal_result"]],
        ["Kiểm tra phương án", plan["plan_validation"]],
        ["Trạng thái lần chạy", run["run_state"]],
        ["Đường đưa hàng", route],
        ["Mã Job", job["job_id"]],
        ["Phiên bản Job", job["job_revision"]],
        ["Job SHA-256", job["job_hash"]],
        ["Mã lần chạy", run["run_id"]],
        ["Plan SHA-256", plan["plan_hash"]],
        ["Phiên bản kiểm tra", plan["validation_policy_version"]],
        ["Phép kiểm", "Kết quả", "Phạm vi"],
        *[[item["id"], item["status"], "Bắt buộc" if item["required"] else "Tùy chọn"] for item in plan["checks"]],
    ]
    header = [
        "UID", "SKU", "Lô", "Mục tiêu", "Bắt buộc", "Trạng thái", "Lý do",
        "Cách tính kích thước", "Hồ sơ", "Khối lượng (kg)", "Dài thân (mm)", "Rộng thân (mm)", "Cao thân (mm)",
        "X (mm)", "Y (mm)", "Z (mm)", "Hướng", "Dư ngang Y (mm)", "Phạm vi hoặc lý do N/A",
        "Kết quả quan sát", "Vị trí cần đổi / vướng thao tác / sai số (mm)", "Người ghi", "Ngày giờ", "Nguồn ảnh / ghi chép",
        "Nguồn kích thước kiện",
        "Dự phòng X−/X+/Y−/Y+ (mm)",
    ]
    details = [["ĐỐI CHIẾU TỪNG KIỆN"], [run["run_id"]], header]
    for uid in sorted(units):
        unit = units[uid]
        cargo = cargo_types[unit["cargo_type_id"]]
        placement = placed.get(uid)
        omission = unplaced.get(uid)
        row = projection.get("byUid", {}).get(uid, {})
        margin = row.get("residualMm", "N/A")
        scope = ("Y · " + ", ".join(row["uids"]) if row.get("status") == "OK" else
                 row.get("reason") or ("Kiện chưa xếp." if not placement else projection.get("reason") or "Chưa xác định được hàng."))
        details.append([
            uid, cargo["sku"], cargo["lot"], "Có" if uid in targets else "Ngoài mục tiêu",
            "Có" if unit["required"] else "Tùy chọn", "Đã xếp" if placement else "Chưa xếp",
            omission["reason_code"] if omission else None, MODES[cargo["dimension_mode"]], cargo["profile_revision"],
            Decimal(cargo["gross_mass_kg"]), *(placement["body_size_mm"] if placement else [None]*3),
            *(placement["body_origin_mm"] if placement else [None]*3),
            placement["orientation"] if placement else None, margin, scope, *([None]*5),
            cargo["measurement_source"]["kind"] + " · " + cargo["measurement_source"]["reference"],
            " / ".join(map(str, cargo["uncertainty_reserve_faces_mm"][:4])),
        ])
    return make_workbook(worksheet(summary, [38, 98, 20], header=3),
                         worksheet(details, [19,18,18,17,14,15,25,26,25,19,17,17,17,12,12,12,12,17,48,22,43,20,20,34,68,32],
                                   header=3, feedback_from=20))
