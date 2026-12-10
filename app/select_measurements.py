"""Prepare a source-linked profile and a compatible Job for inspection and solve."""
import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import os

from container_app import compatible_job_rows, preset_job
from measurement_profile import read_document, select


def write_new(path, document):
    """Publish a complete file without replacing a previous selection or Job."""
    encoded = (json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with NamedTemporaryFile(dir=path.parent, prefix=".selection-", delete=False) as output:
        temp = Path(output.name)
    try:
        temp.write_bytes(encoded)
        try:
            os.link(temp, path)
        except FileExistsError:
            if path.read_bytes() != encoded:
                raise ValueError(f"Tệp có sẵn khác dữ liệu mới: {path}")
    finally:
        temp.unlink()


def apply_profile(job, choice, cargo_type_id):
    rows = compatible_job_rows(job)
    if not rows:
        raise ValueError("Chọn Job ISO có danh sách carton để áp dụng hồ sơ.")
    index = next((i for i, item in enumerate(job["cargo_types"]) if item["cargo_type_id"] == cargo_type_id), None)
    if index is None or (rows[index]["sku"], rows[index]["lot"]) != (choice["sku"], choice["lot"]):
        raise ValueError("SKU/lô của hồ sơ số đo phải khớp loại carton được chọn.")
    cargo_row = rows[index]
    previous = job["cargo_types"][index]
    if previous["dimension_mode"] != "MEASURED" or previous["nominal_mm"] != previous["measured_outer_mm"]:
        raise ValueError("Hồ sơ số đo dùng cho dòng nhập kích thước phủ bì. Giữ riêng Job có kích thước danh nghĩa.")
    mapping = choice["canonical_mapping_preview"]
    cargo_row.update(dimension_mode="MEASURED", profile_revision=mapping["profile_revision"],
                        measurement_source=mapping["measurement_source"])
    for key, value in zip(("length_mm", "width_mm", "height_mm"), mapping["measured_outer_mm"], strict=True):
        cargo_row[key] = value
    container = job["container"]
    return preset_job(container["container_id"], container["payload_kg"], rows, job["goal"]["mode"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("selection_request", type=Path)
    parser.add_argument("job", type=Path)
    parser.add_argument("cargo_type_id")
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    try:
        raw, source_hash = read_document(args.raw)
        selection_request, _ = read_document(args.selection_request)
        job, _ = read_document(args.job)
        selection = select(raw, source_hash, selection_request)
        result = apply_profile(job, selection, args.cargo_type_id)
        selection_file = args.output_directory / (selection["record_id"] + ".json")
        job_file = args.output_directory / ("Job-" + result["job_hash"] + ".json")
        write_new(selection_file, selection)
        write_new(job_file, result)
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(selection_file)
    print(job_file)


if __name__ == "__main__":
    main()
