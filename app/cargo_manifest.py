"""Build immutable Jobs from the upright carton rows entered by the operator."""
from collections import Counter
from decimal import Decimal
import hashlib
import json
from math import prod
import re

from measurement_profile import row_metadata


DIMENSION_KEYS = ("length_mm", "width_mm", "height_mm")
DIMENSION_MODES = ("NOMINAL", "MEASURED", "CONSERVATIVE")
MAX_DIMENSION_MM = 100000
NO_BULGE = (0, 0, 0, 0, 0, 0)


def integer(value, maximum, label):
    if type(value) is not int or not 1 <= value <= maximum:
        raise ValueError(f"{label} phải là số nguyên từ 1 đến {maximum}.")
    return value


def kilograms(value, allow_zero=False):
    if not isinstance(value, str) or not re.fullmatch(r"(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,3})?", value):
        raise ValueError("Khối lượng phải tính bằng kg, tối đa ba chữ số thập phân.")
    amount = Decimal(value)
    if not allow_zero and amount == 0:
        raise ValueError("Khối lượng mỗi kiện phải lớn hơn 0.")
    return format(amount, ".3f")


def label(value, name):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 80 or not value.isprintable():
        raise ValueError(f"{name} cần từ 1 đến 80 ký tự hiển thị được.")
    return value.strip()


def dimension_data(row):
    mode = row.get("dimension_mode", "MEASURED")
    if mode not in DIMENSION_MODES:
        raise ValueError("Chế độ kích thước cần là NOMINAL, MEASURED hoặc CONSERVATIVE.")
    dimensions = {key: integer(row[key], MAX_DIMENSION_MM, "Kích thước kiện (mm)") for key in DIMENSION_KEYS}
    faces = row.get("physical_bulge_faces_mm", NO_BULGE)
    if ("physical_bulge_faces_mm" in row or mode == "CONSERVATIVE") and (
            not isinstance(faces, list) or len(faces) != 6
            or not all(type(value) is int and 0 <= value <= MAX_DIMENSION_MM for value in faces)):
        raise ValueError("Nhập đủ sáu mặt độ phồng từ 0 đến 100000 mm theo X−, X+, Y−, Y+, Z−, Z+.")
    if mode == "CONSERVATIVE":
        if any(dimensions[key] + faces[2*i] + faces[2*i+1] > MAX_DIMENSION_MM
               for i, key in enumerate(DIMENSION_KEYS)):
            raise ValueError("Kích thước thân sau khi cộng độ phồng không được vượt 100000 mm mỗi chiều.")
        return {**dimensions, "dimension_mode": mode, "physical_bulge_faces_mm": list(faces)}
    if any(faces):
        raise ValueError("Chỉ chế độ ước lượng độ phồng (CONSERVATIVE) nhận độ phồng khác 0.")
    return dimensions if mode == "MEASURED" else {**dimensions, "dimension_mode": mode}


