"""Independently replay solver cases through the package's normal one-request RPC."""
import argparse
import base64
from contextlib import closing
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import json
from math import prod
from pathlib import Path
import platform
import sqlite3
import subprocess
import tempfile
from time import monotonic
from uuid import uuid4
from zipfile import ZipFile

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[3]
STAGING = ROOT / ".cvf/runtime"
DEADLINE_CASES = ROOT / "docs/reviews/cancel-timeout"
CARGO_HEADER = (
    "sku", "lot", "quantity", "length_mm", "width_mm", "height_mm",
    "mass_kg", "max_above_kg", "required",
)


class InstalledRpc:
    def __init__(self, package, endpoint, data):
        self.package = package
        self.endpoint = package / endpoint
        self.data = data

    def __call__(self, action, **args):
        result = subprocess.run(
            [str(self.package / "runtime/python/python.exe"), "-E", "-s", "-B",
             str(self.endpoint), "--rpc", str(self.data)],
            cwd=self.package,
            input=json.dumps({"action": action, "args": args}).encode(),
            capture_output=True, timeout=55, check=True,
        )
        return json.loads(result.stdout)

    def good(self, action, **args):
        result = self(action, **args)
        assert result["ok"], (action, result)
        return result

    def solve(self, lot):
        started = monotonic()
        response = self.good(
            "solve", id=lot["id"], expected_revision=lot["revision"], request_id=uuid4().hex,
        )
        elapsed = round(monotonic() - started, 3)
        return self.good("run", id=lot["id"], run_id=response["run"]["id"])["run"], elapsed

    def create(self, name, rows, goal_mode, payload):
        lot = self.good("create", name=name)["lot"]
        paste = "\n".join("\t".join(map(str, row)) for row in (CARGO_HEADER, *rows))
        rows = self.good("cargo_preview", paste=paste)["rows"]
        return self.good(
            "cargo_save", id=lot["id"], expected_revision=lot["revision"], name=name,
            preset="20DC", payload=str(payload), rows=rows, goal_mode=goal_mode,
        )["lot"]


def digest(data):
    return sha256(data).hexdigest()


def check_exact_package(package, installer, payload):
    installed_manifest = package / "PACKAGE-MANIFEST.json"
    manifest = json.loads(installed_manifest.read_bytes())
    assert manifest["product"] == "Container Lab Desktop D4"
    payload_sha = digest(payload.read_bytes())
    assert package.name == payload_sha[:20]
    with ZipFile(payload) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names))
        assert set(names) == set(manifest["files"]) | {"PACKAGE-MANIFEST.json"}
        for name in names:
            data = archive.read(name)
            assert (package / name).read_bytes() == data, name
            if name != "PACKAGE-MANIFEST.json":
                assert manifest["files"][name] == {"bytes": len(data), "sha256": digest(data)}, name
    for source, expected in manifest["build_source_sha256"].items():
        assert digest((ROOT / source).read_bytes()) == expected, source
    return {
        "os": platform.platform(), "architecture": platform.machine(),
        "installer_sha256": digest(installer.read_bytes()), "installer_payload_sha256": payload_sha,
        "installed_executable_sha256": digest((package / "ContainerLab.exe").read_bytes()),
        "verified_installed_files": len(names), "verified_source_inputs": manifest["build_source_sha256"],
    }


def project(detail):
    job = detail["job"]
    result = detail["result"]
    observed = {
        "run_id": detail["id"], "input_version": detail["revision"], "job_sha256": job["job_hash"],
        "state": detail["state"], "ok": detail["ok"], "reason": result.get("reason"),
    }
    bundle = result.get("bundle")
    attempts = (bundle or result).get("search_attempts", [])
    observed["native_attempts"] = [
        {"limit_s": attempt["options"]["time_limit_s"], "seconds": attempt["seconds"]}
        for attempt in attempts
    ]
    if not detail["ok"]:
        assert not bundle, "No accepted plan means no displayable bundle"
        observed["target_unit_count"] = len(job["goal"]["target_uids"])
        return observed
    run = bundle["run"]
    plan = bundle["plan"]
    assert bundle["job"] == job and run["run_id"] == observed["run_id"]
    assert plan["source"]["run_id"] == run["run_id"] and plan["source"]["job_hash"] == job["job_hash"]
    assert plan["plan_validation"] == "VALIDATED_DECLARED_CHECKS"
    assert all(item["status"] == "PASS" for item in plan["checks"] if item["required"])
    cargo_types = {item["cargo_type_id"]: item for item in job["cargo_types"]}
    units = {item["uid"]: item for item in job["cargo_units"]}
    placed = {item["uid"]: item for item in plan["placements"]}
    omitted = {item["uid"]: item["reason_code"] for item in plan["unplaced"]}
    assert set(placed) & set(omitted) == set()
    assert set(placed) | set(omitted) == set(units)
    weight = sum(Decimal(cargo_types[units[uid]["cargo_type_id"]]["gross_mass_kg"]) for uid in placed)
    assert weight == Decimal(detail["mass_kg"])
    observed.update(
        target_unit_count=len(job["goal"]["target_uids"]), placed=len(placed),
        placed_mass_kg=str(weight), remaining_payload_kg=str(Decimal(job["container"]["payload_kg"]) - weight),
        volume_fraction=str(Decimal(sum(prod(item["body_size_mm"]) for item in placed.values())) /
                            prod(job["container"]["interior_mm"])),
        required_outside=sorted(uid for uid in omitted if units[uid]["required"]),
        omissions=omitted, plan_sha256=plan["plan_hash"],
    )
    return observed


