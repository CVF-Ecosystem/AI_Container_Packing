#!/usr/bin/env python3
"""Offline QA of finite v4.3 presentation vectors; not a production validator.

No network, solver, UI, physical measurements, or file writes.
"""

import copy
import json
import re
import sys
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODES = {"NOMINAL", "MEASURED", "CONSERVATIVE"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    def reject_constant(value):
        raise ValueError("Nonfinite JSON constant: " + value)

    return json.loads(Path(path).read_text(encoding="utf-8"), parse_constant=reject_constant)


def nonnegative_mm(value, label):
    require(type(value) is int and value >= 0, label + " must be integer mm >= 0")
    return value


def positive_mm(value, label):
    require(type(value) is int and value > 0, label + " must be integer mm > 0")
    return value


def pair(value, label):
    require(isinstance(value, list) and len(value) == 2, label + " must have minus/plus")
    return [nonnegative_mm(v, label) for v in value]


def kg(value):
    require(isinstance(value, str) and re.fullmatch(r"(0|[1-9][0-9]*)\.[0-9]{3}", value),
            "kg must be a canonical decimal string with three decimal places")
    return Decimal(value)


def verify_source(source):
    require(source["kind"] == "SYNTHETIC", "These examples must remain synthetic")
    require(bool(source["scenario_id"]) and bool(source["scenario_revision"]) and bool(source["reference"]),
            "Missing scenario/source attribution")
    require(all(source[k] is None for k in ("job_ref", "run_ref", "plan_ref")),
            "Standalone vectors must not fabricate core/runtime references")


def body_axis(item, mode):
    nominal = positive_mm(item["nominal_axis_mm"], "nominal axis")
    bulge = pair(item["physical_bulge_axis_faces_mm"], "physical bulge")
    if mode == "NOMINAL":
        return nominal
    if mode == "MEASURED":
        # Measured outer size already represents the body; no second bulge.
        return positive_mm(item["measured_outer_axis_mm"], "measured outer axis")
    require(mode == "CONSERVATIVE", "Unsupported dimension mode")
    return nominal + sum(bulge)


def margin_result(case):
    require(case["dimension_mode"] in MODES, "No fourth dimension mode")
    scope = case["scope"]
    if scope["kind"] == "ARBITRARY_PLAN":
        require(scope["row_identified"] is False and case["row"] is None,
                "This N/A vector has no identified row")
        return {
            "display_status": "N_A_ROW_NOT_IDENTIFIED",
            "residual_margin_mm": None,
            "actual_plan_residual_mm": None,
            "residual_location": "NOT_APPLICABLE",
            "global_feasibility_claim": False,
        }

    require(scope["kind"] == "DECLARED_ROW_BUDGET", "Unsupported example scope")
    require(scope["axis"] in {"X", "Y", "Z"}, "Missing world axis")
    require(scope["orientations_fixed"] is True and scope["one_serial_row_assumed"] is True,
            "Row arithmetic requires explicit fixed-row assumptions")
    require(scope["positions_provided"] is False, "These vectors do not validate Plan row identification")
    row = case["row"]
    span = positive_mm(row["span_mm"], "span")
    walls = pair(row["wall_clearance_mm"], "wall clearance")
    usable = span - sum(walls)
    require(usable > 0, "Usable span must be positive")
    gap = nonnegative_mm(row["gap_between_envelopes_mm"], "inter-envelope gap")
    items = row["items"]
    require(bool(items) and len({i["item_id"] for i in items}) == len(items), "Empty/duplicate row items")
    require(bool(row["profile_ref"]), "Missing profile reference")
    body_total = sum(body_axis(item, case["dimension_mode"]) for item in items)
    reserve_total = sum(sum(pair(item["uncertainty_reserve_axis_faces_mm"], "reserve")) for item in items)
    gaps = (len(items) - 1) * gap
    required = body_total + reserve_total + gaps
    residual = usable - required
    physical_empty = usable - body_total
    require(physical_empty >= 0, "These finite examples do not label negative body balance as empty space")
    require(physical_empty == reserve_total + gaps + residual, "Residual decomposition mismatch")
    return {
        "display_status": "ROW_BUDGET_ONLY",
        "usable_span_mm": usable,
        "body_total_mm": body_total,
        "reserve_total_mm": reserve_total,
        "minimum_gap_total_mm": gaps,
        "required_span_mm": required,
        "residual_margin_mm": residual,
        "physical_empty_inside_usable_mm": physical_empty,
        "physical_empty_full_span_mm": span - body_total,
        "row_necessary_condition": "SATISFIED" if residual >= 0 else "VIOLATED",
        "actual_plan_residual_mm": None,
        "residual_location": "UNKNOWN_WITHOUT_POSITIONS",
        "global_feasibility_claim": False,
    }


def diagnostic_result(evidence):
    kind = evidence["kind"]
    result = {"scope": evidence["scope"], "proves_goal_impossible": False}
    if kind == "MISSING_INPUT_FIELD":
        require(evidence["scope"] == "INPUT" and evidence["field"] == "gross_mass_kg"
                and evidence["field_value"] is None, "Missing-mass evidence mismatch")
        result.update(category="INPUT_DATA", reason_code="INPUT_MASS_REQUIRED",
                      affected_uids=sorted(evidence["affected_uids"]), unplaced_cause="NOT_APPLICABLE")
    elif kind == "MANDATORY_PAYLOAD_BOUND":
        require(evidence["scope"] == "JOB_TARGET", "Payload proof must identify its target scope")
        units = {u["uid"]: u for u in evidence["units"]}
        require(len(units) == len(evidence["units"]), "Duplicate payload UID")
        target = set(evidence["target_uids"])
        require(len(target) == len(evidence["target_uids"]) and target <= units.keys(), "Invalid target set")
        require(all(type(u["required"]) is bool for u in units.values()), "Required must be boolean")
        required = {uid for uid, u in units.items() if u["required"]}
        require(required <= target, "Every required UID must be targeted")
        mode = evidence["goal_mode"]
        require(mode in {"CAN_ALL_FIT", "BEST_FEASIBLE_PARTIAL"}, "Unsupported goal")
        mandatory = target if mode == "CAN_ALL_FIT" else required
        for u in units.values():
            require(kg(u["gross_mass_kg"]) > 0, "Mass must be positive")
        total = sum((kg(units[uid]["gross_mass_kg"]) for uid in mandatory), Decimal(0))
        limit = kg(evidence["payload_kg"])
        require(limit > 0 and total > limit, "Payload bound does not prove goal impossible")
        result.update(category="JOB_PRECHECK_PROOF", reason_code="MANDATORY_PAYLOAD_EXCEEDED",
                      affected_uids=sorted(mandatory), proves_goal_impossible=True,
                      unplaced_cause="NOT_ATTRIBUTED_TO_INDIVIDUAL_UID",
                      mandatory_mass_kg=f"{total:.3f}", excess_kg=f"{total-limit:.3f}")
    elif kind == "CANDIDATE_AABB_OVERLAP":
        require(evidence["scope"] == "CANDIDATE" and evidence["check_id"] == "G03", "Candidate scope mismatch")
        require(len(evidence["placements"]) == 2, "Finite overlap vector requires two boxes")
        first, second = evidence["placements"]
        overlap = 1
        for item in (first, second):
            require(len(item["body_origin_mm"]) == 3 and len(item["body_size_mm"]) == 3, "Invalid AABB vector")
            for x in item["body_origin_mm"]:
                nonnegative_mm(x, "body origin")
            for x in item["body_size_mm"]:
                positive_mm(x, "body size")
        for axis in range(3):
            lo = max(first["body_origin_mm"][axis], second["body_origin_mm"][axis])
            hi = min(first["body_origin_mm"][axis] + first["body_size_mm"][axis],
                     second["body_origin_mm"][axis] + second["body_size_mm"][axis])
            overlap *= max(0, hi-lo)
        require(overlap > 0, "No overlap evidence; touching is not interior overlap")
        result.update(category="CANDIDATE_CHECK_FAILURE", reason_code="CANDIDATE_OVERLAP",
                      affected_uids=sorted([first["uid"], second["uid"]]),
                      unplaced_cause="NOT_ATTRIBUTED_TO_OTHER_UIDS", overlap_volume_mm3=overlap)
    elif kind == "RUN_BUDGET_EVENT":
        require(evidence["scope"] == "RUN" and evidence["search_started"] is True
                and evidence["hypothetical_run_state"] == "TIMEOUT" and evidence["goal_satisfied"] is False,
                "Budget diagnosis requires a completed search-budget event in its hypothetical vector")
        require(type(evidence["budget_s"]) is int and evidence["budget_s"] > 0,
                "Budget must be a positive integer number of seconds in this vector")
        require(evidence["individual_unplaced_cause_evidence"] is None, "This budget vector has no individual cause evidence")
        result.update(category="SEARCH_BUDGET", reason_code="SEARCH_BUDGET_EXHAUSTED",
                      affected_uids=sorted(evidence["missing_target_uids"]), unplaced_cause="UNKNOWN")
    elif kind == "UNSUPPORTED_STACK_PROFILE":
        require(evidence["scope"] == "CAPABILITY" and evidence["support_policy"] == "BOX_MODEL_FULL_BASE",
                "Unsupported-profile scope mismatch")
        require(sum(pair(evidence["world_vertical_reserve_mm"], "world Z reserve")) > 0,
                "This unsupported-profile reason requires virtual Z reserve")
        result.update(category="UNSUPPORTED_CAPABILITY", reason_code="UNSUPPORTED_PROFILE",
                      affected_uids=sorted(evidence["affected_uids"]), unplaced_cause="NOT_A_PHYSICAL_INFEASIBILITY_PROOF")
    elif kind == "UNPLACED_WITHOUT_CAUSAL_EVIDENCE":
        require(evidence["scope"] == "UID" and evidence["causal_evidence"] is None, "Unknown-cause vector mismatch")
        # Visual fill/volume impressions in noncausal_context are not a proof.
        result.update(category="UNKNOWN", reason_code="UNPLACED_CAUSE_UNKNOWN",
                      affected_uids=sorted(evidence["unplaced_uids"]), unplaced_cause="UNKNOWN")
    else:
        raise ValueError("Unsupported diagnostic vector kind: " + str(kind))
    return result


def check_margin_case(case):
    verify_source(case["source"])
    actual = margin_result(case)
    require(actual == case["expected"], "Margin expectation mismatch: " + case["case_id"])
    return actual


def check_diagnostic_case(case):
    verify_source(case["source"])
    actual = diagnostic_result(case["evidence"])
    expected = case["expected"]
    require(bool(expected["message_vi"]) and bool(expected["next_action_vi"]), "Missing Vietnamese presentation")
    require(actual == {k: v for k, v in expected.items() if k not in {"message_vi", "next_action_vi"}},
            "Diagnostic expectation mismatch: " + case["case_id"])
    return actual


def expect_rejected(callback, label):
    try:
        callback()
    except (ValueError, KeyError, TypeError):
        return label
    raise ValueError("Invalid vector was accepted: " + label)


def main():
    margins = load(ROOT / "examples/margin_scenarios.json")
    diagnostics = load(ROOT / "examples/diagnostic_examples.json")
    require(margins["kind"] == "MarginExamples" and margins["evidence_kind"] == "SYNTHETIC_ROW_ARITHMETIC", "Margin provenance")
    require(diagnostics["kind"] == "DiagnosticExamples" and diagnostics["evidence_kind"] == "SYNTHETIC_DIAGNOSTIC_VECTOR", "Diagnostic provenance")
    require(margins["core_schema_version_unchanged"] == diagnostics["core_schema_version_unchanged"] == "0.2.0", "Core schema was not changed")
    margin_cases = {c["case_id"]: c for c in margins["cases"]}
    diagnostic_cases = {c["case_id"]: c for c in diagnostics["cases"]}
    require(len(margin_cases) == len(margins["cases"]) and len(diagnostic_cases) == len(diagnostics["cases"]), "Duplicate case IDs")
    margin_results = {name: check_margin_case(case) for name, case in margin_cases.items()}
    diagnostic_results = {name: check_diagnostic_case(case) for name, case in diagnostic_cases.items()}
    measured = margin_cases["ROW_MEASURED_R20"]
    result = margin_results["ROW_MEASURED_R20"]
    require(result["residual_margin_mm"] == 20 and result["physical_empty_inside_usable_mm"] == 60
            and result["physical_empty_full_span_mm"] == 80, "Core 20/60/80 decomposition")
    require(margin_results["ROW_MEASURED_GAP2_R14"]["residual_margin_mm"] == 14
            and margin_results["ROW_MEASURED_GAP10_DEFICIT10"]["residual_margin_mm"] == -10, "Gap count must be n-1")
    require(margin_results["ROW_CONSERVATIVE_R20"]["residual_margin_mm"] == 20
            and margin_results["ROW_NOMINAL_R60"]["residual_margin_mm"] == 60, "Existing mode formulas")
    one = copy.deepcopy(measured)
    one["row"]["items"] = one["row"]["items"][:1]
    one["row"]["gap_between_envelopes_mm"] = 10
    require(margin_result(one)["minimum_gap_total_mm"] == 0, "A single item has no inter-item gap")
    preserved = copy.deepcopy(measured)
    for item in preserved["row"]["items"]:
        item["physical_bulge_axis_faces_mm"] = [100, 100]
    require(margin_result(preserved)["residual_margin_mm"] == 20, "Measured mode must not add saved bulge")

    negative_checks = []
    bad = copy.deepcopy(measured)
    bad["expected"]["residual_margin_mm"] = 60
    negative_checks.append(expect_rejected(lambda: check_margin_case(bad), "physical empty is not residual"))
    bad = copy.deepcopy(measured)
    bad["dimension_mode"] = "ULTRA_CONSERVATIVE"
    negative_checks.append(expect_rejected(lambda: margin_result(bad), "fourth mode rejected"))
    bad = copy.deepcopy(measured)
    del bad["row"]["items"][0]["measured_outer_axis_mm"]
    negative_checks.append(expect_rejected(lambda: margin_result(bad), "missing measured size rejected"))
    bad = copy.deepcopy(margin_cases["ARBITRARY_PLAN_NO_ROW"])
    bad["expected"]["residual_margin_mm"] = 0
    negative_checks.append(expect_rejected(lambda: check_margin_case(bad), "unidentified row is N/A not zero"))
    bad = copy.deepcopy(diagnostic_cases["D_REQUIRED_MASS_PROOF"])
    bad["evidence"]["goal_mode"] = "BEST_FEASIBLE_PARTIAL"
    bad["evidence"]["units"][1]["required"] = False
    negative_checks.append(expect_rejected(lambda: diagnostic_result(bad["evidence"]), "optional weight cannot prove partial goal impossible"))
    bad = copy.deepcopy(diagnostic_cases["D_CANDIDATE_OVERLAP"])
    bad["evidence"]["placements"][1]["body_origin_mm"][0] = 100
    negative_checks.append(expect_rejected(lambda: diagnostic_result(bad["evidence"]), "touching faces do not prove overlap"))
    bad = copy.deepcopy(diagnostic_cases["D_SEARCH_BUDGET"])
    bad["evidence"]["hypothetical_run_state"] = "DRAFT"
    negative_checks.append(expect_rejected(lambda: diagnostic_result(bad["evidence"]), "draft is not budget exhaustion"))
    bad = copy.deepcopy(diagnostic_cases["D_UNKNOWN_UNPLACED"])
    bad["expected"]["reason_code"] = "NOT_ENOUGH_SPACE"
    negative_checks.append(expect_rejected(lambda: check_diagnostic_case(bad), "unknown UID cause must not be guessed"))
    require(diagnostic_results["D_SEARCH_BUDGET"]["unplaced_cause"] == "UNKNOWN"
            and not diagnostic_results["D_CANDIDATE_OVERLAP"]["proves_goal_impossible"], "Diagnostic scope boundary")

    print(json.dumps({
        "result": "PASS",
        "scope": "Finite synthetic row arithmetic and evidence-derived presentation vectors only",
        "margin_cases_verified": len(margin_results),
        "diagnostic_cases_verified": len(diagnostic_results),
        "negative_checks": negative_checks,
        "invariants": ["residual after all allowances once", "20 mm residual versus 60 mm body-empty usable space",
                       "existing three dimension modes", "measured no added bulge", "n-1 inter-envelope gaps",
                       "row budget does not locate slack or prove global fit", "unidentified Plan row is N/A",
                       "candidate failure differs from Job proof", "budget differs from individual unplaced cause"],
        "solver_executed": False,
        "windows_tested": False,
        "rendered_ui_tested": False,
        "plan_row_identification_implemented": False,
        "field_pilot_done": False,
        "files_modified_by_script": False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        print(json.dumps({"result": "FAIL", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
