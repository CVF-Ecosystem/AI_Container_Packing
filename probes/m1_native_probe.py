#!/usr/bin/env python3
"""Bounded Windows verification of the frozen five-carton M1 Job."""

import argparse
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
from importlib import metadata
import io
import json
from pathlib import Path
import platform
import subprocess
import sys
import time
import zipfile


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "reference" / "handoff-v4.3.1"
JOB_PATH = REFERENCE / "examples" / "job_stacked_positive.json"
EVIDENCE = ROOT / "evidence" / "m1-native-probe"
RAW_PATH = EVIDENCE / "native-output.json"
CANDIDATE_PATH = EVIDENCE / "normalized-candidate.json"
LOG_PATH = EVIDENCE / "probe-log.txt"
JOB_SHA = "b63f9bc0a90e30c8c27b4b5364ce8beff509ccad6d6b31a30dc70a5b4f96d338"
WHEEL = "packingsolver-0.1.1373-cp312-abi3-win_amd64.whl"
WHEEL_SHA = "986f4676ec5274039c6e18ffeff6311ebf2c5e426f6d46b82dcf7c45c686c9f3"
SOURCE_COMMIT = "a0669529ef8f07bd46c69084b484a36e9a7642e0"
NATIVE_LIMIT_S = 15
PROCESS_LIMIT_S = 20
MAX_ATTEMPTS = 3


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def job_input():
    data = JOB_PATH.read_bytes()
    require(sha(data) == JOB_SHA, "Frozen Job SHA-256 mismatch")
    return json.loads(data)


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def artifact(wheel):
    require(platform.system() == "Windows" and platform.machine() == "AMD64", "AMD64 Windows required")
    require(sys.implementation.name == "cpython" and sys.version_info >= (3, 12)
            and sys.prefix != sys.base_prefix, "Isolated CPython 3.12+ required")
    require(wheel.name == WHEEL and sha(wheel.read_bytes()) == WHEEL_SHA, "Wheel identity mismatch")
    dist = metadata.distribution("packingsolver")
    require(dist.version == "0.1.1373", "Wrong installed distribution version")
    natives = [entry for entry in dist.files if entry.suffix == ".pyd"]
    require(len(natives) == 1, "Expected exactly one native binary in distribution")
    entry = natives[0]
    binary = dist.locate_file(entry).resolve()
    require(binary.is_relative_to(Path(sys.prefix).resolve()), "Native binary is outside isolated environment")
    binary_sha = sha(binary.read_bytes())
    with zipfile.ZipFile(wheel) as archive:
        require(sha(archive.read(entry.as_posix())) == binary_sha, "Installed binary differs from pinned wheel")
    return {
        "system": platform.platform(),
        "architecture": platform.machine(),
        "python": sys.executable,
        "python_version": platform.python_version(),
        "distribution": dist.metadata["Name"],
        "version": dist.version,
        "wheel": str(wheel),
        "wheel_sha256": WHEEL_SHA,
        "publisher_commit": SOURCE_COMMIT,
        "native_binary": str(binary),
        "native_binary_sha256": binary_sha,
    }


def solver_input(job, objective):
    policy = job["policy"]
    gap = policy["inter_item_gap_world_mm"]
    clearance = policy["container_clearance_faces_mm"]
    bin_size = [length - clearance[2*i] - clearance[2*i+1] + gap[i]
                for i, length in enumerate(job["container"]["interior_mm"])]
    require(policy["support_policy"] == "BOX_MODEL_FULL_BASE", "Unexpected support policy")
    require(job["goal"]["mode"] == "CAN_ALL_FIT", "Expected all-target goal")
    require(set(job["goal"]["target_uids"]) == {unit["uid"] for unit in job["cargo_units"]},
            "Expected full inventory target")
    items = []
    for cargo in job["cargo_types"]:
        require(cargo["dimension_mode"] == "CONSERVATIVE" and cargo["allowed_rotations"] == ["XYZ"]
                and cargo["stackability"] and cargo["max_weight_above_kg"] is not None,
                "Probe encoder covers this known-strength upright fixture only")
        uids = sorted(unit["uid"] for unit in job["cargo_units"]
                      if unit["cargo_type_id"] == cargo["cargo_type_id"] and unit["required"])
        bulge, reserve = cargo["physical_bulge_faces_mm"], cargo["uncertainty_reserve_faces_mm"]
        size = [length + bulge[2*i] + bulge[2*i+1] + reserve[2*i] + reserve[2*i+1] + gap[i]
                for i, length in enumerate(cargo["nominal_mm"])]
        items.append({
            "cargo_type_id": cargo["cargo_type_id"], "lot": cargo["lot"],
            "uids": uids, "size_mm": size, "weight_kg": cargo["gross_mass_kg"],
            "maximum_weight_above_kg": cargo["max_weight_above_kg"], "rotation": "XYZ",
            "copies": len(uids), "copies_min": len(uids) if objective == "Knapsack" else None,
        })
    require(sum(item["copies"] for item in items) == len(job["cargo_units"]), "Required UID mapping incomplete")
    return {
        "job_file_sha256": JOB_SHA, "objective": objective,
        "bin_size_mm": bin_size, "bin_copies": 1, "bin_payload_kg": job["container"]["payload_kg"],
        "items": items, "static_stability": True, "time_limit_s": NATIVE_LIMIT_S,
    }