def records(data, lot_id):
    with closing(sqlite3.connect((data / "library.sqlite3").as_uri() + "?mode=ro", uri=True)) as db:
        return [tuple(row) for row in db.execute(
            "SELECT id, input_version, result FROM runs WHERE lot_id=? ORDER BY sequence", (lot_id,),
        )]


def native_deadline(rpc, folder, source, case):
    job = json.loads((DEADLINE_CASES / source).read_bytes())["job"]
    inputs = folder / case
    inputs.mkdir()
    (inputs / (case + ".json")).write_text(json.dumps(job), encoding="utf-8")
    imported = rpc.good("import_legacy", path=str(inputs))["report"]
    assert imported["imported"] == 1, imported
    [lot] = rpc.good("list", query=case)["lots"]
    result, elapsed = rpc.solve(lot)
    assert result["job"] == job
    observed = project(result)
    observed["duration_s"] = elapsed
    observed["fixture"] = (DEADLINE_CASES / source).relative_to(ROOT).as_posix()
    observed["fixture_sha256"] = digest((DEADLINE_CASES / source).read_bytes())
    return lot, result, observed


def check_baseline(rpc, folder):
    rows = [
        ("000101", "Required", 1, 300, 220, 180, 10, 0, "true"),
        ("000102", "Optional", 2, 250, 200, 120, 10, 0, "false"),
        ("000103", "Too heavy", 1, 170, 140, 100, 25, 0, "false"),
    ]
    lot = rpc.create("D4 Independent payload", rows, "BEST_FEASIBLE_PARTIAL", 20)
    partial, _ = rpc.solve(lot)
    partial_observed = project(partial)
    assert partial_observed["placed"] == 2 and partial_observed["target_unit_count"] == 4
    assert partial_observed["remaining_payload_kg"] == "0.000"
    assert Decimal(partial_observed["volume_fraction"]) < Decimal("0.01")
    assert partial_observed["required_outside"] == []
    assert "ITEM_OVER_PAYLOAD" in partial_observed["omissions"].values()
    assert any(reason != "ITEM_OVER_PAYLOAD" for reason in partial_observed["omissions"].values())

    full_lot = rpc.create("D4 Independent compare", rows, "CAN_ALL_FIT", 90)
    before, _ = rpc.solve(full_lot)
    before_observed = project(before)
    assert before_observed["placed"] == 4 and before_observed["remaining_payload_kg"] == "35.000"
    snapshot = records(rpc.data, full_lot["id"])
    opened = rpc.good("cargo_open", id=full_lot["id"])
    updated = opened["rows"]
    updated[0]["length_mm"] = 355
    updated[1]["quantity"] = 3
    changed = rpc.good(
        "cargo_save", id=full_lot["id"], expected_revision=opened["lot"]["revision"],
        name=full_lot["name"], preset=full_lot["preset"], payload=full_lot["payload"],
        rows=updated, goal_mode=opened["goal_mode"],
    )["lot"]
    after, _ = rpc.solve(changed)
    after_observed = project(after)
    assert after_observed["placed"] == 5 and after_observed["remaining_payload_kg"] == "25.000"
    assert after_observed["input_version"] == before_observed["input_version"] + 1
    assert after_observed["run_id"] != before_observed["run_id"]
    assert records(rpc.data, full_lot["id"])[0] == snapshot[0]
    assert rpc.good("run", id=full_lot["id"], run_id=before["id"])["run"] == before
    assert not rpc("run", id=lot["id"], run_id=before["id"])["ok"]

    impossible = rpc.create(
        "D4 Independent no native plan",
        [("000123", "Long", 2, 3600, 1800, 1450, 10, 0, "true")],
        "CAN_ALL_FIT", 100,
    )
    missing, _ = rpc.solve(impossible)
    missing_observed = project(missing)
    assert not missing_observed["ok"], missing_observed

    # Real unchanged native feature entry points; pin fixture sources and observed outcomes.
    candidates = {}
    for case, name in (
        ("deadline-candidate", "native-timeout-plan.json"),
        ("deadline-rejected", "native-timeout-rejected.json"),
    ):
        deadline_lot, deadline, observed = native_deadline(rpc, folder, name, case)
        candidates[case] = (deadline_lot, deadline, observed)
    assert candidates["deadline-candidate"][2]["ok"] and candidates["deadline-candidate"][2]["state"] == "TIMEOUT"
    assert not candidates["deadline-rejected"][2]["ok"] and candidates["deadline-rejected"][2]["state"] == "TIMEOUT"

    evidence = {
        "capacity_partial": partial_observed,
        "full_pair": [before_observed, after_observed],
        "no_validated_plan": missing_observed,
        **{case: value[2] for case, value in candidates.items()},
    }
    cases = {
        "partial": (lot, partial),
        "before": (full_lot, before),
        "after": (full_lot, after),
        "no_plan": (impossible, missing),
        **{case: value[:2] for case, value in candidates.items()},
    }
    return evidence, cases


