"""Compare frozen hand-written layouts with the released Windows solver using DataMock."""
import argparse
import json
from pathlib import Path
import re
import sys
import time
import uuid


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "measurement-atomic-cargo"))
sys.path.insert(0, str(ROOT / "reference/handoff-v4.3.1/qa"))
from check_handoff import computed_check_report
from check_portable import ZIP, RUNTIME, digest, extract, launch, request


def resolve_case(port, case, shared):
    cargo = [
        {**row, "lot": case["id"], "length_mm": shared["body_length_mm"],
         "height_mm": shared["body_height_mm"], "max_above_kg": shared["max_above_kg"],
         "uncertainty_reserve_faces_mm": shared["uncertainty_reserve_faces_mm"]}
        for row in case["rows"]
    ]
    payload = {"preset": shared["preset"], "payload": shared["payload_kg"], "cargo": cargo,
               "goal_mode": shared["goal_mode"]}
    started = time.monotonic()
    status, body = request(port, "/solve", json.dumps(payload).encode(),
                           {"Origin": f"http://127.0.0.1:{port}", "Content-Type": "application/json"})
    elapsed = round(time.monotonic() - started, 3)
    solved = json.loads(body)
    assert status == 200 and solved.get("ok"), solved
    path = solved["view"].replace("/view/", "/snapshot/")
    status, raw = request(port, path)
    assert status == 200 and digest(raw) == path.rsplit("/", 1)[-1]
    bundle = json.loads(raw)
    job = bundle["job"]
    plan = bundle["plan"]
    planned = {row["uid"]: row for row in plan["placements"]}
    assert planned.keys() == case["manual_body_origins_mm"].keys()
    assert solved["units"] == case["expected_placed"] and solved["mass_kg"] == case["expected_mass_kg"]
    assert job["container"]["interior_mm"][1] == shared["usable_width_mm"]
    assert job["policy"]["inter_item_gap_world_mm"][1] == shared["minimum_gap_y_mm"]
    manual_plan = dict(plan, placements=[
        {"uid": uid, "body_origin_mm": origin, "orientation": "XYZ",
         "body_size_mm": [shared["body_length_mm"], cargo[int(uid.split("-")[1])-1]["width_mm"],
                          shared["body_height_mm"]]}
        for uid, origin in case["manual_body_origins_mm"].items()
    ], unplaced=[])
    reports = [computed_check_report(job, p) for p in (manual_plan, plan)]
    for report in reports:
        assert all(report[key]["status"] == "PASS" for key in job["policy"]["required_checks"])
    status, html = request(port, solved["view"])
    assert status == 200
    projection = json.loads(re.search(rb'<script id="row-margin-data" type="application/json">(.*?)</script>',
                                      html, re.S)[1])
    row = projection["byUid"][next(iter(planned))]
    assert row["status"] == "OK" and set(row["uids"]) == set(planned), row
    assert row["residualMm"] == case["expected_margin_mm"]
    return {
        "id": case["id"], "role": case["role"], "placed": len(planned), "mass_kg": solved["mass_kg"],
        "required_checks_each_layout": len(job["policy"]["required_checks"]),
        "manual_margin_mm": case["expected_margin_mm"], "app_margin_mm": row["residualMm"],
        "app_gap_distribution_mm": [row["startSlackMm"], *row["internalExtraMm"], row["endSlackMm"]],
        "different_origins": [
            {"uid": uid, "manual_mm": origin, "solver_mm": planned[uid]["body_origin_mm"]}
            for uid, origin in case["manual_body_origins_mm"].items() if planned[uid]["body_origin_mm"] != origin
        ],
        "run_state": bundle["run"]["run_state"], "run_id": bundle["run"]["run_id"],
        "job_hash": job["job_hash"], "plan_hash": plan["plan_hash"], "snapshot_sha256": digest(raw),
        "seconds_api_solve": elapsed
    }, path, raw


def run(output):
    source = (HERE / "cases.json").read_bytes()
    cases = json.loads(source)
    archive = digest(ZIP.read_bytes())
    assert archive == cases["archive_sha256"]
    folder = RUNTIME / ("Đối chiếu M3 " + uuid.uuid4().hex[:8])
    extract(folder)
    startup, restarted = {}, {}
    with launch(folder, startup) as port:
        results = [resolve_case(port, case, cases["shared"]) for case in cases["cases"]]
    with launch(folder, restarted) as port:
        assert all(request(port, path) == (200, raw) for _, path, raw in results)
    output.mkdir(parents=True, exist_ok=True)
    record = {
        "dataset": "DataMock", "field_status": "NOT_RUN", "human_baseline_time_status": "NOT_RUN",
        "archive_sha256": archive, "cases_sha256": digest(source.replace(b"\r\n", b"\n")),
        "isolated_extract": folder.name, "snapshots_reopened_identical": len(results),
        "listener_closed_after_both_runs": all(s["port_closed_after_stop"] for s in (startup, restarted)),
        "results": [case for case, _, _ in results]
    }
    for case, _, raw in results:
        (output / (case["id"] + "-snapshot.json")).write_bytes(raw)
    (output / "results.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print([(case["id"], case["placed"], case["app_margin_mm"], len(case["different_origins"])) for case, _, _ in results])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "app/local-runs/m3-comparison-check")
    run(parser.parse_args().output)
