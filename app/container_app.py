"""Local solver and snapshot interface for one dry container and upright cartons."""
import argparse
import copy
import hashlib
import json
import re
import subprocess
import sys
import time
import uuid
import webbrowser
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from math import prod
from pathlib import Path

import cargo_manifest
import cargo_csv
import cargo_xlsx
import row_margin
import plan_xlsx
from active_job import ActiveJobs, InputConflict, MANAGED_ID, identity as job_identity
from solve_lifecycle import SolveConflict, SolveRegistry, WORKER_LIMIT_S, canceled_outcome


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "probes"))
import m1_native_probe as native
sys.path.insert(0, str(native.REFERENCE / "qa"))
import check_handoff as checks

RUNTIME = ROOT / ".cvf/runtime/m1-native"
STORE = ROOT / "app/local-runs"
VIEWER = ROOT / "preview/viewer.html"
FIXTURE = native.job_input()


# General-purpose dry containers, minimum dimensions per ISO 668:2020 Table 3.
ISO_SOURCE = "ISO 668:2020, Table 3"
PRESETS = {
    code: {"designation": designation, "interior_mm": [length, 2330, height],
           "door_mm": [2286, door_height], "source": ISO_SOURCE}
    for code, designation, length, height, door_height in (
        ("20DC", "1CC", 5867, 2350, 2261),
        ("40DC", "1AA", 11998, 2350, 2261),
        ("40HC", "1AAA", 11998, 2655, 2566),
        ("45HC", "1EEE", 13542, 2655, 2566),
    )
}


def validate_payload(payload):
    if not isinstance(payload, str) or not re.fullmatch(r"(?:0|[1-9][0-9]{0,5})\.[0-9]{3}", payload) or Decimal(payload) <= 0:
        raise ValueError("Tải cho phép phải là số kg dương với ba chữ số thập phân.")


def preset_job(code, payload, cargo=None, goal_mode="CAN_ALL_FIT"):
    if not isinstance(code, str) or code not in PRESETS:
        raise ValueError("Loại container chưa được hỗ trợ.")
    validate_payload(payload)
    if goal_mode not in ("CAN_ALL_FIT", "BEST_FEASIBLE_PARTIAL"):
        raise ValueError("Mục tiêu xếp hàng chưa được hỗ trợ.")
    if goal_mode == "BEST_FEASIBLE_PARTIAL" and cargo is None:
        raise ValueError("Chế độ xếp một phần cần danh sách kiện tự nhập.")
    preset = PRESETS[code]
    length, width, height = preset["interior_mm"]
    door_width, door_height = preset["door_mm"]
    margin = (width - door_width) // 2
    job = copy.deepcopy(FIXTURE)
    job["job_id"] = f"ISO-{code}-DEMO-{payload}"
    job["job_revision"] = FIXTURE["job_revision"] + 1
    job["container"] = {
        "kind": "DRY", "container_id": code, "interior_mm": [length, width, height],
        "door_aperture_mm": {"y_min_mm": margin, "y_max_mm": margin + door_width,
                             "z_min_mm": 0, "z_max_mm": door_height},
        "payload_kg": payload, "verified_for_real_unit": False,
        "source": {"kind": "DOCUMENTED", "revision": "ISO-668-2020",
                   "reference": f"{ISO_SOURCE}, {preset['designation']}. Minimum interior and opening. "
                                "Door modeled centered at floor level. Payload declared by operator."},
    }
    if cargo is not None:
        cargo_manifest.set_inventory(job, cargo, goal_mode)
    job["job_hash"] = checks.digest(job, "Job")
    return job


def no_plan(job, reason, status, **details):
    return {"ok": False, "status": status, "job_id": job["job_id"], "job_revision": job["job_revision"],
            "job_hash": job["job_hash"], "reason": reason, "outside": job["goal"]["target_uids"], **details}