def checked_workbook(raw, lot_id, detail):
    job = detail["job"]
    plan = detail["result"]["bundle"]["plan"]
    types = {item["cargo_type_id"]: item for item in job["cargo_types"]}
    units = {item["uid"]: item for item in job["cargo_units"]}
    placed = {item["uid"]: item for item in plan["placements"]}
    omitted = {item["uid"]: item["reason_code"] for item in plan["unplaced"]}
    checked = {}
    workbook = load_workbook(BytesIO(raw), read_only=True, data_only=False)
    try:
        overview, cargo = workbook.worksheets
        groups = list(overview.values)
        metadata = {row[0]: row[1] for row in groups if len(row) >= 2 and row[0] is not None}
        assert metadata["Mã lô trong thư viện Desktop"] == lot_id
        assert metadata["Phiên bản đầu vào trong thư viện"] == detail["revision"]
        assert metadata["Phiên bản Job"] == job["job_revision"]
        assert metadata["Job SHA-256"] == job["job_hash"]
        assert metadata["Mã lần chạy"] == detail["id"]
        assert metadata["Plan SHA-256"] == plan["plan_hash"]
        rows = list(cargo.iter_rows())
        assert rows[1][0].value == detail["id"]
        labels = {cell.value: offset for offset, cell in enumerate(rows[2])}
        assert all(cell.data_type != "f" for sheet in workbook.worksheets for row in sheet.rows for cell in row)
        assert len(rows[3:]) == len(units)
        for row in rows[3:]:
            uid = row[labels["UID"]].value
            assert row[labels["UID"]].data_type == "s" and uid not in checked
            item = types[units[uid]["cargo_type_id"]]
            assert row[labels["SKU"]].value == item["sku"] and row[labels["SKU"]].data_type == "s"
            position = tuple(row[labels[f"{axis} (mm)"]].value for axis in "XYZ")
            dimensions = tuple(row[labels[f"{axis} thân đầu vào (mm)"]].value for axis in ("Dài", "Rộng", "Cao"))
            measured = tuple(row[labels[f"{axis} phủ bì đo được (mm)"]].value for axis in ("Dài", "Rộng", "Cao"))
            assert measured == tuple(item.get("measured_outer_mm") or (None, None, None))
            if item["dimension_mode"] == "MEASURED":
                assert dimensions == measured
            reason = row[labels["Lý do"]].value
            if uid in placed:
                assert position == tuple(placed[uid]["body_origin_mm"]) and reason is None
                assert row[labels["Trạng thái"]].value == "Đã xếp"
            else:
                assert position == (None, None, None) and reason == omitted[uid]
                assert row[labels["Trạng thái"]].value == "Chưa xếp"
            checked[uid] = {"sku": item["sku"], "position": position, "dimensions": dimensions,
                            "measured_dimensions": measured, "reason": reason}
    finally:
        workbook.close()
    assert set(checked) == set(units)
    return checked