def normalize_rows(rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise ValueError("Danh sách hàng cần từ 1 đến 100 kiện.")
    normalized = []
    total = 0
    fields = {"sku", "lot", "quantity", *DIMENSION_KEYS, "mass_kg"}
    optional = {"max_above_kg", "dimension_mode", "physical_bulge_faces_mm", "required",
                "uncertainty_reserve_faces_mm", "profile_revision", "measurement_source"}
    for index, row in enumerate(rows, start=1):
        try:
            if not isinstance(row, dict) or set(row) - optional != fields:
                raise ValueError("Hàng thiếu trường hoặc chứa trường chưa hỗ trợ.")
            sku = label(row["sku"], "SKU")
            lot = label(row["lot"], "Lô hàng")
            qty = integer(row["quantity"], 100, "Số lượng")
            total += qty
            if total > 100:
                raise ValueError("Tổng số kiện vượt 100.")
            limit = row.get("max_above_kg")
            required = row.get("required", False)
            if type(required) is not bool:
                raise ValueError("Chọn kiện bắt buộc hoặc tùy chọn.")
            reserve = row.get("uncertainty_reserve_faces_mm", list(NO_BULGE))
            if (not isinstance(reserve, list) or len(reserve) != 6 or reserve[4:] != [0, 0]
                    or any(type(value) is not int or not 0 <= value <= MAX_DIMENSION_MM for value in reserve)):
                raise ValueError("Dự phòng ảo X/Y cần là số nguyên 0–100000 mm mỗi mặt; hai mặt Z phải bằng 0.")
            result = {"sku": sku, "lot": lot, "quantity": qty, **dimension_data(row),
                      "mass_kg": kilograms(row["mass_kg"]),
                      "max_above_kg": None if limit in (None, "") else kilograms(limit, True)}
            if required:
                result["required"] = True
            if any(reserve):
                result["uncertainty_reserve_faces_mm"] = reserve
            normalized.append({**result, **row_metadata({**row, **result})})
        except ValueError as exc:
            raise ValueError(f"Dòng {index}: {exc}") from exc
    return normalized


def profile_from_row(row):
    mode = row.get("dimension_mode", "MEASURED")
    dims = [row[key] for key in DIMENSION_KEYS]
    bulge = row.get("physical_bulge_faces_mm", list(NO_BULGE))
    reserve = row.get("uncertainty_reserve_faces_mm", list(NO_BULGE))
    profile = "DECLARED-1"
    source = "Outer dimensions, mass and loading allowance entered by operator."
    if mode != "MEASURED":
        profile_key = [row["sku"], row["lot"], mode, dims, bulge]
        version = hashlib.sha256(json.dumps(profile_key, ensure_ascii=False).encode()).hexdigest()
        profile = f"DECLARED-2-{version}"
        source = ("Nominal dimensions and estimated physical bulge per face entered by operator."
                  if mode == "CONSERVATIVE" else "Nominal dimensions entered by operator.")
    if any(reserve):
        profile_key = [row["sku"], row["lot"], mode, dims, bulge, reserve]
        version = hashlib.sha256(json.dumps(profile_key, ensure_ascii=False).encode()).hexdigest()
        profile = f"DECLARED-3-{version}"
    return {"profile_revision": profile, "dimension_mode": mode, "nominal_mm": dims,
            "measured_outer_mm": dims if mode == "MEASURED" else None,
            "physical_bulge_faces_mm": bulge, "uncertainty_reserve_faces_mm": reserve,
            "measurement_source": {"kind": "DECLARED", "sample_count": 0, "measured_at": None, "reference": source},
            **row_metadata(row)}


def body_size_mm(cargo):
    mode, nominal = cargo["dimension_mode"], cargo["nominal_mm"]
    if mode == "MEASURED":
        return cargo["measured_outer_mm"]
    if mode == "CONSERVATIVE":
        bulge = cargo["physical_bulge_faces_mm"]
        return [length + bulge[2*i] + bulge[2*i+1] for i, length in enumerate(nominal)]
    if mode != "NOMINAL":
        raise ValueError("Chế độ kích thước kiện chưa được hỗ trợ.")
    return nominal


def envelope_size_mm(cargo):
    reserve = cargo["uncertainty_reserve_faces_mm"]
    return [length + reserve[2*i] + reserve[2*i+1] for i, length in enumerate(body_size_mm(cargo))]


def available_size_mm(job):
    clearance = job["policy"]["container_clearance_faces_mm"]
    return [length - clearance[2*i] - clearance[2*i+1]
            for i, length in enumerate(job["container"]["interior_mm"])]


def set_inventory(job, rows, goal_mode="CAN_ALL_FIT"):
    """Replace every fixture cargo field; the caller calculates the final Job hash."""
    rows = normalize_rows(rows)
    if goal_mode == "CAN_ALL_FIT":
        for row in rows:
            row.pop("required", None)
    types, units = [], []
    for index, row in enumerate(rows, start=1):
        ident = f"CT-{index:03d}"
        limit = row["max_above_kg"]
        types.append({
            "cargo_type_id": ident, "sku": row["sku"], "lot": row["lot"],
            **profile_from_row(row),
            "gross_mass_kg": row["mass_kg"], "allowed_rotations": ["XYZ"],
            "stackability": limit is not None and Decimal(limit) > 0, "max_weight_above_kg": limit,
        })
        for number in range(1, row["quantity"] + 1):
            units.append({"uid": f"{ident}-{number:03d}", "cargo_type_id": ident,
                          "required": goal_mode == "CAN_ALL_FIT" or row.get("required", False)})
    fingerprint = hashlib.sha256(json.dumps(rows, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    job["job_id"] = f"CARGO-{job['container']['container_id']}-{job['container']['payload_kg']}-{fingerprint}"
    job["job_revision"] = 2 if goal_mode == "BEST_FEASIBLE_PARTIAL" else 1
    job["cargo_types"], job["cargo_units"] = types, units
    job["goal"]["mode"] = goal_mode
    job["goal"]["target_uids"] = [unit["uid"] for unit in units]
    job["policy"]["synthetic_fixture"] = False


def rows_from_job(job):
    counts = Counter(u["cargo_type_id"] for u in job["cargo_units"])
    required = {u["cargo_type_id"] for u in job["cargo_units"] if u["required"]}
    rows = []
    for cargo in job["cargo_types"]:
        mode = cargo["dimension_mode"]
        dims = cargo["measured_outer_mm"] if mode == "MEASURED" else cargo["nominal_mm"]
        row = {"sku": cargo["sku"], "lot": cargo["lot"], "quantity": counts[cargo["cargo_type_id"]],
               **dict(zip(DIMENSION_KEYS, dims, strict=True)),
               "mass_kg": cargo["gross_mass_kg"], "max_above_kg": cargo["max_weight_above_kg"]}
        if mode != "MEASURED":
            row["dimension_mode"] = mode
        if mode == "CONSERVATIVE":
            row["physical_bulge_faces_mm"] = cargo["physical_bulge_faces_mm"]
        if any(cargo["uncertainty_reserve_faces_mm"]):
            row["uncertainty_reserve_faces_mm"] = cargo["uncertainty_reserve_faces_mm"]
        if job["goal"]["mode"] == "BEST_FEASIBLE_PARTIAL" and cargo["cargo_type_id"] in required:
            row["required"] = True
        if mode == "MEASURED" and cargo["profile_revision"].startswith("OBSERVED-MAX-"):
            row.update(profile_revision=cargo["profile_revision"], measurement_source=cargo["measurement_source"])
        rows.append(row)
    return rows


def partial_exclusions(job):
    """Exclude only cartons whose own dimensions or weight already exceed the bin."""
    container = job["container"]
    bounds = available_size_mm(job)
    payload = Decimal(container["payload_kg"])
    reasons = {}
    for cargo in job["cargo_types"]:
        if any(size > bound for size, bound in zip(envelope_size_mm(cargo), bounds, strict=True)):
            reasons[cargo["cargo_type_id"]] = "ITEM_OUT_OF_BOUNDS"
        elif Decimal(cargo["gross_mass_kg"]) > payload:
            reasons[cargo["cargo_type_id"]] = "ITEM_OVER_PAYLOAD"
    return reasons


def solver_input(job, time_limit, excluded_types=()):
    gap = job["policy"]["inter_item_gap_world_mm"]
    partial = job["goal"]["mode"] == "BEST_FEASIBLE_PARTIAL"
    # Editable nominal dimensions are at most BODY in every supported mode,
    # so a validated candidate's total nominal volume cannot exceed the bin.
    count_multiplier = 2 * prod(job["container"]["interior_mm"]) + 1
    items = []
    for cargo in job["cargo_types"]:
        ident = cargo["cargo_type_id"]
        if ident in excluded_types:
            continue
        units = [u for u in job["cargo_units"] if u["cargo_type_id"] == ident]
        uids = [u["uid"] for u in units]
        items.append({"cargo_type_id": ident, "lot": cargo["lot"], "uids": uids,
                      "size_mm": [a+b for a,b in zip(envelope_size_mm(cargo), gap, strict=True)],
                      "weight_kg": cargo["gross_mass_kg"], "maximum_weight_above_kg": cargo["max_weight_above_kg"],
                      "rotation": "XYZ", "copies": len(uids),
                      "copies_min": sum(u["required"] for u in units) if partial else None})
        if partial:
            items[-1]["profit"] = count_multiplier + prod(cargo["nominal_mm"])
    options = {"objective": "Knapsack" if partial else "BinPacking",
               "bin_size_mm": [a+b for a,b in zip(available_size_mm(job), gap, strict=True)],
               "bin_copies": 1, "bin_payload_kg": job["container"]["payload_kg"], "items": items,
               "static_stability": True, "time_limit_s": time_limit}
    if partial:
        max_score = sum(item["copies"] * item["profit"] for item in items)
        if max_score > 2**53:
            raise ValueError("Điểm ưu tiên vượt giới hạn số nguyên chính xác của bộ giải.")
        options["solution_pool_size"] = 8
        options["priority"] = {"policy_id": job["goal"]["priority_policy_id"],
                               "count_multiplier": count_multiplier, "max_offered_score": max_score}
    return options


def required_retry_options(options, remaining):
    """Build a separate exact-score retry for a mixed required/optional offer."""
    items = options["items"]
    required_items = [item for item in items if item["copies_min"]]
    if not 0 < len(required_items) < len(items):
        return None
    priority = options["priority"]
    base_score = priority["max_offered_score"]
    # One more required unit outweighs all offered base scores. The bonus
    # is constant across plans that include every required UID.
    bonus = base_score + 1
    max_score = base_score + bonus * sum(item["copies"] for item in required_items)
    if max_score >= 2**53:
        raise ValueError("Điểm ưu tiên vượt giới hạn số nguyên chính xác của bộ giải.")
    return dict(options, time_limit_s=remaining,
                items=[dict(item, profit=item["profit"] + bonus) if item["copies_min"] else item for item in items],
                priority=dict(priority, required_bonus=bonus, max_offered_score=max_score))