def cargo_disclosure(job):
    labels = ["OPERATOR_DECLARED_CARGO", "OPERATIONAL_SAFETY_NOT_CERTIFIED", "UNVERIFIED_LOADING_PATH"]
    observed_sources = {cargo["measurement_source"]["kind"] for cargo in job["cargo_types"]
                        if cargo["profile_revision"].startswith("OBSERVED-MAX-")}
    if "SYNTHETIC" in observed_sources:
        labels.append("SYNTHETIC_OBSERVATION_PROFILE")
    if "MEASURED" in observed_sources:
        labels.append("RECORDED_MEASUREMENT_PROFILE")
    return labels


def select_partial(job, raw, run_id):
    """Compare only the distinct native certificates actually made available."""
    types = {cargo["cargo_type_id"]: cargo for cargo in job["cargo_types"]}
    volumes = {unit["uid"]: prod(types[unit["cargo_type_id"]]["nominal_mm"]) for unit in job["cargo_units"]}
    best_score = (-1, 0)
    best = None
    seen = set()
    observations = []
    native_best = {"certificate_csv": raw["certificate_csv"], "summary": raw["native_result"]["Solution"]}
    for entry in [native_best, *raw["solution_pool"]]:
        certificate = entry["certificate_csv"]
        if certificate in seen:
            continue
        seen.add(certificate)
        observation = {"certificate": certificate, "native_summary": entry["summary"]}
        observations.append(observation)
        try:
            candidate = native.normalize(job, dict(raw, certificate_csv=certificate), run_id)
        except (AssertionError, ValueError, KeyError, TypeError) as exc:
            observation["normalization_error"] = str(exc)
            continue
        plan = candidate["plan"]
        count = len(plan["placements"])
        volume = sum(volumes[row["uid"]] for row in plan["placements"])
        observation.update(placed=count, nominal_volume_mm3=volume, validation=plan["plan_validation"],
                           checks=plan["checks"])
        if count and plan["plan_validation"] == "VALIDATED_DECLARED_CHECKS" and (count, volume) > best_score:
            best_score = count, volume
            best = candidate, {**entry, "score": (count, volume)}
    return best, observations


def search_partial(job, options, identity, run_id):
    start = time.monotonic()
    attempts = []
    selected = None
    timed_out = False
    items = options["items"]
    eligible_count = sum(item["copies"] for item in items)
    eligible_mass = sum(Decimal(item["weight_kg"]) * item["copies"] for item in items)
    try_no_stack_alternate = (eligible_mass <= Decimal(options["bin_payload_kg"])
                              and all(Decimal(item["maximum_weight_above_kg"]) == 0 for item in items))
    alternate = "OpenDimensionZ" if try_no_stack_alternate else "Knapsack"
    for objective in ("Knapsack", alternate):
        attempt_options = options
        if attempts:
            if selected and (objective == "Knapsack" or selected["score"][0] == eligible_count):
                break
            remaining = int(options["time_limit_s"] - (time.monotonic() - start))
            if remaining < 1:
                break
            if objective == "Knapsack":
                attempt_options = cargo_manifest.required_retry_options(options, remaining)
                if attempt_options is None:
                    break
            else:
                # The existing all-offered alternate keeps the independent fixed Z check.
                attempt_options = dict(options, objective=objective, time_limit_s=remaining, items=[
                    {k: v for k, v in item.items() if k != "profit"} | {"copies_min": None} for item in items
                ])
                attempt_options.pop("priority")
        raw = {"artifact": identity}
        native.run_native(attempt_options, identity, raw)
        if raw["native_result"].get("KnapsackBound") == float("inf"):
            raw["native_result"]["KnapsackBound"] = "+Infinity"
        timed_out |= raw["native_time_s"] >= attempt_options["time_limit_s"] and not raw["proven_optimal"]
        best, observed = select_partial(job, raw, run_id)
        attempts.append({"options": attempt_options, "started_at": raw["started_at"], "ended_at": raw["ended_at"],
                         "seconds": raw["native_time_s"], "native_result": raw["native_result"],
                         "observed_candidates": observed})
        if best:
            candidate, entry = best
            if selected is None or entry["score"] > selected["score"]:
                selected = {"candidate": candidate, "score": entry["score"], "attempt": len(attempts),
                            "options": attempt_options, "certificate_csv": entry["certificate_csv"],
                            "native_result": dict(raw["native_result"], Solution=entry["summary"])}
    return selected, attempts, "TIMEOUT" if timed_out else "COMPLETED"


