#!/usr/bin/env python3
"""Offline reference-schema/vector QA. No solver, renderer or production validation."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from datetime import datetime
from decimal import Decimal
from importlib.metadata import version
from pathlib import Path

try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError:
    print(json.dumps({
        "status": "ERROR", "code": "DEPENDENCY_MISSING", "dependency": "jsonschema",
        "message": "Cần jsonschema hỗ trợ Draft 2020-12. Cài từ bộ dependency đã chuẩn bị cho local; script không tự tải hoặc gọi mạng."
    }, ensure_ascii=False))
    sys.exit(2)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_NAMES = {"Job": "job", "RunRecord": "run", "Plan": "plan", "ReplayManifest": "replay"}
CORE_CHECKS = {"I01", "I02", "I03", "G01", "G02", "G03", "W01", "R01", "GOAL01"}
FORMAT_CHECKER = FormatChecker()


@FORMAT_CHECKER.checks("date-time", raises=(ValueError, TypeError))
def valid_timestamp(value):
    if not isinstance(value, str):
        return True  # The schema's type keyword handles nonstrings.
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.tzinfo is not None


MATRICES = {
    "XYZ": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "YXZ": ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
    "ZYX": ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),
    "YZX": ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
    "XZY": ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
    "ZXY": ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
}


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def reject_nonfinite(value):
    raise ValueError("NONFINITE_JSON_NUMBER: " + value)


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        ensure(key not in obj, "DUPLICATE_JSON_KEY: " + key)
        obj[key] = value
    return obj


def parse_json(text):
    return json.loads(text, parse_constant=reject_nonfinite, object_pairs_hook=unique_object)


def load(path):
    return parse_json(Path(path).read_text(encoding="utf-8"))


def normalized(value, key=""):
    if isinstance(value, dict):
        return {k: normalized(v, k) for k, v in sorted(value.items())}
    if isinstance(value, list):
        values = [normalized(v) for v in value]
        key_fields = {"cargo_types": "cargo_type_id", "cargo_units": "uid", "placements": "uid", "unplaced": "uid", "checks": "id"}
        if key in key_fields:
            return sorted(values, key=lambda row: row[key_fields[key]])
        if key in {"target_uids", "required_checks", "allowed_rotations"}:
            return sorted(values)
        return values
    ensure(not isinstance(value, float), "CANONICAL_FLOAT_NOT_SUPPORTED: normalize integer mm before creating the snapshot")
    return value


def canonical_json(value):
    return json.dumps(normalized(value), ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value, kind):
    excluded = {"job_hash", "job_id", "job_revision", "created_at", "updated_at"} if kind == "Job" else {"plan_hash"}
    payload = {k: v for k, v in value.items() if k not in excluded}
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def schema_only_errors(value, validators):
    kind = value.get("kind")
    ensure(kind in validators, "UNSUPPORTED_KIND")
    return list(validators[kind].iter_errors(value))


def accept_schema(value, validators):
    errors = schema_only_errors(value, validators)
    ensure(not errors, "Schema rejected: " + "; ".join(f"{list(e.absolute_path)}: {e.message}" for e in errors[:3]))


def reject_schema(value, validators):
    ensure(bool(schema_only_errors(value, validators)), "Schema accepted a negative case")


def minimal_job_relationships(job):
    """Deliberately finite semantic examples, not full application's validator."""
    ids = [row["uid"] for row in job["cargo_units"]]
    types = [row["cargo_type_id"] for row in job["cargo_types"]]
    ensure(len(ids) == len(set(ids)), "DUPLICATE_UID")
    ensure(len(types) == len(set(types)), "DUPLICATE_CARGO_TYPE")
    ensure(all(row["cargo_type_id"] in types for row in job["cargo_units"]), "UNKNOWN_CARGO_TYPE")
    target = set(job["goal"]["target_uids"])
    required = {row["uid"] for row in job["cargo_units"] if row["required"]}
    ensure(target <= set(ids), "UNKNOWN_TARGET_UID")
    ensure(required <= target, "REQUIRED_UID_OUTSIDE_TARGET")
    ensure(CORE_CHECKS <= set(job["policy"]["required_checks"]), "MISSING_CORE_CHECK")
    if job["policy"]["support_policy"] == "BOX_MODEL_FULL_BASE":
        ensure("S01" in job["policy"]["required_checks"], "MISSING_SUPPORT_CHECK")
    aperture = job["container"].get("door_aperture_mm")
    if aperture is not None:
        dimensions = job["container"]["interior_mm"]
        ensure(0 <= aperture["y_min_mm"] < aperture["y_max_mm"] <= dimensions[1], "INVALID_DOOR_Y_RANGE")
        ensure(0 <= aperture["z_min_mm"] < aperture["z_max_mm"] <= dimensions[2], "INVALID_DOOR_Z_RANGE")