def check_d4(rpc, cases, evidence, workbooks):
    workbooks.mkdir(parents=True, exist_ok=True)
    observed = {}
    for scenario, (lot, detail) in cases.items():
        keys = {"id": lot["id"], "run_id": detail["id"]}
        view = rpc.good("inspect_result", **keys)["view"]
        assert (view["lot_id"], view["id"], view["revision"]) == (lot["id"], detail["id"], detail["revision"])
        assert view["job_hash"] == detail["job"]["job_hash"]
        assert view["validated"] is detail["ok"] and view["state"] == detail["state"]
        row_uids = {row["uid"] for row in view["rows"]}
        assert row_uids == {unit["uid"] for unit in detail["job"]["cargo_units"]}
        if detail["ok"]:
            expected = project(detail)
            assert view["placed"] == expected["placed"] and view["total"] == expected["target_unit_count"]
            assert view["remaining_kg"] == expected["remaining_payload_kg"]
            assert view["required_outside_uids"] == expected["required_outside"]
            rows = {row["uid"]: row for row in view["rows"]}
            plan = detail["result"]["bundle"]["plan"]
            for placement in plan["placements"]:
                row = rows[placement["uid"]]
                assert row["placed"] is True and row["origin"] == placement["body_origin_mm"]
                assert row["size"] == placement["body_size_mm"]
            for omission in plan["unplaced"]:
                row = rows[omission["uid"]]
                assert row["placed"] is False and row["origin"] is None and row["size"] is None
                assert row["reason_code"] == omission["reason_code"]
            workbook = base64.b64decode(rpc.good("export_result", **keys)["xlsx"], validate=True)
            selected = checked_workbook(workbook, lot["id"], detail)
            if scenario == "partial":
                assert "Tải còn lại" in view["reason"]
                assert any("Chưa xác định" in (row["reason"] or "") for row in view["rows"])
                assert any("vượt tải" in (row["reason"] or "") for row in view["rows"])
            if scenario == "deadline-candidate":
                assert view["state"] == "TIMEOUT" and "đã qua kiểm tra" in view["reason"]
            filename = scenario + ".xlsx"
            (workbooks / filename).write_bytes(workbook)
            observed[scenario] = {
                "lot_id": view["lot_id"], "run_id": view["id"], "input_version": view["revision"],
                "reason": view["reason"], "workbook_sha256": digest(workbook),
                "workbook_file": filename, "first_uid": selected[min(selected)],
            }
        else:
            assert view["placed"] is None and view["remaining_kg"] is None
            assert all(row["origin"] is None and row["size"] is None and row["placed"] is None for row in view["rows"])
            assert "chưa tìm được" in view["reason"].casefold()
            assert not rpc("export_result", **keys)["ok"]
            observed[scenario] = {"run_id": view["id"], "reason": view["reason"], "export_refused": True}
    assert observed["before"]["first_uid"]["dimensions"] == (300, 220, 180)
    assert observed["after"]["first_uid"]["dimensions"] == (355, 220, 180)
    assert not rpc("inspect_result", id=cases["partial"][0]["id"], run_id=cases["before"][1]["id"])["ok"]
    assert not rpc("export_result", id=cases["partial"][0]["id"], run_id=cases["before"][1]["id"])["ok"]
    before_detail, after_detail = cases["before"][1], cases["after"][1]
    before_uids = {unit["uid"] for unit in before_detail["job"]["cargo_units"]}
    after_uids = {unit["uid"] for unit in after_detail["job"]["cargo_units"]}
    assert after_uids - before_uids == {"CT-002-003"} and not before_uids - after_uids
    evidence["exact_UID_difference"] = {"before_only": [], "after_only": sorted(after_uids - before_uids)}
    evidence["views_and_workbooks"] = observed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("endpoint")
    parser.add_argument("--workbooks", type=Path)
    parser.add_argument("--installer", type=Path)
    parser.add_argument("--payload", type=Path)
    args = parser.parse_args()
    package = args.package.resolve(strict=True)
    package_evidence = check_exact_package(package, args.installer, args.payload) if args.installer and args.payload else None
    with tempfile.TemporaryDirectory(prefix="d4-independent-rpc-", dir=STAGING) as temporary:
        folder = Path(temporary)
        rpc = InstalledRpc(package, args.endpoint, folder / "library")
        evidence, cases = check_baseline(rpc, folder)
        if args.workbooks:
            check_d4(rpc, cases, evidence, args.workbooks)
        if package_evidence:
            evidence["package"] = package_evidence
        evidence["package_manifest_sha256"] = digest((package / "PACKAGE-MANIFEST.json").read_bytes())
        print(json.dumps(evidence, indent=2, ensure_ascii=True))
