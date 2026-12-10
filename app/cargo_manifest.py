"""Build immutable Jobs from the upright carton rows entered by the operator."""
from collections import Counter
from decimal import Decimal
import hashlib
import json
from math import prod
import re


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


def normalize_rows(rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise ValueError("Danh sách hàng cần từ 1 đến 100 kiện.")
    normalized = []
    total = 0
    fields = {"sku", "lot", "quantity", "length_mm", "width_mm", "height_mm", "mass_kg"}
    for index, row in enumerate(rows, start=1):
        try:
            if not isinstance(row, dict) or set(row) - {"max_above_kg"} != fields:
                raise ValueError("Hàng thiếu trường hoặc chứa trường chưa hỗ trợ.")
            sku = label(row["sku"], "SKU")
            lot = label(row["lot"], "Lô hàng")
            qty = integer(row["quantity"], 100, "Số lượng")
            total += qty
            if total > 100:
                raise ValueError("Tổng số kiện vượt 100.")
            limit = row.get("max_above_kg")
            dimensions = {key: integer(row[key], 100000, "Kích thước ngoài (mm)")
                          for key in ("length_mm", "width_mm", "height_mm")}
            normalized.append({"sku": sku, "lot": lot, "quantity": qty, **dimensions,
                               "mass_kg": kilograms(row["mass_kg"]),
                               "max_above_kg": None if limit in (None, "") else kilograms(limit, True)})
        except ValueError as exc:
            raise ValueError(f"Dòng {index}: {exc}") from exc
    return normalized


def set_inventory(job, rows, goal_mode="CAN_ALL_FIT"):
    """Replace every fixture cargo field; the caller calculates the final Job hash."""
    rows = normalize_rows(rows)
    types, units = [], []
    for index, row in enumerate(rows, start=1):
        ident = f"CT-{index:03d}"
        dims = [row[key] for key in ("length_mm", "width_mm", "height_mm")]
        limit = row["max_above_kg"]
        types.append({
            "cargo_type_id": ident, "sku": row["sku"], "lot": row["lot"],
            "profile_revision": "DECLARED-1", "dimension_mode": "MEASURED",
            "measured_outer_mm": dims, "nominal_mm": dims,
            "physical_bulge_faces_mm": [0]*6, "uncertainty_reserve_faces_mm": [0]*6,
            "gross_mass_kg": row["mass_kg"], "allowed_rotations": ["XYZ"],
            "stackability": limit is not None and Decimal(limit) > 0, "max_weight_above_kg": limit,
            "measurement_source": {"kind": "DECLARED", "sample_count": 0, "measured_at": None,
                                   "reference": "Outer dimensions, mass and loading allowance entered by operator."},
        })
        for number in range(1, row["quantity"] + 1):
            units.append({"uid": f"{ident}-{number:03d}", "cargo_type_id": ident,
                          "required": goal_mode == "CAN_ALL_FIT"})
    fingerprint = hashlib.sha256(json.dumps(rows, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    job["job_id"] = f"CARGO-{job['container']['container_id']}-{job['container']['payload_kg']}-{fingerprint}"
    job["job_revision"] = 2 if goal_mode == "BEST_FEASIBLE_PARTIAL" else 1
    job["cargo_types"], job["cargo_units"] = types, units
    job["goal"]["mode"] = goal_mode
    job["goal"]["target_uids"] = [unit["uid"] for unit in units]
    job["policy"]["synthetic_fixture"] = False


def rows_from_job(job):
    counts = Counter(u["cargo_type_id"] for u in job["cargo_units"])
    rows = []
    for cargo in job["cargo_types"]:
        length, width, height = cargo["measured_outer_mm"]
        rows.append({"sku": cargo["sku"], "lot": cargo["lot"], "quantity": counts[cargo["cargo_type_id"]],
                     "length_mm": length, "width_mm": width, "height_mm": height,
                     "mass_kg": cargo["gross_mass_kg"], "max_above_kg": cargo["max_weight_above_kg"]})
    return rows


def partial_exclusions(job):
    """Exclude only cartons whose own dimensions or weight already exceed the bin."""
    container = job["container"]
    bounds = container["interior_mm"]
    payload = Decimal(container["payload_kg"])
    reasons = {}
    for cargo in job["cargo_types"]:
        if any(size > bound for size, bound in zip(cargo["measured_outer_mm"], bounds, strict=True)):
            reasons[cargo["cargo_type_id"]] = "ITEM_OUT_OF_BOUNDS"
        elif Decimal(cargo["gross_mass_kg"]) > payload:
            reasons[cargo["cargo_type_id"]] = "ITEM_OVER_PAYLOAD"
    return reasons


def solver_input(job, time_limit, excluded_types=()):
    gap = job["policy"]["inter_item_gap_world_mm"]
    partial = job["goal"]["mode"] == "BEST_FEASIBLE_PARTIAL"
    # In this profile nominal dimensions equal BODY. A validated candidate's
    # total BODY volume cannot exceed the fixed bin volume.
    count_multiplier = 2 * prod(job["container"]["interior_mm"]) + 1
    # The editable profile has zero wall clearance and includes each inter-item gap once.
    items = []
    for cargo in job["cargo_types"]:
        ident = cargo["cargo_type_id"]
        if ident in excluded_types:
            continue
        uids = [u["uid"] for u in job["cargo_units"] if u["cargo_type_id"] == ident]
        items.append({"cargo_type_id": ident, "lot": cargo["lot"], "uids": uids,
                      "size_mm": [a+b for a,b in zip(cargo["measured_outer_mm"], gap)],
                      "weight_kg": cargo["gross_mass_kg"], "maximum_weight_above_kg": cargo["max_weight_above_kg"],
                      "rotation": "XYZ", "copies": len(uids), "copies_min": 0 if partial else None})
        if partial:
            items[-1]["profit"] = count_multiplier + prod(cargo["nominal_mm"])
    options = {"objective": "Knapsack" if partial else "BinPacking",
               "bin_size_mm": [a+b for a,b in zip(job["container"]["interior_mm"], gap)],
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