def independently_derived_goal(job, plan):
    placed = {row["uid"] for row in plan["placements"]}
    required = {row["uid"] for row in job["cargo_units"] if row["required"]}
    target = set(job["goal"]["target_uids"])
    desired = target if job["goal"]["mode"] == "CAN_ALL_FIT" else required
    return placed <= target and desired <= placed


def currentness(job, plan):
    return all(job[key] == plan["source"][key] for key in ("job_id", "job_revision", "job_hash"))


def coverage_complete(job, plan):
    needed = CORE_CHECKS | set(job["policy"]["required_checks"])
    if job["policy"]["support_policy"] == "BOX_MODEL_FULL_BASE":
        needed.add("S01")
    by_id = {row["id"]: row for row in plan["checks"]}
    # A NOT_APPLICABLE justification requires real semantic validation; do not accept it here merely by label.
    return all(key in by_id and by_id[key]["status"] == "PASS" for key in needed)


def expect_value_error(action, expected_text):
    try:
        action()
    except ValueError as exc:
        ensure(expected_text in str(exc), "Wrong rejection: " + str(exc))
        return
    raise ValueError("Expected rejection: " + expected_text)


def require_local_refs(value):
    if isinstance(value, dict):
        if "$ref" in value:
            ensure(value["$ref"].startswith("#/"), "Schema has nonlocal $ref")
        for child in value.values():
            require_local_refs(child)
    elif isinstance(value, list):
        for child in value:
            require_local_refs(child)


def equal_numbers(actual, expected, tolerance=0):
    ensure(len(actual) == len(expected), "Vector length mismatch")
    ensure(all(abs(a - b) <= tolerance for a, b in zip(actual, expected)), f"Vector mismatch: {actual} != {expected}")


