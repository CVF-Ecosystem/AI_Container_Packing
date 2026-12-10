#!/usr/bin/env python3
"""Finite S02 multi-state regressions, not a solver or production validator."""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

# Import the inherited evaluator without creating files in the delivered package.
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("v431_reference_handoff", ROOT / "qa/check_handoff.py")
HANDOFF = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HANDOFF)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expect_error(action, exception_type, text):
    try:
        action()
    except exception_type as exc:
        require(text in str(exc), "Unexpected error: " + str(exc))
        return
    raise ValueError("Expected rejection: " + text)


def make_case(base_job, base_plan, case):
    job, plan = copy.deepcopy(base_job), copy.deepcopy(base_plan)
    job["cargo_types"][0]["max_weight_above_kg"] = case["limit_a_kg"]
    job["cargo_types"][1]["max_weight_above_kg"] = case["limit_b_kg"]
    job["cargo_types"][0]["stackability"] = case.get("stackability_a", True)
    if not case["s02_required"]:
        job["policy"]["required_checks"].remove("S02")
    if case.get("split_upper_unknown_type"):
        upper_type = copy.deepcopy(job["cargo_types"][0])
        upper_type["cargo_type_id"] = "TYPE-A-UPPER-UNKNOWN-SYN"
        upper_type["max_weight_above_kg"] = None
        job["cargo_types"].append(upper_type)
        next(unit for unit in job["cargo_units"] if unit["uid"] == "A-002")["cargo_type_id"] = upper_type["cargo_type_id"]
    if case["stacked"]:
        lower = next(p for p in plan["placements"] if p["uid"] == "A-001")
        upper = next(p for p in plan["placements"] if p["uid"] == "A-002")
        upper["body_origin_mm"] = [lower["body_origin_mm"][0], lower["body_origin_mm"][1], lower["body_origin_mm"][2] + lower["body_size_mm"][2]]
    job["job_revision"] += 100
    job["job_hash"] = HANDOFF.digest(job, "Job")
    plan["source"].update({key: job[key] for key in ("job_id", "job_revision", "job_hash")})
    plan["source"]["run_id"] = "SYN-V431-" + case["id"]
    report = HANDOFF.computed_check_report(job, plan)
    required = HANDOFF.required_check_ids(job)
    for row in plan["checks"]:
        if row["id"] in report:
            derived = report[row["id"]]
            row["status"] = derived["status"]
            row["required"] = row["id"] in required
            row["method"] = derived["method"]
            row["evidence"] = derived["evidence"]
            if row["id"] == "S02":
                # Keep the existing core Plan schema: detailed support evidence
                # can be serialized as text, rather than adding a hidden field.
                row["evidence"] += " " + json.dumps(derived["per_uid"], ensure_ascii=False, sort_keys=True)
    plan["plan_validation"] = HANDOFF.reduce_plan_validation(job, report)
    plan["plan_hash"] = HANDOFF.digest(plan, "Plan")
    return job, plan, report


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        print(json.dumps({"result": "INCOMPLETE", "scope": "finite strength reference QA", "error": "The imported finite evaluator requires normal Python assertions; do not use -O.", "runtime_tested": False}))
        return 2

    vectors_path = ROOT / "examples/strength_vectors_v431.json"
    vectors = HANDOFF.load(vectors_path)
    base_job_path, base_plan_path = ROOT / vectors["base_job"], ROOT / vectors["base_plan"]
    base_job, base_plan = HANDOFF.load(base_job_path), HANDOFF.load(base_plan_path)
    before_hashes = {str(p.relative_to(ROOT)): file_sha(p) for p in (base_job_path, base_plan_path, vectors_path)}
    results, observed = [], []

    def test(name, action):
        try:
            action()
            results.append({"id": name, "status": "PASS"})
        except Exception as exc:
            results.append({"id": name, "status": "FAIL", "detail": str(exc)})

    cases = {}
    for vector in vectors["cases"]:
        def evaluate(vector=vector):
            job, plan, report = make_case(base_job, base_plan, vector)
            statuses = HANDOFF.computed_checks(job, plan)
            require(all(isinstance(s, str) for s in statuses.values()), "Mixed boolean/status evaluator API")
            require(statuses["S01"] == vector["expected_s01"], "S01 mismatch")
            require(statuses["S02"] == vector["expected_s02"], "S02 mismatch")
            require(plan["plan_validation"] == vector["expected_plan"], "Plan reduction mismatch")
            per_uid = report["S02"]["per_uid"]
            require(sorted(row["uid"] for row in per_uid if row["status"] == "NOT_CHECKED") == vector["expected_unknown_uids"], "Unknown UID evidence mismatch")
            require(sorted(row["uid"] for row in per_uid if row["status"] == "FAIL") == vector["expected_failed_uids"], "Failed UID evidence mismatch")
            a001 = next(row for row in per_uid if row["uid"] == "A-001")
            require(a001["load_above_kg"] == vector["expected_a001_load_above_kg"], "Computed load mismatch")
            require(a001["descendant_uids"] == (["A-002"] if vector["stacked"] else []), "Unique descendant evidence mismatch")
            for row in per_uid:
                if row["max_weight_above_kg"] is None:
                    require(row["status"] == "NOT_CHECKED" and row["reason_code"] == "STRENGTH_LIMIT_UNKNOWN", "Unknown strength was relabeled or exempted")
            stored = next(row for row in plan["checks"] if row["id"] == "S02")
            require(stored["required"] is vector["s02_required"], "Optional flag not preserved")
            require(stored["status"] == report["S02"]["status"], "Optional/required status hidden")
            HANDOFF.validate_plan(job, plan)
            cases[vector["id"]] = (job, plan, report)
            observed.append({"case": vector["id"], "s01": statuses["S01"], "s02": statuses["S02"], "s02_required": vector["s02_required"], "plan_validation": plan["plan_validation"], "per_uid": per_uid})
        test(vector["id"], evaluate)

    require("floor_known" in cases and "floor_unknown_required" in cases and "floor_unknown_optional" in cases, "Base regression cases failed; cannot run reducer negatives")
    known_job, known_plan, known_report = cases["floor_known"]

    def reducer_case(ident, changes, expected, optional=False):
        job = copy.deepcopy(known_job)
        if optional:
            job["policy"]["required_checks"].remove("S02")
        report = copy.deepcopy(known_report)
        for check_id, value in changes.items():
            if value is None:
                report.pop(check_id, None)
            else:
                report[check_id].update(value)
        test(ident, lambda: require(HANDOFF.reduce_plan_validation(job, report) == expected, "Reducer status mismatch"))

    reducer_case("required_error_is_incomplete", {"S02": {"status": "ERROR"}}, "INCOMPLETE")
    reducer_case("required_missing_is_incomplete", {"S02": None}, "INCOMPLETE")
    reducer_case("required_unknown_is_incomplete", {"S02": {"status": "NOT_CHECKED"}}, "INCOMPLETE")
    reducer_case("required_fail_precedes_other_unknown", {"S02": {"status": "FAIL"}, "W01": {"status": "NOT_CHECKED"}}, "FAILED")
    reducer_case("required_fail_precedes_other_error", {"S02": {"status": "ERROR"}, "G03": {"status": "FAIL"}}, "FAILED")
    reducer_case("required_fail_precedes_missing", {"S02": None, "GOAL01": {"status": "FAIL"}}, "FAILED")
    reducer_case("candidate_required_false_cannot_relax_job", {"S02": {"status": "FAIL", "required": False}}, "FAILED")
    reducer_case("zero_load_na_label_not_an_exception", {"S02": {"status": "NOT_APPLICABLE"}}, "INCOMPLETE")
    reducer_case("unknown_status_does_not_create_success", {"S02": {"status": "BOGUS"}}, "INCOMPLETE")
    reducer_case("optional_unknown_keeps_required_success", {"S02": {"status": "NOT_CHECKED", "required": False}}, "VALIDATED_DECLARED_CHECKS", optional=True)
    reducer_case("optional_error_keeps_required_success", {"S02": {"status": "ERROR", "required": False}}, "VALIDATED_DECLARED_CHECKS", optional=True)
    test("empty_report_is_incomplete", lambda: require(HANDOFF.reduce_plan_validation(known_job, {}) == "INCOMPLETE", "Empty report passed"))

    unknown_job, unknown_plan, unknown_report = cases["floor_unknown_required"]
    def reject_false_fail():
        bad = copy.deepcopy(unknown_plan)
        next(row for row in bad["checks"] if row["id"] == "S02")["status"] = "FAIL"
        bad["plan_validation"] = "FAILED"; bad["plan_hash"] = HANDOFF.digest(bad, "Plan")
        expect_error(lambda: HANDOFF.validate_plan(unknown_job, bad), AssertionError, "Check status mismatch: S02")
    test("unknown_strength_cannot_be_saved_as_false_fail", reject_false_fail)

    def missing_row_has_incomplete_plan():
        incomplete = copy.deepcopy(known_plan)
        incomplete["checks"] = [row for row in incomplete["checks"] if row["id"] != "W01"]
        incomplete["plan_validation"] = "INCOMPLETE"; incomplete["plan_hash"] = HANDOFF.digest(incomplete, "Plan")
        HANDOFF.validate_plan(known_job, incomplete)
        wrong = copy.deepcopy(incomplete); wrong["plan_validation"] = "VALIDATED_DECLARED_CHECKS"; wrong["plan_hash"] = HANDOFF.digest(wrong, "Plan")
        expect_error(lambda: HANDOFF.validate_plan(known_job, wrong), AssertionError, "expected INCOMPLETE")
    test("saved_report_missing_required_row_cannot_claim_success", missing_row_has_incomplete_plan)

    def omitted_known_failure_cannot_hide_as_incomplete(check_id):
        if check_id == "GOAL01":
            catalog = HANDOFF.load(ROOT / "examples/catalog.json")
            entry = next(row for row in catalog["cases"] if not row["expected_goal_pass"])
            job = HANDOFF.load(ROOT / "examples" / entry["job"])
            plan = HANDOFF.load(ROOT / "examples" / entry["plan"])
        else:
            job, plan = copy.deepcopy(known_job), copy.deepcopy(known_plan)
            lower = next(row for row in plan["placements"] if row["uid"] == "A-001")
            next(row for row in plan["placements"] if row["uid"] == "A-002")["body_origin_mm"] = list(lower["body_origin_mm"])
        report = HANDOFF.computed_check_report(job, plan)
        require(report[check_id]["status"] == "FAIL", "The negative fixture must contain a known violation")
        for row in plan["checks"]:
            if row["id"] in report:
                row["status"] = report[row["id"]]["status"]
        plan["checks"] = [row for row in plan["checks"] if row["id"] != check_id]
        plan["plan_validation"] = "INCOMPLETE"; plan["plan_hash"] = HANDOFF.digest(plan, "Plan")
        expect_error(lambda: HANDOFF.validate_plan(job, plan), AssertionError, "expected FAILED")
        plan["plan_validation"] = "FAILED"; plan["plan_hash"] = HANDOFF.digest(plan, "Plan")
        HANDOFF.validate_plan(job, plan)

    test("omitted_known_goal_failure_still_dominates", lambda: omitted_known_failure_cannot_hide_as_incomplete("GOAL01"))
    test("omitted_known_geometry_failure_still_dominates", lambda: omitted_known_failure_cannot_hide_as_incomplete("G03"))

    def optional_unknown_must_be_visible():
        job, plan, report = cases["floor_unknown_optional"]
        hidden = copy.deepcopy(plan)
        hidden["checks"] = [row for row in hidden["checks"] if row["id"] != "S02"]
        hidden["plan_hash"] = HANDOFF.digest(hidden, "Plan")
        expect_error(lambda: HANDOFF.validate_plan(job, hidden), AssertionError, "Optional S02 unknown/failure must remain visible")
    test("optional_unknown_cannot_be_silently_omitted", optional_unknown_must_be_visible)

    unsupported = copy.deepcopy(known_job)
    unsupported["policy"]["required_checks"].append("D02")
    unsupported["job_hash"] = HANDOFF.digest(unsupported, "Job")
    test("unsupported_required_check_explicit_scope_error", lambda: expect_error(lambda: HANDOFF.validate_job(unsupported), HANDOFF.HarnessScopeError, "UNSUPPORTED_REQUIRED_CHECK: D02"))
    spoofed = copy.deepcopy(known_report); spoofed["D02"] = {"id": "D02", "status": "PASS", "required": True}
    test("unsupported_required_spoof_pass_not_accepted", lambda: expect_error(lambda: HANDOFF.reduce_plan_validation(unsupported, spoofed), HANDOFF.HarnessScopeError, "UNSUPPORTED_REQUIRED_CHECK: D02"))
    missing_support = copy.deepcopy(known_job)
    missing_support["policy"]["required_checks"].remove("S01")
    missing_support["job_hash"] = HANDOFF.digest(missing_support, "Job")
    test("optional_strength_does_not_relax_full_base_support", lambda: expect_error(lambda: HANDOFF.validate_job(missing_support), AssertionError, "Missing S01 required by BOX_MODEL_FULL_BASE"))
    reduced_support_report = copy.deepcopy(known_report); reduced_support_report.pop("S01")
    test("reducer_core_support_cannot_be_dropped_by_job_array", lambda: require(HANDOFF.reduce_plan_validation(missing_support, reduced_support_report) == "INCOMPLETE", "S01 bypassed"))

    # Every original catalog case must still keep its original hashes and outcome.
    catalog = HANDOFF.load(ROOT / "examples/catalog.json")
    for entry in catalog["cases"]:
        def original_case(entry=entry):
            job = HANDOFF.load(ROOT / "examples" / entry["job"])
            plan = HANDOFF.load(ROOT / "examples" / entry["plan"])
            statuses = HANDOFF.validate_plan(job, plan)
            require((statuses["GOAL01"] == "PASS") is entry["expected_goal_pass"], "Original goal result changed")
        test("original_catalog_" + entry["case_id"], original_case)

    test("read_only_original_inputs", lambda: require(all(file_sha(ROOT / path) == value for path, value in before_hashes.items()), "Delivered fixture changed"))
    failures = [row for row in results if row["status"] == "FAIL"]
    answer = {
        "result": "FAIL" if failures else "PASS",
        "scope": "FINITE_S02_STATUS_AND_REQUIRED_CHECK_REDUCTION_REFERENCE",
        "tests": len(results), "passed": len(results) - len(failures), "failed": len(failures),
        "strength_vectors": len(vectors["cases"]),
        "zero_load_unknown_policy": "NOT_CHECKED; no new NOT_APPLICABLE exception",
        "runtime_tested": False, "solver_executed": False, "field_strength_verified": False,
        "production_validator_complete": False, "files_modified": False,
        "failures": failures
    }
    if args.verbose:
        answer["results"] = results
        answer["observed_reference_cases"] = observed
    print(json.dumps(answer, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(json.dumps({"result": "FAIL", "scope": "finite S02 reference QA", "error": str(exc), "runtime_tested": False}, ensure_ascii=False))
        sys.exit(1)