def partial_response(job, rows, options, identity, run_id, omission_reasons):
    selected, attempts, run_state = search_partial(job, options, identity, run_id)
    if selected is None:
        reason = "Đã hết thời gian tìm kiếm." if run_state == "TIMEOUT" else "Bộ giải đã dừng."
        return no_plan(job, reason + " Chưa tìm được phương án xếp một phần đã qua kiểm tra.",
                       "TIMEOUT" if run_state == "TIMEOUT" else "NO_VALIDATED_PLAN",
                       run_id=run_id, run_state=run_state, search_attempts=attempts, outside_reasons=omission_reasons)
    candidate = selected["candidate"]
    candidate["run"].update(started_at=attempts[0]["started_at"], ended_at=attempts[-1]["ended_at"],
                            run_state=run_state)
    plan = candidate["plan"]
    if (plan["source"]["job_hash"] != job["job_hash"]
            or len(plan["checks"]) != len(job["policy"]["required_checks"])):
        raise ValueError("Kết quả thiếu nguồn hoặc thiếu phép kiểm.")
    for unit in plan["unplaced"]:
        unit["reason_code"] = omission_reasons.get(unit["uid"], unit["reason_code"])
    plan["disclosure"] = cargo_disclosure(job)
    plan["plan_hash"] = checks.digest(plan, "Plan")
    return {"ok": True, "run_state": run_state, "target_units": len(job["cargo_units"]),
            "mass_kg": candidate["placed_gross_mass_kg"],
            "bundle": {"format": "packing-m1", "job": job, "run": candidate["run"], "plan": plan,
                       "cargo_rows": rows, "s02_per_uid": candidate["s02_per_uid"], "search_attempts": attempts,
                       "selected_search_attempt": selected["attempt"], "solver_options": selected["options"],
                       "native_certificate": selected["certificate_csv"], "native_result": selected["native_result"]}}


def compatible_job_rows(job):
    if not isinstance(job, dict) or job.get("kind") != "Job":
        raise ValueError("Chọn tệp Job hợp lệ.")
    payload = job["container"]["payload_kg"]
    validate_payload(payload)
    code = job["container"]["container_id"]
    rows = None
    goal_mode = job["goal"]["mode"]
    job_id = job["job_id"]
    if not isinstance(job_id, str):
        raise ValueError("ID của Job không hợp lệ.")
    managed = bool(MANAGED_ID.fullmatch(job_id))
    if code in PRESETS:
        if job_id.startswith("CARGO-") or (managed and job["policy"]["synthetic_fixture"] is False):
            rows = cargo_manifest.rows_from_job(job)
        original = preset_job(code, payload, rows, goal_mode)
    else:
        original = copy.deepcopy(FIXTURE)
        if payload != FIXTURE["container"]["payload_kg"]:
            if Decimal(payload) >= 54:
                raise ValueError("Chỉ hỗ trợ Job mẫu hoặc loại container ISO đã chọn.")
            original["container"]["payload_kg"] = payload
            original["job_revision"] += 1
            original["job_hash"] = checks.digest(original, "Job")
    if managed:
        revision = job["job_revision"]
        if type(revision) is not int or revision < 2:
            raise ValueError("Revision của Job đang dùng không hợp lệ.")
        original.update(job_id=job_id, job_revision=revision)
    if canonical(original) != canonical(job):
        raise ValueError("Dữ liệu Job hoặc mã kiểm tra không khớp cấu hình đã chọn.")
    return rows


