"""Select a reproducible measured outer profile from one traced carton lot."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re


RULE = "PER_AXIS_OBSERVED_MAX"
NORMALIZATION = "EXACT_INTEGER_MM"
PROFILE_LIMIT = 200_000
MEASUREMENT_KEYS = {"kind", "reference", "sample_count", "measured_at"}


def utc(value):
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() is None:
        raise ValueError("Cần thời điểm ISO 8601 có múi giờ.")
    return instant.astimezone(timezone.utc)


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"Trường lặp: {key}")
        fields[key] = value
    return fields


def invalid_constant(value):
    raise ValueError(f"Giá trị số JSON không hợp lệ: {value}")


def load_bytes(data):
    if not 0 < len(data) <= PROFILE_LIMIT:
        raise ValueError("Hồ sơ JSON phải nhỏ hơn hoặc bằng 200 KB.")
    document = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_fields, parse_constant=invalid_constant)
    if not isinstance(document, dict):
        raise ValueError("Hồ sơ JSON cần có các trường tại cấp đầu tiên.")
    return document


def read_document(path):
    with Path(path).open("rb") as handle:
        data = handle.read(PROFILE_LIMIT + 1)
    return load_bytes(data), sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def required_text(value, label):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError(f"Thiếu hoặc sai {label}.")
    return value.strip()


def observation_mm(row):
    sizes, normalized = row["observed_size"], row["normalized_mm"]
    if (row["observed_unit"] != "mm" or not isinstance(sizes, list) or len(sizes) != 3
            or not all(type(value) is int and 0 < value <= 100000 for value in sizes)):
        raise ValueError("Cần ba số đo nguyên dương theo mm, tối đa 100000 mm.")
    if (not isinstance(normalized, list) or not all(type(value) is int for value in normalized)
            or sizes != normalized):
        raise ValueError("Ba kích thước chuẩn phải khớp nguyên số đo gốc theo mm.")
    return sizes


def select(raw, source_hash, requested):
    if (raw["artifact_kind"] != "RAW_MEASUREMENT_OBSERVATIONS" or raw["support_record_version"] != "1.0.0"
            or raw["record_status"] != "COMPLETE" or raw["unresolved_data_issues"] != []):
        raise ValueError("Hồ sơ số đo trống, sai phiên bản hoặc còn vấn đề chưa xử lý.")
    kind = raw["evidence_kind"]
    if kind not in ("MEASURED", "SYNTHETIC"):
        raise ValueError("Nguồn quan sát cần ghi MEASURED hoặc SYNTHETIC.")
    sku, lot = (required_text(raw[key], key) for key in ("sku", "lot"))
    identity = required_text(raw["record_id"], "mã hồ sơ nguồn")
    raw_revision = raw["record_revision"]
    if type(raw_revision) is not int or raw_revision < 1:
        raise ValueError("Phiên bản hồ sơ nguồn phải là số nguyên dương.")
    context = raw["measurement_context"]
    for key in ("cargo_filled_state", "closure_state", "stacking_or_load_state", "sample_selection_method",
                "axis_reference", "instrument_and_resolution", "outer_dimension_method",
                "compression_or_handling_during_measurement", "operator", "source_reference"):
        required_text(context[key], key)
    required_text(raw["packing_spec_reference"], "quy cách đóng gói")
    if context["normalization_rule"] != NORMALIZATION:
        raise ValueError("Hồ sơ cần khai quy tắc chuẩn hóa EXACT_INTEGER_MM.")
    rows = raw["observations"]
    by_id = {required_text(row["observation_id"], "mã quan sát"): row for row in rows}
    included = requested["selected_observation_ids"]
    excluded = requested["excluded_observations_with_reasons"]
    omitted = {item["observation_id"]: required_text(item["reason"], "lý do loại") for item in excluded}
    selected = set(included)
    if (not selected or len(by_id) != len(rows) or len(selected) != len(included) or len(omitted) != len(excluded)
            or selected & omitted.keys() or selected | omitted.keys() != by_id.keys()):
        raise ValueError("Cần phân loại mỗi quan sát đúng một lần và chọn ít nhất một quan sát.")
    sizes, samples, dates = [], set(), []
    for ident in sorted(selected):
        row = by_id[ident]
        if (row.get("state_exception") or row.get("sku", sku) != sku or row.get("lot", lot) != lot
                or row.get("axis_reference", context["axis_reference"]) != context["axis_reference"]):
            raise ValueError(f"Quan sát {ident} khác SKU, lô, trạng thái hoặc hệ trục đã khai.")
        sizes.append(observation_mm(row))
        samples.add(required_text(row["sample_id"], "mã carton vật lý"))
        dates.append(utc(row["observed_at"]))
    outer = [max(axis) for axis in zip(*sizes, strict=True)]
    result = {
        "artifact_kind": "MEASUREMENT_PROFILE_SELECTION",
        "support_record_version": "1.0.0",
        "record_status": "COMPLETE",
        "record_revision": 1,
        "evidence_kind": kind,
        "sku": sku, "lot": lot,
        "raw_sources": [{"record_id": identity, "record_revision": raw_revision, "sha256": source_hash}],
        "selected_observation_ids": sorted(selected),
        "selected_physical_sample_ids": sorted(samples),
        "excluded_observations_with_reasons": [{"observation_id": key, "reason": omitted[key]} for key in sorted(omitted)],
        "unresolved_data_issues": [],
        "selection_rule": RULE,
        "selection_rule_version": "1",
        "selection_reason": required_text(requested["selection_reason"], "lý do chọn"),
        "selected_outer_mm": outer,
        "sample_count": len(samples),
        "selected_observation_count": len(sizes),
        "last_selected_observation_at": max(dates).isoformat().replace("+00:00", "Z"),
        "prepared_by": required_text(requested["prepared_by"], "người lập"),
        "prepared_at": utc(requested["prepared_at"]).isoformat().replace("+00:00", "Z"),
        "limitations": ["Giá trị lớn nhất trên từng trục trong tập quan sát được chọn."],
    }
    fingerprint = sha256(canonical(result)).hexdigest()
    profile_revision = f"OBSERVED-MAX-{fingerprint}"
    result.update(record_id=profile_revision, profile_revision=profile_revision)
    result["canonical_mapping_preview"] = {
        "dimension_mode": "MEASURED",
        "measured_outer_mm": outer,
        "profile_revision": profile_revision,
        "measurement_source": {"kind": kind, "reference": f"selection-sha256:{fingerprint}",
                               "sample_count": len(samples), "measured_at": result["last_selected_observation_at"]},
    }
    return result


def validated_source(profile_revision, source):
    match = re.fullmatch(r"OBSERVED-MAX-([0-9a-f]{64})", profile_revision)
    if (not match or not isinstance(source, dict) or source.keys() != MEASUREMENT_KEYS
            or source["kind"] not in ("MEASURED", "SYNTHETIC")
            or source["reference"] != f"selection-sha256:{match[1]}"
            or type(source["sample_count"]) is not int or source["sample_count"] < 1
            or utc(source["measured_at"]).isoformat().replace("+00:00", "Z") != source["measured_at"]):
        raise ValueError("Nguồn kích thước từ hồ sơ quan sát không hợp lệ.")
    return source


def row_metadata(row):
    if "profile_revision" not in row and "measurement_source" not in row:
        return {}
    if row.get("dimension_mode", "MEASURED") != "MEASURED":
        raise ValueError("Hồ sơ số đo chỉ dùng cùng kích thước phủ bì.")
    revision = row.get("profile_revision")
    if not isinstance(revision, str):
        raise ValueError("Thiếu mã phiên bản hồ sơ số đo.")
    try:
        source = validated_source(revision, row.get("measurement_source"))
    except (TypeError, ValueError) as error:
        raise ValueError("Nguồn kích thước từ hồ sơ quan sát không hợp lệ.") from error
    return {"profile_revision": revision, "measurement_source": source}
