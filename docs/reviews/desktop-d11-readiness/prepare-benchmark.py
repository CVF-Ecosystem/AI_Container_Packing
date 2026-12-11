"""Prepare the 100-carton benchmark through the installed Windows runtime."""
import argparse
from base64 import b64decode
import json
import os
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from uuid import uuid4

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "desktop-d4"))
from check_installed_rpc import InstalledRpc, checked_workbook

def prepare(edition, build, fixture, reference):
    base = Path(os.environ["LOCALAPPDATA"]) / ("ContainerLabDesktop-" + edition)
    package = base / "app" / build["payload_sha256"][:20]
    assert sha256((package / "ContainerLab.exe").read_bytes()).hexdigest() == build["app_sha256"]
    library = uuid4().hex
    rpc = InstalledRpc(package, "desktop/d2/transfer.py", base / "test-libraries" / library / "data")
    # The candidate also solves an independent copy for backend timing.
    # UI timing always uses the baseline's exact saved Run and Plan.
    with TemporaryDirectory(dir=HERE) as temporary:
        solver = InstalledRpc(package, "desktop/d2/transfer.py", Path(temporary) / "data") if reference else rpc
        lot = solver.create("Đo thời gian · 100 kiện", [
            ("STACK", "DEMO", 99, 650, 550, 300, 1, 50, "false"),
            ("OVER", "DEMO", 1, 500, 500, 500, 999, 0, "false"),
        ], "BEST_FEASIBLE_PARTIAL", 100)
        run, elapsed = solver.solve(lot)
        timed_run = run["id"]
    if reference:
        expected = json.loads(reference.read_bytes())
        assert sha256(fixture.read_bytes()).hexdigest() == expected["fixture_sha256"]
        receipt = rpc.good("import_lot", path=str(fixture.resolve()))
        assert receipt["id"] == expected["lot"] and receipt["inserted"] == 1
        lot_id, run_id = expected["lot"], expected["run"]
    else:
        lot_id, run_id = lot["id"], run["id"]
        rpc.good("export_lot", id=lot_id, path=str(fixture.resolve()))
    start = perf_counter()
    view = rpc.good("inspect_result", id=lot_id, run_id=run_id)["view"]
    inspect = perf_counter() - start
    above = sum(row["origin"][2] > 0 for row in view["rows"] if row["placed"])
    assert (view["total"], view["placed"]) == (100, 99) and above > 0 and view["validated"]
    source = rpc.good("run", id=lot_id, run_id=run_id)["run"]
    binary = b64decode(rpc.good("export_result", id=lot_id, run_id=run_id)["xlsx"], validate=True)
    checked = checked_workbook(binary, lot_id, source)
    assert len(checked) == 100
    workbook_digest = sha256(json.dumps(checked, sort_keys=True, default=str).encode()).hexdigest()
    if reference:
        assert workbook_digest == expected["checked_workbook_rows_sha256"]
        assert view["job_hash"] == expected["job_hash"] and view["plan_hash"] == expected["plan_hash"]
    return {"checked_workbook_rows_sha256": workbook_digest, "fixture_sha256": sha256(fixture.read_bytes()).hexdigest(), "timed_solve_run": timed_run, "edition": edition, "app_sha256": build["app_sha256"], "library": library, "lot": lot_id,
            "run": run_id, "job_hash": view["job_hash"], "plan_hash": view["plan_hash"],
            "probe_uid": view["rows"][1]["uid"], "above_floor": above, "placed": view["placed"], "total": view["total"],
            "solve_s": elapsed, "inspect_s": round(inspect, 3)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition")
    parser.add_argument("build", type=Path)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.edition, json.loads(args.build.read_bytes()), args.fixture, args.reference), indent=2))
