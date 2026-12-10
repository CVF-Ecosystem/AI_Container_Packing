"""Read-only clearance breakdown for an exact Y row in a saved Dry-container layout."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
import re


CORE_SCHEMA = "0.2.0"
SOURCE_KINDS = {"DOCUMENTED", "DECLARED", "MEASURED", "SYNTHETIC"}
REQUIRED_GEOMETRY_CHECKS = {"I01", "I02", "I03", "G01", "G02", "G03", "R01"}


class MarginUnavailable(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def no_margin(code, reason):
    return {"status": "N/A", "reasonCode": code, "reason": reason}


def require(condition, code, message):
    if not condition:
        raise MarginUnavailable(code, message)


def bounded_fields(value, fields):
    require(isinstance(value, dict), "INVALID_GEOMETRY", "Thiếu dữ liệu của phương án.")
    require(not value.keys() - set(fields.split()), "UNSUPPORTED_GEOMETRY",
            "Có trường hình học hoặc vật cản chưa được hỗ trợ trong mô hình hàng ngang.")


def nonempty_text(value):
    return isinstance(value, str) and bool(value.strip())


def millimeters(value, count, minimum=0):
    require(isinstance(value, list) and len(value) == count
            and all(type(n) is int and n >= minimum for n in value),
            "INVALID_GEOMETRY", "Thiếu hoặc sai kích thước, tọa độ, dự phòng hoặc khe hở (mm).")
    return tuple(value)


def index_records(rows, key):
    indexed = {row[key]: row for row in rows}
    require(len(indexed) == len(rows) and all(nonempty_text(ident) for ident in indexed),
            "INVALID_GEOMETRY", "Mã kiện hoặc mã loại hàng bị thiếu hoặc trùng.")
    return indexed


def verified_source(job, run, plan, digest):
    bounded_fields(job, "kind schema_version hash_contract_version job_id job_revision job_hash "
                        "container cargo_types cargo_units goal policy created_at updated_at")
    bounded_fields(plan, "kind schema_version source validation_policy_version placements unplaced checks "
                         "goal_result plan_validation evidence_kind disclosure plan_hash")
    ref = {key: job[key] for key in ("job_id", "job_revision", "job_hash")}
    require(job["kind"] == "Job" and plan["kind"] == "Plan" and run["kind"] == "RunRecord"
            and all(row["schema_version"] == CORE_SCHEMA for row in (job, run, plan))
            and job["hash_contract_version"] == "v42-canonical-json-1"
            and run["run_state"] in ("COMPLETED", "TIMEOUT")
            and nonempty_text(ref["job_id"]) and type(ref["job_revision"]) is int and ref["job_revision"] > 0
            and nonempty_text(run["run_id"]) and run["job_ref"] == ref
            and plan["source"] == dict(ref, run_id=run["run_id"])
            and isinstance(ref["job_hash"], str) and re.fullmatch(r"[0-9a-f]{64}", ref["job_hash"])
            and isinstance(plan["plan_hash"], str) and re.fullmatch(r"[0-9a-f]{64}", plan["plan_hash"])
            and digest(job, "Job") == ref["job_hash"] and digest(plan, "Plan") == plan["plan_hash"],
            "SOURCE_MISMATCH", "Nguồn Job, lần chạy hoặc phương án đã lưu không khớp.")
    policy, container = job["policy"], job["container"]
    bounded_fields(container, "container_id kind interior_mm door_aperture_mm payload_kg verified_for_real_unit source")
    bounded_fields(policy, "policy_version required_checks container_clearance_faces_mm inter_item_gap_world_mm "
                           "support_policy load_above_policy synthetic_fixture")
    if container.get("door_aperture_mm") is not None:
        bounded_fields(container["door_aperture_mm"], "y_min_mm y_max_mm z_min_mm z_max_mm")
    require(container["kind"] in ("DRY", "DRY_TEST_FIXTURE")
            and policy["support_policy"] == "BOX_MODEL_FULL_BASE",
            "UNSUPPORTED_GEOMETRY", "Khoảng dư chỉ áp dụng cho mô hình hộp của container khô.")
    container_source = container["source"]
    bounded_fields(container_source, "kind reference revision")
    require(container_source["kind"] in SOURCE_KINDS and nonempty_text(container_source["reference"])
            and nonempty_text(container_source["revision"]) and nonempty_text(container["container_id"])
            and nonempty_text(policy["policy_version"]) and plan["validation_policy_version"] == policy["policy_version"],
            "SOURCE_MISMATCH", "Thiếu nguồn kích thước container hoặc phiên bản quy tắc.")
    checks = index_records(plan["checks"], "id")
    required = set(policy["required_checks"])
    require(plan["plan_validation"] == "VALIDATED_DECLARED_CHECKS"
            and REQUIRED_GEOMETRY_CHECKS <= required
            and all(checks.get(key, {}).get("status") == "PASS"
                    and checks[key].get("required") is True for key in required),
            "INVALID_GEOMETRY", "Phương án chưa đạt đủ các kiểm tra bắt buộc.")
    return {"jobId": ref["job_id"], "jobRevision": ref["job_revision"], "jobHash": ref["job_hash"],
            "runId": run["run_id"], "planHash": plan["plan_hash"],
            "containerId": container["container_id"], "containerSource": container_source}


@dataclass(frozen=True)
class RowBox:
    uid: str
    cargo: dict
    body: tuple
    reserve: tuple
    start: tuple
    end: tuple

    def transverse_bounds(self):
        return (self.start[0], self.end[0]), (self.start[2], self.end[2])

    def member(self):
        cargo = self.cargo
        return {"uid": self.uid, "sku": cargo["sku"], "lot": cargo["lot"],
                "profileRevision": cargo["profile_revision"], "mode": cargo["dimension_mode"],
                "measurementSource": cargo["measurement_source"], "orientation": "XYZ",
                "bodyMm": self.body[1], "reserveMinusMm": self.reserve[2], "reservePlusMm": self.reserve[3],
                "startMm": self.start[1], "endMm": self.end[1]}


def read_boxes(job, plan, lower, upper):
    types = index_records(job["cargo_types"], "cargo_type_id")
    units = index_records(job["cargo_units"], "uid")
    placed = index_records(plan["placements"], "uid")
    outside = index_records(plan["unplaced"], "uid")
    bounded_fields(job["goal"], "mode target_uids priority_policy_id")
    targets = set(job["goal"]["target_uids"])
    require(len(targets) == len(job["goal"]["target_uids"])
            and targets <= units.keys() and placed.keys() <= targets and not placed.keys() & outside.keys()
            and placed.keys() | outside.keys() == units.keys(),
            "INVALID_GEOMETRY", "Danh sách UID đã xếp hoặc còn ngoài không khớp Job.")
    for unit in units.values():
        bounded_fields(unit, "uid cargo_type_id required")
        require(unit["cargo_type_id"] in types, "INVALID_GEOMETRY", "Thiếu loại hàng của một UID.")
    boxes = []
    for uid, placement in placed.items():
        bounded_fields(placement, "uid body_origin_mm body_size_mm orientation")
        cargo = types[units[uid]["cargo_type_id"]]
        bounded_fields(cargo, "cargo_type_id sku lot profile_revision dimension_mode nominal_mm measured_outer_mm "
                              "physical_bulge_faces_mm uncertainty_reserve_faces_mm gross_mass_kg allowed_rotations "
                              "stackability max_weight_above_kg measurement_source body_size_local_mm")
        measurement = cargo["measurement_source"]
        bounded_fields(measurement, "kind reference sample_count measured_at")
        require(measurement["kind"] in SOURCE_KINDS and nonempty_text(measurement["reference"])
                and type(measurement["sample_count"]) is int and measurement["sample_count"] >= 0
                and (measurement["kind"] != "MEASURED" or
                     (measurement["sample_count"] > 0 and nonempty_text(measurement["measured_at"])))
                and all(nonempty_text(cargo[name]) for name in ("sku", "lot", "profile_revision")),
                "SOURCE_MISMATCH", "Thiếu nguồn kích thước, SKU, lô hoặc phiên bản quy cách kiện.")
        require(placement["orientation"] == "XYZ" and isinstance(cargo["allowed_rotations"], list)
                and "XYZ" in cargo["allowed_rotations"],
                "UNSUPPORTED_GEOMETRY", "Khoảng dư chỉ hỗ trợ kiện giữ nguyên hướng XYZ.")
        nominal = millimeters(cargo["nominal_mm"], 3, 1)
        bulge = millimeters(cargo["physical_bulge_faces_mm"], 6)
        reserve = millimeters(cargo["uncertainty_reserve_faces_mm"], 6)
        require(not any(reserve[4:]), "UNSUPPORTED_GEOMETRY", "Mô hình hàng này không hỗ trợ dự phòng theo chiều cao.")
        mode = cargo["dimension_mode"]
        if mode == "MEASURED":
            body = millimeters(cargo["measured_outer_mm"], 3, 1)
        elif mode == "CONSERVATIVE":
            body = tuple(size + bulge[2*i] + bulge[2*i+1] for i, size in enumerate(nominal))
        else:
            require(mode == "NOMINAL", "UNSUPPORTED_GEOMETRY", "Chưa hỗ trợ cách xác định kích thước thân kiện này.")
            body = nominal
        require(body == millimeters(placement["body_size_mm"], 3, 1)
                and ("body_size_local_mm" not in cargo or body == millimeters(cargo["body_size_local_mm"], 3, 1)),
                "INVALID_GEOMETRY", "Kích thước thân kiện trên phương án không khớp với Job.")
        origin = millimeters(placement["body_origin_mm"], 3)
        start = tuple(p - reserve[2*i] for i, p in enumerate(origin))
        end = tuple(p + body[i] + reserve[2*i+1] for i, p in enumerate(origin))
        require(all(lower[i] <= start[i] < end[i] <= upper[i] for i in range(3)),
                "INVALID_GEOMETRY", "Có hình bao vượt biên sử dụng của container.")
        boxes.append(RowBox(uid, cargo, body, reserve, start, end))
    return boxes


def positive_overlap(a, b):
    return max(a[0], b[0]) < min(a[1], b[1])


def project_rows(boxes, dimensions, clearance, lower, upper, gap):
    require(all(any(left.end[i]+gap[i] <= right.start[i] or right.end[i]+gap[i] <= left.start[i]
                    for i in range(3)) for left, right in combinations(boxes, 2)),
            "INVALID_GEOMETRY", "Có hình bao chồng lấn hoặc khe hở thực nhỏ hơn khe đã khai báo.")
    groups = defaultdict(list)
    for box in boxes:
        groups[box.transverse_bounds()].append(box)
    result = {}
    for (x, z), group in groups.items():
        corridor_blocked = any((other_x, other_z) != (x, z)
                               and positive_overlap(x, other_x) and positive_overlap(z, other_z)
                               for other_x, other_z in groups)
        if corridor_blocked:
            row = no_margin("AMBIGUOUS_CORRIDOR",
                            "Có kiện khác lấn tiết diện X/Z của hàng. Chưa xác định được khoảng ngang liên tục.")
        else:
            ordered = sorted(group, key=lambda box: box.start[1])
            body = sum(box.body[1] for box in ordered)
            reserve = sum(box.reserve[2] + box.reserve[3] for box in ordered)
            minimum_gaps = (len(ordered) - 1) * gap[1]
            required_span = body + reserve + minimum_gaps
            usable = upper[1] - lower[1]
            start_slack = ordered[0].start[1] - lower[1]
            end_slack = upper[1] - ordered[-1].end[1]
            internal = [next_box.start[1] - box.end[1] - gap[1]
                        for box, next_box in zip(ordered, ordered[1:])]
            require(min(start_slack, end_slack, *internal) >= 0
                    and start_slack + sum(internal) + end_slack == usable - required_span,
                    "INVALID_GEOMETRY", "Các khoảng dư không khớp với vị trí kiện đã ghi.")
            row = {"status": "OK", "axis": "Y", "rule": "EXACT_XZ_ENVELOPE",
                   "uids": [box.uid for box in ordered], "members": [box.member() for box in ordered],
                   "spanMm": dimensions[1], "clearanceMinusMm": clearance[2], "clearancePlusMm": clearance[3],
                   "usableMm": usable, "bodyTotalMm": body, "reserveTotalMm": reserve,
                   "gapMm": gap[1], "minimumGapTotalMm": minimum_gaps, "requiredSpanMm": required_span,
                   "residualMm": usable - required_span, "startSlackMm": start_slack, "endSlackMm": end_slack,
                   "internalExtraMm": internal, "xIntervalMm": x, "zIntervalMm": z}
        for box in group:
            result[box.uid] = row
    return result


def build_projection(job, run, plan, digest):
    """Return a display-only projection. It must not alter the frozen bundle."""
    try:
        source = verified_source(job, run, plan, digest)
        dims = millimeters(job["container"]["interior_mm"], 3, 1)
        clearance = millimeters(job["policy"]["container_clearance_faces_mm"], 6)
        gap = millimeters(job["policy"]["inter_item_gap_world_mm"], 3)
        lower = clearance[::2]
        upper = tuple(dim - clearance[2*i+1] for i, dim in enumerate(dims))
        require(all(a < b for a, b in zip(lower, upper, strict=True)), "INVALID_GEOMETRY",
                "Khoảng lọt lòng sau khi chừa tường không hợp lệ.")
        boxes = read_boxes(job, plan, lower, upper)
        require(bool(boxes), "NO_PLACEMENTS", "Chưa có vị trí kiện để xác định hàng ngang.")
        return {"source": source, "byUid": project_rows(boxes, dims, clearance, lower, upper, gap)}
    except MarginUnavailable as exc:
        return {"byUid": {}, **no_margin(exc.code, str(exc))}
    except (KeyError, TypeError, ValueError, AttributeError):
        return {"byUid": {}, **no_margin("INVALID_GEOMETRY", "Thiếu hoặc sai dữ liệu Job hoặc phương án.")}