def run_job(job, run_id=None):
    rows = compatible_job_rows(job)
    code = job["container"]["container_id"]
    payload = job["container"]["payload_kg"]
    partial = job["goal"]["mode"] == "BEST_FEASIBLE_PARTIAL"
    types = {t["cargo_type_id"]: t for t in job["cargo_types"]}
    mass = sum(Decimal(types[u["cargo_type_id"]]["gross_mass_kg"]) for u in job["cargo_units"])
    unknown = [r for r in (rows or []) if r["max_above_kg"] is None]
    prechecks = [{"id": "S02", "status": "NOT_CHECKED"}] if unknown else []
    if not partial and mass > Decimal(payload):
        return no_plan(job, f"Tổng {mass:g} kg vượt tải cho phép {payload} kg. Chưa thể đóng đủ đơn hàng vào một container.",
                       "PAYLOAD_EXCEEDED", checks=prechecks + [{"id": "W01", "status": "FAIL"}])
    if rows and not partial:
        bounds = cargo_manifest.available_size_mm(job)
        oversized = [t for t in types.values()
                     if any(x > y for x, y in zip(cargo_manifest.envelope_size_mm(t), bounds, strict=True))]
        if oversized:
            labels = ", ".join(t["sku"] + " / " + t["lot"] for t in oversized)
            return no_plan(job, f"Kiện vượt kích thước lọt lòng ở hướng XYZ: {labels}.",
                           "ITEM_OUT_OF_BOUNDS", checks=prechecks + [{"id": "G02", "status": "FAIL"}])
    if unknown:
        labels = ", ".join(r["sku"] + " / " + r["lot"] for r in unknown)
        return no_plan(job, "Chưa đủ dữ liệu về tải được đặt lên kiện: " + labels
                       + ". Nhập 0 nếu cấm đặt hàng lên trên, hoặc nhập tải cho phép.",
                       "INCOMPLETE", checks=prechecks)
    excluded = cargo_manifest.partial_exclusions(job) if partial else {}
    omission_reasons = {u["uid"]: excluded[u["cargo_type_id"]] for u in job["cargo_units"]
                        if u["cargo_type_id"] in excluded}
    if partial:
        required = [u for u in job["cargo_units"] if u["required"]]
        impossible = [u["uid"] for u in required if u["uid"] in omission_reasons]
        required_mass = sum(Decimal(types[u["cargo_type_id"]]["gross_mass_kg"]) for u in required)
        if impossible or required_mass > Decimal(payload):
            return no_plan(job, "Không thể xếp đủ kiện bắt buộc trong giới hạn kích thước và tải đã khai báo.",
                           "REQUIRED_CARGO_INFEASIBLE", outside=impossible, outside_reasons=omission_reasons)
    if partial and len(omission_reasons) == len(job["cargo_units"]):
        return no_plan(job, "Không có kiện nào nằm trong giới hạn kích thước và tải cho phép của container.",
                       "NO_VALIDATED_PLAN", outside_reasons=omission_reasons)
    identity = native.artifact(RUNTIME / "wheelhouse" / native.WHEEL)
    if rows:
        options = cargo_manifest.solver_input(job, native.NATIVE_LIMIT_S, excluded)
    else:
        options = native.solver_input(job, "BinPacking" if code in PRESETS else "Knapsack")
    if code in PRESETS:
        if not rows:
            options.pop("job_file_sha256")
            options["inventory_template_sha256"] = native.JOB_SHA
        options["canonical_job_sha256"] = hashlib.sha256(canonical(job)).hexdigest()
    started = time.monotonic()
    run_id = run_id or "PACK-" + uuid.uuid4().hex
    if partial:
        return partial_response(job, rows, options, identity, run_id, omission_reasons)
    attempts = []
    objectives = [options["objective"]]
    if rows:
        no_load_above = all(Decimal(r["max_above_kg"]) == 0 for r in rows)
        objectives.append("OpenDimensionZ" if no_load_above else "Knapsack")
    for objective in objectives:
        if attempts:
            remaining = int(native.NATIVE_LIMIT_S - (time.monotonic() - started))
            if remaining < 1:
                break
            options = dict(options, objective=objective, time_limit_s=remaining)
        raw = {"artifact": identity}
        native.run_native(options, identity, raw)
        # The unused knapsack bound can be infinite in native BinPacking output.
        if raw["native_result"].get("KnapsackBound") == float("inf"):
            raw["native_result"]["KnapsackBound"] = "+Infinity"
        candidate = native.normalize(job, raw, run_id)
        if rows:
            attempts.append({"options": options, "started_at": raw["started_at"], "ended_at": raw["ended_at"],
                             "seconds": raw["native_time_s"], "native_result": raw["native_result"],
                             "certificate": raw["certificate_csv"], "placed": len(candidate["plan"]["placements"])})
        if candidate["plan"]["placements"]:
            break
    if attempts:
        candidate["run"]["started_at"] = attempts[0]["started_at"]
        candidate["run"]["run_state"] = "TIMEOUT" if raw["native_time_s"] >= options["time_limit_s"] and not raw["proven_optimal"] else "COMPLETED"
    plan = candidate["plan"]
    if rows:
        plan["disclosure"] = cargo_disclosure(job)
        plan["plan_hash"] = checks.digest(plan, "Plan")
    if plan["source"]["job_hash"] != job["job_hash"] or len(plan["checks"]) != len(job["policy"]["required_checks"]):
        raise ValueError("Kết quả thiếu nguồn hoặc thiếu phép kiểm.")
    if plan["plan_validation"] != "VALIDATED_DECLARED_CHECKS" or plan["unplaced"]:
        timed_out = candidate["run"]["run_state"] == "TIMEOUT"
        reason = "Đã hết thời gian tìm kiếm." if timed_out else "Bộ giải đã dừng."
        return no_plan(job, reason + " Chưa tìm được phương án đóng đủ đạt kiểm tra.",
                       "TIMEOUT" if timed_out else "NO_VALIDATED_PLAN",
                       outside=[u["uid"] for u in plan["unplaced"]], checks=plan["checks"],
                       run=candidate["run"], rejected_plan=plan, solver_options=options, search_attempts=attempts,
                       s02_per_uid=candidate["s02_per_uid"], native_certificate=raw["certificate_csv"],
                       native_result=raw["native_result"])
    return {"ok": True, "run_state": candidate["run"]["run_state"], "target_units": len(job["cargo_units"]), "mass_kg": candidate["placed_gross_mass_kg"], "bundle": {**({"cargo_rows": rows, "search_attempts": attempts} if rows else {}), "format": "packing-m1", "job": job, "run": candidate["run"], "plan": plan, "s02_per_uid": candidate["s02_per_uid"], "solver_options": options, "native_certificate": raw["certificate_csv"], "native_result": raw["native_result"]}}


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Trường JSON bị trùng: " + key)
        result[key] = value
    return result


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def job_from_payload(obj):
    if not isinstance(obj, dict):
        raise ValueError("Yêu cầu tính phương án không hợp lệ.")
    if "preset" in obj:
        if set(obj) - {"cargo", "goal_mode"} != {"preset", "payload"}:
            raise ValueError("Chọn loại container và nhập tải cho phép.")
        if "cargo" in obj and not isinstance(obj["cargo"], list):
            raise ValueError("Cần nhập danh sách kiện hợp lệ.")
        return preset_job(obj["preset"], obj["payload"], obj.get("cargo"), obj.get("goal_mode", "CAN_ALL_FIT"))
    job = json.loads(obj["jobText"], object_pairs_hook=unique_fields) if "jobText" in obj else obj["job"]
    if not isinstance(job, dict):
        raise ValueError("Chọn tệp Job hợp lệ.")
    override = obj.get("payload")
    if override is not None:
        if canonical(job) != canonical(FIXTURE):
            raise ValueError("Chỉ sửa tải trực tiếp trên Job mẫu.")
        job = copy.deepcopy(job)
        job["container"]["payload_kg"] = override
        job["job_revision"] += 1
        job["job_hash"] = checks.digest(job, "Job")
    return job