def check_rotation(vector_input, expected, tolerance):
    matrix = MATRICES[expected["orientation"]]
    body = vector_input["body_size_local_mm"]
    reserve = vector_input["uncertainty_reserve_faces_local_mm"]
    env_origin = vector_input["envelope_origin_world_mm"]
    point = vector_input["local_point_mm"]
    a, b, c = matrix
    determinant = a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    ensure(determinant == 1, "Rotation must be proper signed orientation")
    size = [sum(abs(row[i]) * body[i] for i in range(3)) for row in matrix]
    faces = []
    for row in matrix:
        axis = next(i for i, coefficient in enumerate(row) if coefficient)
        pair = reserve[2 * axis:2 * axis + 2]
        faces.extend(pair if row[axis] > 0 else pair[::-1])
    origin = [env_origin[i] + faces[2 * i] for i in range(3)]
    center = [origin[i] + size[i] / 2 for i in range(3)]
    world_point = [origin[i] + sum(row[j] * point[j] + (body[j] if row[j] < 0 else 0) for j in range(3)) for i, row in enumerate(matrix)]
    equal_numbers(size, expected["expected_body_size_world_mm"])
    equal_numbers(faces, expected["expected_reserve_faces_world_mm"])
    equal_numbers(origin, expected["expected_body_origin_mm"])
    equal_numbers(center, expected["expected_body_center_mm"])
    equal_numbers(world_point, expected["expected_local_point_world_mm"])
    equal_numbers([center[1] / 1000, center[2] / 1000, -center[0] / 1000], expected["expected_scene_center_m"], tolerance)
    equal_numbers([size[1] / 1000, size[2] / 1000, size[0] / 1000], expected["expected_scene_extents_m"], tolerance)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbose", action="store_true", help="Include every test result in JSON output")
    args = parser.parse_args()
    results = []

    def case(name, group, action):
        try:
            action()
            results.append({"id": name, "group": group, "status": "PASS"})
        except Exception as exc:
            results.append({"id": name, "group": group, "status": "FAIL", "detail": str(exc)})

    validators = {}
    for kind, filename in SCHEMA_NAMES.items():
        schema = load(ROOT / "schemas" / (filename + ".schema.json"))
        Draft202012Validator.check_schema(schema)
        require_local_refs(schema)
        validators[kind] = Draft202012Validator(schema, format_checker=FORMAT_CHECKER)
        case("schema_definition_" + filename, "schema", lambda: None)

    docs = {}
    for prefix in ("job", "run", "plan", "replay"):
        for path in sorted((ROOT / "examples").glob(prefix + "_*.json")):
            value = load(path)
            docs[path.name] = value
            case("accept_fixture_" + path.stem, "schema", lambda value=value: accept_schema(value, validators))

    bases = [docs["job_measured.json"], docs["run_measured.json"], docs["plan_measured.json"], docs["replay_measured.json"]]
    required_keys = {"Job": "policy", "RunRecord": "job_ref", "Plan": "source", "ReplayManifest": "source"}
    for base in bases:
        kind = base["kind"]
        unknown = copy.deepcopy(base); unknown["schema_version"] = "9.9.9"
        case("reject_unknown_version_" + kind, "negative_schema", lambda value=unknown: reject_schema(value, validators))
        missing = copy.deepcopy(base); del missing[required_keys[kind]]
        case("reject_missing_critical_" + kind, "negative_schema", lambda value=missing: reject_schema(value, validators))
        extra = copy.deepcopy(base); extra["safe_to_load"] = True
        case("reject_unrecognized_field_" + kind, "negative_schema", lambda value=extra: reject_schema(value, validators))

    job = docs["job_measured.json"]
    plan = docs["plan_measured.json"]
    replay = docs["replay_measured.json"]

    def mutate_job(name, mutation, expected_valid=False):
        value = copy.deepcopy(job); mutation(value)
        action = accept_schema if expected_valid else reject_schema
        case(name, "schema" if expected_valid else "negative_schema", lambda: action(value, validators))

    mutate_job("reject_missing_measured_size", lambda j: j["cargo_types"][0].pop("measured_outer_mm"))
    mutate_job("reject_null_measured_size", lambda j: j["cargo_types"][0].__setitem__("measured_outer_mm", None))
    for mass in ("10.0001", "010.000", "-1.000", "1e1", 10.0, "0.000"):
        mutate_job("reject_bad_mass_" + repr(mass), lambda j, m=mass: j["cargo_types"][0].__setitem__("gross_mass_kg", m))
    mutate_job("reject_fractional_mm", lambda j: j["cargo_types"][0]["nominal_mm"].__setitem__(0, 450.5))
    mutate_job("reject_boolean_mm", lambda j: j["cargo_types"][0]["nominal_mm"].__setitem__(0, True))
    mutate_job("reject_unknown_rotation", lambda j: j["cargo_types"][0].__setitem__("allowed_rotations", ["XYX"]))
    mutate_job("reject_misspelled_constraint", lambda j: j["policy"].__setitem__("inter_item_gap_wolrd_mm", [0, 0, 0]))
    mutate_job("reject_missing_mass", lambda j: j["cargo_types"][0].pop("gross_mass_kg"))
    mutate_job("reject_unknown_policy", lambda j: j["goal"].__setitem__("priority_policy_id", "silently-use-volume"))
    mutate_job("reject_unknown_source_kind", lambda j: j["container"]["source"].__setitem__("kind", "ASSUMED_VERIFIED"))
    mutate_job("reject_synthetic_container_marked_verified", lambda j: j["container"].__setitem__("verified_for_real_unit", True))
    mutate_job("reject_measured_source_without_samples_date", lambda j: j["cargo_types"][0]["measurement_source"].__setitem__("kind", "MEASURED"))
    mutate_job("reject_invalid_measurement_timestamp", lambda j: j["cargo_types"][0]["measurement_source"].__setitem__("measured_at", "18-11-2026"))
    mutate_job("reject_impossible_calendar_timestamp", lambda j: j["cargo_types"][0]["measurement_source"].__setitem__("measured_at", "2026-02-30T10:00:00Z"))
    mutate_job("accept_no_door_geometry_when_route_unrequested", lambda j: j["container"].pop("door_aperture_mm"), True)
    mutate_job("accept_null_door_geometry_when_route_unrequested", lambda j: j["container"].__setitem__("door_aperture_mm", None), True)
    mutate_job("reject_partial_door_geometry", lambda j: j["container"]["door_aperture_mm"].pop("z_max_mm"))
    for source_kind in ("SYNTHETIC", "MEASURED", "DECLARED", "DOCUMENTED"):
        mutate_job("accept_source_kind_shape_" + source_kind, lambda j, k=source_kind: j["container"]["source"].__setitem__("kind", k), True)
    def nominal_without_measured(j):
        j["cargo_types"][0]["dimension_mode"] = "NOMINAL"
        j["cargo_types"][0].pop("measured_outer_mm")
    mutate_job("accept_nominal_without_measured_size", nominal_without_measured, True)

    synthetic_completed = copy.deepcopy(docs["run_measured.json"]); synthetic_completed["run_state"] = "COMPLETED"
    case("reject_synthetic_claiming_completed_solver", "negative_schema", lambda: reject_schema(synthetic_completed, validators))
    runtime_shape = copy.deepcopy(docs["run_measured.json"])
    runtime_shape.update({"evidence_kind": "RUNTIME_EXECUTION", "run_state": "ERROR", "solver": {"name": "REFERENCE_SHAPE_ONLY", "version": "NOT_EXECUTED"}, "error_code": "EXAMPLE_ONLY"})
    case("accept_runtime_record_shape_not_execution_evidence", "schema", lambda: accept_schema(runtime_shape, validators))
    runtime_missing = copy.deepcopy(runtime_shape); runtime_missing["solver"] = None
    case("reject_runtime_missing_solver_metadata", "negative_schema", lambda: reject_schema(runtime_missing, validators))
    no_disclosure = copy.deepcopy(plan); no_disclosure["disclosure"].remove("OPERATIONAL_SAFETY_NOT_CERTIFIED")
    case("reject_missing_safety_scope_disclosure", "negative_schema", lambda: reject_schema(no_disclosure, validators))
    false_path = copy.deepcopy(replay); false_path["path_check"]["status"] = "PASS"
    case("reject_path_pass_without_model_metadata", "negative_schema", lambda: reject_schema(false_path, validators))
    bad_path_enum = copy.deepcopy(replay); bad_path_enum["steps"][0]["path_status"] = "FAIL"
    case("reject_constraint_fail_used_as_path_failed", "negative_schema", lambda: reject_schema(bad_path_enum, validators))
    zero_duration = copy.deepcopy(replay); zero_duration["steps"][0]["segments"][0]["duration_ms"] = 0
    case("reject_zero_motion_duration", "negative_schema", lambda: reject_schema(zero_duration, validators))

    # These cases deliberately PASS schema and FAIL a separate semantic predicate.
    missing_goal = docs["plan_required_missing.json"]
    case("schema_can_represent_failed_business_goal", "schema_vs_semantics", lambda: accept_schema(missing_goal, validators))
    case("independent_goal_detects_required_missing", "schema_vs_semantics", lambda: ensure(not independently_derived_goal(job, missing_goal), "GOAL01 failed to detect missing required"))
    case("independent_goal_accepts_declared_partial", "schema_vs_semantics", lambda: ensure(independently_derived_goal(docs["job_partial.json"], docs["plan_partial.json"]), "Valid required-only partial rejected"))
    duplicate = copy.deepcopy(job); duplicate["cargo_units"][1]["uid"] = duplicate["cargo_units"][0]["uid"]
    case("duplicate_uid_is_semantic_not_schema_proof", "schema_vs_semantics", lambda: (accept_schema(duplicate, validators), expect_value_error(lambda: minimal_job_relationships(duplicate), "DUPLICATE_UID")))
    missing_target = copy.deepcopy(job); missing_target["goal"]["target_uids"].remove("A-001")
    case("required_target_inclusion_is_semantic", "schema_vs_semantics", lambda: (accept_schema(missing_target, validators), expect_value_error(lambda: minimal_job_relationships(missing_target), "REQUIRED_UID_OUTSIDE_TARGET")))
    missing_support = copy.deepcopy(job); missing_support["policy"]["required_checks"].remove("S01")
    case("full_base_requires_support_check", "schema_vs_semantics", lambda: (accept_schema(missing_support, validators), expect_value_error(lambda: minimal_job_relationships(missing_support), "MISSING_SUPPORT_CHECK")))
    bad_door = copy.deepcopy(job); bad_door["container"]["door_aperture_mm"]["y_max_mm"] = 5000
    case("door_range_is_semantic", "schema_vs_semantics", lambda: (accept_schema(bad_door, validators), expect_value_error(lambda: minimal_job_relationships(bad_door), "INVALID_DOOR_Y_RANGE")))
    missing_check = copy.deepcopy(plan); missing_check["checks"] = [c for c in missing_check["checks"] if c["id"] != "W01"]
    case("required_coverage_is_semantic", "schema_vs_semantics", lambda: (accept_schema(missing_check, validators), ensure(not coverage_complete(job, missing_check), "Missing W01 not detected")))
    false_hash = copy.deepcopy(job); false_hash["job_hash"] = "0" * 64
    case("hash_syntax_is_not_hash_integrity", "schema_vs_semantics", lambda: (accept_schema(false_hash, validators), ensure(digest(false_hash, "Job") != false_hash["job_hash"], "Corrupt hash not detected")))

    case("reject_duplicate_json_keys", "parser", lambda: expect_value_error(lambda: parse_json('{"kind":"Job","kind":"Plan"}'), "DUPLICATE_JSON_KEY"))
    case("reject_nonfinite_json_number", "parser", lambda: expect_value_error(lambda: parse_json('{"x":NaN}'), "NONFINITE_JSON_NUMBER"))
    lexical_float = copy.deepcopy(job); lexical_float["cargo_types"][0]["nominal_mm"][0] = 450.0
    case("integer_lexical_normalization_is_separate", "schema_vs_semantics", lambda: (accept_schema(lexical_float, validators), expect_value_error(lambda: digest(lexical_float, "Job"), "CANONICAL_FLOAT_NOT_SUPPORTED")))

    vectors = load(ROOT / "examples" / "contract_vectors.json")
    ensure({v["orientation"] for v in vectors["rotation_vectors"]} == set(MATRICES), "Golden vectors must cover all six orientations")
    for expected in vectors["rotation_vectors"]:
        case("rotation_scene_" + expected["orientation"], "golden_vectors", lambda e=expected: check_rotation(vectors["rotation_input"], e, vectors["scene_abs_tolerance_m"]))
    for v in vectors["hash_vectors"]:
        value = load(ROOT / v["file"])
        case("golden_hash_" + Path(v["file"]).stem, "golden_vectors", lambda v=v, value=value: ensure(digest(value, v["kind"]) == v["expected_hash"], "Golden digest mismatch"))
    reordered = copy.deepcopy(job)
    for key in ("cargo_types", "cargo_units"):
        reordered[key].reverse()
    reordered["goal"]["target_uids"].reverse(); reordered["policy"]["required_checks"].reverse()
    for cargo_type in reordered["cargo_types"]:
        cargo_type["allowed_rotations"].reverse()
    case("set_array_order_does_not_change_hash", "golden_vectors", lambda: ensure(digest(reordered, "Job") == job["job_hash"], "Set order changed digest"))
    later = copy.deepcopy(job); later["job_revision"] += 1; later["created_at"] = "2026-11-18T00:00:00Z"
    case("revision_same_hash_still_not_current", "golden_vectors", lambda: (ensure(digest(later, "Job") == job["job_hash"], "Revision entered feasibility hash"), ensure(not currentness(later, plan), "Old revision silently reused")))
    changed = copy.deepcopy(job); changed["cargo_types"][0]["measured_outer_mm"][0] += 1
    case("changed_measured_size_changes_hash", "golden_vectors", lambda: ensure(digest(changed, "Job") != job["job_hash"], "Dimension edit did not change digest"))
    for v in vectors["unicode_vectors"]:
        def check_unicode(v=v):
            text = canonical_json(v["payload"])
            ensure(text == v["expected_canonical_json"], "Canonical Unicode text mismatch")
            ensure(text.encode("utf-8").hex() == v["expected_utf8_hex"], "UTF-8 mismatch")
            ensure(hashlib.sha256(text.encode("utf-8")).hexdigest() == v["expected_sha256"], "Unicode digest mismatch")
            ensure(parse_json(text) == v["payload"], "Unicode round-trip changed data")
        case("unicode_" + v["id"], "golden_vectors", check_unicode)
    case("unicode_no_silent_normalization", "golden_vectors", lambda: ensure(vectors["unicode_vectors"][1]["expected_sha256"] != vectors["unicode_vectors"][2]["expected_sha256"], "Normalization policy lost distinct code points"))
    mass = vectors["mass_vector"]
    case("decimal_mass_exact_sum", "golden_vectors", lambda: ensure(format(sum((Decimal(v) for v in mass["inputs_kg"]), Decimal("0")), ".3f") == mass["expected_sum_kg"], "Mass sum incorrect"))
    for v in vectors["dimension_mode_vectors"]:
        def check_mode(v=v):
            if v["mode"] == "MEASURED":
                body = v["measured_outer_mm"]
            elif v["mode"] == "CONSERVATIVE":
                b = v["physical_bulge_faces_mm"]
                body = [v["nominal_mm"][i] + b[2 * i] + b[2 * i + 1] for i in range(3)]
            else:
                body = v["nominal_mm"]
            equal_numbers(body, v["expected_body_size_local_mm"])
        case("mode_no_double_bulge_" + v["mode"], "golden_vectors", check_mode)

    failures = [row for row in results if row["status"] != "PASS"]
    group_counts = {}
    for row in results:
        group_counts[row["group"]] = group_counts.get(row["group"], 0) + 1
    report = {
        "status": "FAIL" if failures else "PASS",
        "scope": "REFERENCE_SCHEMAS_AND_PYTHON_CONTRACT_VECTORS_ONLY",
        "core_schema_version": "0.2.0",
        "jsonschema_version": version("jsonschema"),
        "tests": len(results), "passed": len(results) - len(failures), "failed": len(failures),
        "groups": group_counts,
        "failures": failures,
        "not_proven": ["production validator completeness", "solver search or runtime", "JavaScript implementation", "rendered 3D motion", "route collision checking", "Windows/offline installer", "physical loading", "truth of declared evidence/source metadata"]
    }
    if args.verbose:
        report["results"] = results
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(json.dumps({"status": "ERROR", "code": "CONTRACT_QA_SETUP_ERROR", "message": str(exc)}, ensure_ascii=False))
        sys.exit(2)