def run_native(options, identity, record):
    from packingsolver import _packingsolver
    import packingsolver.box as psb

    require(Path(_packingsolver.__file__).resolve() == Path(identity["native_binary"]),
            "Import resolved to an unverified native binary")
    record["native_imported"] = True
    builder = psb.InstanceBuilder()
    builder.set_objective(getattr(psb.Objective, options["objective"]))
    builder.set_static_stability(options["static_stability"])
    bin_id = builder.add_bin_type(*options["bin_size_mm"], copies=options["bin_copies"],
                                  maximum_weight=float(options["bin_payload_kg"]))
    item_ids = []
    for item in options["items"]:
        kwargs = {"copies_min": item["copies_min"]} if item["copies_min"] is not None else {}
        if "profit" in item:
            kwargs["profit"] = float(item["profit"])
        item_ids.append(builder.add_item_type(
            *item["size_mm"], copies=item["copies"],
            rotations=[psb.Rotation.XYZ], weight=float(item["weight_kg"]),
            maximum_weight_above=float(item["maximum_weight_above_kg"]), **kwargs))
    instance = builder.build()
    native_bin = instance.bin_type(bin_id)
    record["built_bin"] = {
        "id": bin_id, "size_mm": [native_bin.x, native_bin.y, native_bin.z],
        "copies": native_bin.copies, "payload_kg": native_bin.maximum_weight,
    }
    require(record["built_bin"]["size_mm"] == options["bin_size_mm"]
            and native_bin.copies == options["bin_copies"]
            and Decimal(str(native_bin.maximum_weight)) == Decimal(options["bin_payload_kg"]),
            "Built native bin differs from requested dimensions, count or kg payload")
    record["built_items"] = []
    for item_id, item in zip(item_ids, options["items"], strict=True):
        native = instance.item_type(item_id)
        record["built_items"].append({
            "item_type_id": item_id, "cargo_type_id": item["cargo_type_id"], "lot": item["lot"],
            "size_mm": [native.x, native.y, native.z], "copies": native.copies, "copies_min": native.copies_min,
            "weight_kg": native.weight, "maximum_weight_above_kg": native.maximum_weight_above,
            "rotations": [token for token in ("XYZ", "YXZ", "ZYX", "YZX", "XZY", "ZXY")
                          if native.can_rotate(getattr(psb.Rotation, token))],
        })
        if "profit" in item:
            require(native.profit == item["profit"], "Built native item differs from requested priority score")
            record["built_items"][-1]["profit"] = native.profit
        require(record["built_items"][-1]["size_mm"] == item["size_mm"]
                and native.copies == item["copies"]
                and (item["copies_min"] is None or native.copies_min == item["copies_min"])
                and Decimal(str(native.weight)) == Decimal(item["weight_kg"])
                and Decimal(str(native.maximum_weight_above)) == Decimal(item["maximum_weight_above_kg"])
                and record["built_items"][-1]["rotations"] == ["XYZ"],
                "Built native item differs from requested constraint values")
    parameters = psb.OptimizeParameters()
    parameters.time_limit = options["time_limit_s"]
    parameters.verbosity_level = 0
    parameters.messages_to_stdout = False
    if "solution_pool_size" in options:
        parameters.maximum_size_of_the_solution_pool = options["solution_pool_size"]
    record["native_called"] = True
    record["started_at"] = timestamp()
    start = time.perf_counter()
    result = psb.optimize(instance, parameters)
    record["optimization_wall_s"] = time.perf_counter() - start
    record["ended_at"] = timestamp()
    record["native_time_s"] = result.time
    record["solution_label"] = result.solution_label
    record["proven_optimal"] = result.is_proven_optimal()
    record["native_result"] = result.to_json()
    solution = result.solution
    record["native_feasible"] = solution.feasible()
    record["native_stable"] = solution.stable()
    record["native_maximum_weight_above_feasible"] = solution.maximum_weight_above_feasible()
    record["native_solution_item_weight_kg"] = solution.item_weight()
    certificate = io.StringIO()
    solution.write(certificate)
    record["certificate_csv"] = certificate.getvalue()
    if "solution_pool_size" in options:
        record["solution_pool"] = []
        for item in result.solutions[:options["solution_pool_size"]]:
            saved = io.StringIO()
            item.write(saved)
            record["solution_pool"].append({"certificate_csv": saved.getvalue(), "summary": item.to_json()})