def active_jobs():
    return ActiveJobs(STORE / "inputs", FIXTURE, canonical, compatible_job_rows)


def active_response(job):
    return {"job": job, "expected": job_identity(job), "rows": compatible_job_rows(job)}


def snapshot(bundle):
    return STORE / (hashlib.sha256(canonical(bundle)).hexdigest() + ".json")


def execute_solve(registry, ticket, job):
    process = registry.start(ticket, Path(__file__).resolve())
    if process is None:
        return canceled_outcome(ticket), 200
    try:
        try:
            output, _ = process.communicate(input=canonical(job), timeout=WORKER_LIMIT_S)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            reason = "Quá thời gian chạy bộ giải. Chưa có phương án được kiểm tra."
            return no_plan(job, reason, "TIMEOUT", run_state="TIMEOUT", error=reason), 408
    finally:
        if process.poll() is None:
            process.kill()
            process.communicate()
        registry.worker_finished(ticket)
    if process.returncode:
        raise ValueError("Lỗi bộ giải hoặc môi trường cục bộ.")
    result = json.loads(output)
    if "error" in result:
        raise ValueError(result["error"])
    state = result.get("run_state") or result.get("run", {}).get("run_state") or "COMPLETED"
    result["run_state"] = state
    return result, 200


def validate_published_result(ticket, job, result):
    if not result["ok"]:
        return
    bundle = result["bundle"]
    run, plan = bundle["run"], bundle["plan"]
    if (run["run_state"] != result["run_state"] or canonical(bundle["job"]) != canonical(job)):
        raise ValueError("Kết quả không khớp lần chạy và Job đang tính.")
    validate_result_snapshot(job, run, plan, ticket.run_id)


