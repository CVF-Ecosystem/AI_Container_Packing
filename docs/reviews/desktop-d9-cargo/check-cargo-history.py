"""Exercise cargo atomicity and immutable history using the exact installed application backend."""
import argparse
import base64
from io import BytesIO
from zipfile import ZipFile
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
REVIEWS = HERE.parent
sys.path.insert(0, str(REVIEWS / "desktop-d4"))
from check_installed_rpc import InstalledRpc

def exercise(package, build):
    app_hash = sha256((package / "ContainerLab.exe").read_bytes()).hexdigest()
    assert app_hash == build["app_sha256"]
    fixtures = REVIEWS / "desktop-d3/fixtures"
    with TemporaryDirectory(dir=HERE) as folder:
        rpc = InstalledRpc(package, "desktop/d2/transfer.py", Path(folder) / "data")
        archive = REVIEWS / "desktop-d5/receiver/example.cllot"
        expected = json.loads(archive.with_name("expected.json").read_bytes())
        assert sha256(archive.read_bytes()).hexdigest() == expected["file_sha256"]
        result = rpc.good("import_lot", path=str(archive))
        assert result["inserted"] == 1
        lot = rpc.good("list", query="")["lots"][0]
        key = {"id": lot["id"]}
        source = rpc.good("open", **key)
        runs = [item["id"] for item in source["lot"]["runs"]]
        assert lot["id"] == expected["id"] and set(runs) == {book["run"] for book in expected["workbooks"]}
        def snapshots():
            found = {}
            for run in runs:
                run_key = dict(key, run_id=run)
                view = rpc.good("inspect_result", **run_key)["view"]
                workbook = None
                if view["validated"]:
                    raw = base64.b64decode(rpc.good("export_result", **run_key)["xlsx"])
                    with ZipFile(BytesIO(raw)) as book:
                        workbook = {name: sha256(book.read(name)).hexdigest() for name in sorted(book.namelist())}
                found[run] = {"view_sha256": sha256(json.dumps(view, sort_keys=True).encode()).hexdigest(), "excel_parts_sha256": workbook}
            return found
        original = snapshots()
        before = rpc.good("cargo_open", **key)
        args = dict(key, expected_revision=before["lot"]["revision"], name=lot["name"], preset="20DC", payload="400", goal_mode="BEST_FEASIBLE_PARTIAL")
        errors = {}
        for ext in ("xlsx", "csv"):
            err = rpc("cargo_preview", path=str(fixtures / ("invalid-middle." + ext)))
            assert (err["ok"], err["row"], err["column"], err["field"]) == (False, 3, "C", "quantity"), err
            errors[ext] = err
        assert rpc.good("cargo_open", **key) == before
        rows = rpc.good("cargo_preview", path=str(fixtures / "valid-100.xlsx"))["rows"]
        bad = deepcopy(rows)
        bad[0]["mass_kg"] = "0"
        err = rpc("cargo_save", rows=bad, **args)
        assert not err["ok"] and err["row"] == 1 and err["field"] == "mass_kg"
        assert rpc.good("cargo_open", **key) == before
        saved = rpc.good("cargo_save", rows=rows, **args)
        assert sum(r["quantity"] for r in saved["rows"]) == 100
        assert saved == rpc.good("cargo_open", **key)
        stale = rpc("cargo_save", rows=before["rows"], **args)
        assert not stale["ok"] and stale["code"] == "CONFLICT" and saved == rpc.good("cargo_open", **key)
        assert original and snapshots() == original
        return {"app_sha256": app_hash, "historical_runs": original, "invalid_file_diagnostics": errors, "grid_error": err, "stale_code": stale["code"], "original_revision": before["lot"]["revision"], "saved_revision": saved["lot"]["revision"], "corrected_quantity": 100}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    print(json.dumps(exercise(args.package, json.loads(args.build.read_bytes())), indent=2, ensure_ascii=False))