def native_process(wheel, objective):
    record = {}
    try:
        identity = artifact(wheel)
        options = solver_input(job_input(), objective)
        record.update(artifact=identity, requested_input=options)
        run_native(options, identity, record)
        code = 0
    except Exception as exc:
        record["error"] = {"type": type(exc).__name__, "message": str(exc)}
        code = 1
    print(json_text(record), end="")
    return code


def normalize(job, raw, run_id):
    sys.path.insert(0, str(REFERENCE / "qa"))
    import check_handoff as checker

    policy = job["policy"]
    types = {cargo["cargo_type_id"]: cargo for cargo in job["cargo_types"]}
    units = {unit["uid"]: unit for unit in job["cargo_units"]}
    mapped = {row["item_type_id"]: row for row in raw["built_items"]}
    available = {key: iter(sorted(unit["uid"] for unit in units.values()
                                  if unit["cargo_type_id"] == row["cargo_type_id"]))
                 for key, row in mapped.items()}
    placements = []
    bin_row = None
    for row in csv.DictReader(io.StringIO(raw["certificate_csv"])):
        if row["TYPE"] == "BIN":
            require(bin_row is None and int(row["COPIES"]) == 1 and int(row["BIN"]) == 0
                    and int(row["ID"]) == raw["built_bin"]["id"], "Expected one certificate bin")
            require([int(row["L" + axis]) for axis in "XYZ"] == raw["built_bin"]["size_mm"],
                    "Certificate bin dimensions differ from built bin")
            bin_row = row
            continue
        require(row["TYPE"] == "ITEM" and bin_row is not None and int(row["BIN"]) == 0
                and int(row["COPIES"]) == 1, "Unexpected certificate row")
        type_id = int(row["ID"])
        uid = next(available[type_id], None)
        require(uid is not None, "More native copies than available UIDs for type")
        require(row["ROTATION"] == "XYZ", "Unexpected rotation in the upright fixture")
        cargo = types[units[uid]["cargo_type_id"]]
        reserve = cargo["uncertainty_reserve_faces_mm"]
        clearance = policy["container_clearance_faces_mm"]
        gap = policy["inter_item_gap_world_mm"]
        placements.append({
            "uid": uid,
            "body_origin_mm": [int(row[axis]) + clearance[2*i] + reserve[2*i]
                               for i, axis in enumerate("XYZ")],
            "body_size_mm": [int(row["L" + axis]) - reserve[2*i] - reserve[2*i+1] - gap[i]
                             for i, axis in enumerate("XYZ")],
            "orientation": row["ROTATION"],
        })
    ident = {key: job[key] for key in ("job_id", "job_revision", "job_hash")}
    placed = {row["uid"] for row in placements}
    plan = {
        "kind": "Plan", "schema_version": "0.2.0", "source": dict(ident, run_id=run_id),
        "validation_policy_version": policy["policy_version"],
        "placements": sorted(placements, key=lambda row: row["uid"]),
        "unplaced": [{"uid": uid, "reason_code": "UNKNOWN"} for uid in sorted(units.keys() - placed)],
        "evidence_kind": "SOLVER_OUTPUT",
        "disclosure": ["SYNTHETIC_JOB", "OPERATIONAL_SAFETY_NOT_CERTIFIED", "UNVERIFIED_LOADING_PATH"],
    }
    checks = checker.computed_check_report(job, plan)
    plan["plan_validation"] = checker.reduce_plan_validation(job, checks)
    goal_passes = checks["GOAL01"]["status"] == "PASS"
    if job["goal"]["mode"] == "BEST_FEASIBLE_PARTIAL":
        plan["goal_result"] = "REQUIRED_PLACED_PARTIAL" if goal_passes else "REQUIRED_UNITS_MISSING"
    else:
        plan["goal_result"] = "ALL_TARGET_UNITS_PLACED" if goal_passes else "TARGET_UNITS_MISSING"
    plan["checks"] = [{key: value for key, value in row.items() if key != "per_uid"} for row in checks.values()]
    next(row for row in plan["checks"] if row["id"] == "S02")["evidence"] = (
        "See s02_per_uid in this probe artifact, from frozen Job and normalized BODY contact graph."
    )
    plan["plan_hash"] = checker.digest(plan, "Plan")
    mass = sum((Decimal(types[units[uid]["cargo_type_id"]]["gross_mass_kg"]) for uid in placed), Decimal(0))
    stacked = sorted(row["uid"] for row in placements if row["body_origin_mm"][2] > 0)
    is_complete = plan["plan_validation"] == "VALIDATED_DECLARED_CHECKS" and bool(stacked) and mass == Decimal("54.000")
    solve_state = "COMPLETED"
    if raw["native_time_s"] >= NATIVE_LIMIT_S and not raw["proven_optimal"]:
        solve_state = "TIMEOUT"
    return {
        "run": {
            "kind": "RunRecord", "schema_version": "0.2.0", "run_id": run_id, "job_ref": ident,
            "run_state": solve_state, "evidence_kind": "RUNTIME_EXECUTION",
            "solver": {"name": "packingsolver-box", "version": raw["artifact"]["version"],
                       "artifact_sha256": WHEEL_SHA, "source_commit": SOURCE_COMMIT},
            "options": {"time_budget_s": NATIVE_LIMIT_S, "seed": None},
            "started_at": raw["started_at"], "ended_at": raw["ended_at"],
        },
        "plan": plan,
        "s02_per_uid": checks["S02"]["per_uid"],
        "placed_inventory": [
            {"uid": uid, "cargo_type_id": units[uid]["cargo_type_id"],
             "lot": types[units[uid]["cargo_type_id"]]["lot"],
             "gross_mass_kg": types[units[uid]["cargo_type_id"]]["gross_mass_kg"]}
            for uid in sorted(placed)
        ],
        "placed_gross_mass_kg": format(mass, ".3f"),
        "stacked_uids": stacked,
        "probe_candidate_passed": is_complete,
    }