def validate_result_snapshot(job, run, plan, run_id):
    job_ref = {key: job[key] for key in ("job_id", "job_revision", "job_hash")}
    if (run["run_id"] != run_id or run["job_ref"] != job_ref
            or run["run_state"] not in ("COMPLETED", "TIMEOUT")
            or plan["source"] != dict(job_ref, run_id=run_id)):
        raise ValueError("Kết quả không khớp lần chạy và Job đang tính.")
    if (plan["evidence_kind"] != "SOLVER_OUTPUT" or plan["plan_hash"] != checks.digest(plan, "Plan")
            or plan["plan_validation"] != "VALIDATED_DECLARED_CHECKS"
            or plan["validation_policy_version"] != job["policy"]["policy_version"]
            or not plan["placements"]):
        raise ValueError("Phương án không có đủ dữ liệu đã xác minh.")
    required = checks.required_check_ids(job)
    saved = {row["id"]: row for row in plan["checks"] if row["required"]}
    derived = checks.computed_check_report(job, plan)
    expected_goal = ("REQUIRED_PLACED_PARTIAL" if job["goal"]["mode"] == "BEST_FEASIBLE_PARTIAL"
                     else "ALL_TARGET_UNITS_PLACED")
    if (len({row["id"] for row in plan["checks"]}) != len(plan["checks"])
            or plan["goal_result"] != expected_goal or derived["GOAL01"]["status"] != "PASS"
            or saved.keys() != required
            or any(saved[key]["status"] != "PASS" or derived[key]["status"] != "PASS" for key in required)):
        raise ValueError("Phương án chưa đạt mục tiêu hoặc còn phép kiểm bắt buộc chưa đạt.")


def publish_solve(ticket, job, result):
    if result["ok"]:
        bundle = result.pop("bundle")
        STORE.mkdir(parents=True, exist_ok=True)
        path = snapshot(bundle)
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(canonical(bundle))
        tmp.replace(path)
        result["view"] = "/view/" + path.stem
        result["units"] = len(bundle["plan"]["placements"])
    elif "job_hash" in result or result["run_state"] in ("CANCELED", "ERROR"):
        STORE.mkdir(parents=True, exist_ok=True)
        path = STORE / ("failure-" + uuid.uuid4().hex + ".json")
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(canonical({
            "job": job, "outcome": {**result, **ticket.status(), "run_state": result["run_state"]}
        }))
        tmp.replace(path)


class Handler(BaseHTTPRequestHandler):
    solves = SolveRegistry()

    def send(self, data, mime="application/json", status=200, filename=None):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def parse_request(self):
        if not super().parse_request():
            return False
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            self.send_error(403)
            return False
        return True

    def do_GET(self):
        if self.path == "/":
            self.send(Path(__file__).with_name("index.html").read_bytes(), "text/html")
        elif self.path == "/cargo/template.xlsx":
            self.send(Path(__file__).with_name("mau-danh-sach-kien.xlsx").read_bytes(),
                      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                      filename="mau-danh-sach-kien.xlsx")
        elif self.path == "/cargo/template.csv":
            self.send(cargo_csv.TEMPLATE, "text/csv", filename="mau-danh-sach-kien.csv")
        elif self.path == "/presets":
            self.send(PRESETS)
        elif self.path == "/job":
            self.send(FIXTURE)
        elif self.path == "/job/active":
            try:
                self.send(active_response(active_jobs().current()))
            except (OSError, KeyError, TypeError, ValueError, RecursionError):
                self.send({"error": "Không đọc được Job đang dùng. Hãy giữ lại thư mục dữ liệu để kiểm tra."}, status=409)
        elif re.fullmatch(r"/(?:view|snapshot|plan-xlsx)/[0-9a-f]{64}", self.path):
            path = STORE / (self.path.split("/")[-1] + ".json")
            if not path.is_file():
                return self.send({"error": "Không tìm thấy lần chạy."}, status=404)
            try:
                bundle = json.loads(path.read_bytes(), object_pairs_hook=unique_fields)
                if snapshot(bundle) != path:
                    raise ValueError("hash mismatch")
            except (OSError, ValueError, RecursionError):
                return self.send({"error": "Stored snapshot integrity check failed."}, status=409)
            if self.path.startswith("/snapshot/"):
                return self.send(canonical(bundle))
            projection = row_margin.build_projection(bundle.get("job"), bundle.get("run"), bundle.get("plan"), checks.digest)
            if self.path.startswith("/plan-xlsx/"):
                try:
                    job, run, plan = (bundle[key] for key in ("job", "run", "plan"))
                    if job["job_hash"] != checks.digest(job, "Job"):
                        raise ValueError("Job hash mismatch")
                    validate_result_snapshot(job, run, plan, run["run_id"])
                    workbook = plan_xlsx.export_plan(bundle, projection)
                except (KeyError, TypeError, ValueError, ArithmeticError, AssertionError):
                    return self.send({"error": "Không thể tạo báo cáo Excel từ phương án đã lưu này."}, status=409)
                return self.send(workbook, plan_xlsx.MIME, filename=f"phuong-an-{path.stem[:16]}.xlsx")
            page = VIEWER.read_text(encoding="utf-8")
            margin_marker = '<script id="row-margin-data" type="application/json">'
            page = page.replace(margin_marker + "{}</script>",
                                margin_marker + canonical(projection).decode().replace("<", "\\u003c") + "</script>", 1)
            marker = '<script id="source" type="application/json">'
            start = page.index(marker) + len(marker)
            end = page.index("</script>", start)
            page = page[:start] + canonical(bundle).decode().replace("<", "\\u003c") + page[end:]
            self.send(page.encode(), "text/html")
        else:
            self.send({}, status=404)

    def do_POST(self):
        if self.headers.get("Origin") != "http://127.0.0.1:" + str(self.server.server_port):
            return self.send({}, status=403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            limit = 2000000 if self.path in ("/reopen", "/cargo/import-xlsx") else 200000
            if self.path == "/cancel":
                limit = 1024
            if not 0 < size <= limit:
                raise ValueError("Tệp vượt giới hạn.")
            data = self.rfile.read(size)
            if self.path == "/cargo/import-xlsx":
                return self.send({"rows": cargo_xlsx.read_manifest(data)})
            if self.path == "/cargo/import-csv":
                return self.send({"rows": cargo_csv.read_manifest(data)})
            if self.path == "/job/inspect":
                try:
                    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique_fields)
                    rows = compatible_job_rows(obj)
                except (KeyError, TypeError, AttributeError) as exc:
                    raise ValueError("Tệp Job thiếu dữ liệu hoặc có cấu hình chưa được hỗ trợ.") from exc
                active_jobs().check_import(obj)
                return self.send({"rows": rows})
            obj = json.loads(data, object_pairs_hook=unique_fields)
            if self.path == "/job/commit":
                if not isinstance(obj, dict) or set(obj) != {"expected", "candidate"}:
                    raise ValueError("Thiếu Job mới hoặc tham chiếu đến bản đang sửa.")
                candidate = obj["candidate"]
                job = job_from_payload(candidate)
                imported = bool({"job", "jobText"} & candidate.keys()) and candidate.get("payload") is None
                return self.send(active_response(active_jobs().commit(obj["expected"], job, imported=imported)))
            if self.path == "/cancel":
                if not isinstance(obj, dict) or set(obj) != {"request_id"}:
                    raise ValueError("Chọn đúng lượt tính phương án cần dừng.")
                return self.send(self.solves.cancel(obj["request_id"]))
            if self.path == "/reopen":
                if not isinstance(obj, dict):
                    raise ValueError("Tệp phương án không hợp lệ.")
                path = snapshot(obj)
                if not path.is_file() or json.loads(path.read_bytes()) != obj:
                    raise ValueError("Tệp không khớp lần chạy đã lưu trên máy.")
                return self.send({"view": "/view/" + path.stem})
            if self.path != "/solve":
                return self.send({}, status=404)
            job = job_from_payload(obj)
            if isinstance(job.get("job_id"), str) and MANAGED_ID.fullmatch(job["job_id"]):
                compatible_job_rows(job)
                active_jobs().check_import(job)
            job_ref = tuple(job_identity(job).values())
            ticket = self.solves.begin(self.headers.get("X-Solve-ID"), job_ref)
            try:
                result, status = execute_solve(self.solves, ticket, job)
                validate_published_result(ticket, job, result)
            except (AssertionError, ValueError, TypeError, KeyError, OSError, RecursionError) as exc:
                result, status = {"ok": False, "run_state": "ERROR", "error": str(exc)}, 400
            try:
                result, status = self.solves.finish(ticket, lambda value: publish_solve(ticket, job, value),
                                                     result, status)
            except (ValueError, TypeError, KeyError, OSError) as exc:
                result, status = {**ticket.status(), "ok": False, "error": str(exc)}, 400
            self.send(result, status=status)
        except SolveConflict as exc:
            self.send({"error": str(exc)}, status=409)
        except InputConflict as exc:
            self.send({"error": str(exc), "code": exc.code}, status=409)
        except (ValueError, TypeError, KeyError, OSError, RecursionError) as exc:
            self.send({"error": str(exc)}, status=400)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--run-id", help=argparse.SUPPRESS)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.worker:
        try:
            result = run_job(json.load(sys.stdin.buffer), args.run_id)
        except Exception as exc:
            result = {"error": str(exc)}
        sys.stdout.buffer.write(canonical(result))
    else:
        with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
            url = f"http://127.0.0.1:{server.server_port}/"
            print(url, flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                Handler.solves.shutdown()