def run_probe(wheel, objective):
    require(sys.flags.optimize == 0, "Fixture reference checker requires Python assertions")
    job = job_input()
    raw_attempts = json.loads(RAW_PATH.read_bytes())["attempts"] if RAW_PATH.exists() else []
    candidate_attempts = json.loads(CANDIDATE_PATH.read_bytes())["attempts"] if CANDIDATE_PATH.exists() else []
    require(len(raw_attempts) == len(candidate_attempts), "Prior evidence length mismatch")
    require(len(raw_attempts) < MAX_ATTEMPTS, "Attempt limit reached")
    require(not any(row.get("probe_candidate_passed") for row in candidate_attempts), "A prior attempt passed")
    argv = [sys.executable, "-B", str(Path(__file__).resolve()), "--wheel", str(wheel),
            "--objective", objective, "--native-child"]
    run_id = "M1-NATIVE-STACK-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    raw = {"run_id": run_id, "command": argv, "outer_deadline_s": PROCESS_LIMIT_S}
    try:
        process = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", timeout=PROCESS_LIMIT_S, check=False)
        raw.update(returncode=process.returncode, stderr=process.stderr)
        try:
            raw.update(json.loads(process.stdout))
        except (TypeError, ValueError):
            raw["unparsed_stdout"] = process.stdout
    except subprocess.TimeoutExpired as exc:
        raw.update(outer_timeout=True, partial_stdout=decode(exc.stdout), stderr=decode(exc.stderr))
    raw["outer_wall_s"] = time.perf_counter() - start
    raw_attempts.append(raw)
    RAW_PATH.write_text(json_text({"attempts": raw_attempts}), encoding="utf-8")
    candidate = {"run_id": run_id}
    if raw.get("returncode") == 0:
        try:
            candidate.update(normalize(job, raw, run_id))
        except Exception as exc:
            candidate["normalization_error"] = {"type": type(exc).__name__, "message": str(exc)}
    else:
        candidate["normalization_status"] = "NOT_RUN"
    candidate_attempts.append(candidate)
    CANDIDATE_PATH.write_text(json_text({"attempts": candidate_attempts}), encoding="utf-8")
    with LOG_PATH.open("a", encoding="utf-8") as log:
        log.write(json_text({"run_id": run_id, "command": argv, "native_called": raw.get("native_called"),
                             "outer_wall_s": raw["outer_wall_s"], "returncode": raw.get("returncode"),
                             "candidate_passed": bool(candidate.get("probe_candidate_passed")),
                             "error": raw.get("error") or candidate.get("normalization_error"),
                             "native_output_sha256": sha(RAW_PATH.read_bytes()),
                             "normalized_candidate_sha256": sha(CANDIDATE_PATH.read_bytes())}))
    print(json_text({"run_id": run_id, "evidence": str(EVIDENCE),
                     "candidate_passed": bool(candidate.get("probe_candidate_passed"))}), end="")
    return 0 if candidate.get("probe_candidate_passed") else 1


def decode(value):
    return value.decode("utf-8", errors="replace") if value else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--objective", choices=("Knapsack", "Feasibility", "BinPacking"), default="Knapsack")
    parser.add_argument("--native-child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    wheel = args.wheel.resolve()
    if args.native_child:
        return native_process(wheel, args.objective)
    return run_probe(wheel, args.objective)


if __name__ == "__main__":
    raise SystemExit(main())
