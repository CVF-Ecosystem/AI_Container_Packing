"""Bind developer-observed D4 UI exports to the read-only installed run records."""
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3

from check_installed_rpc import checked_workbook, digest


HERE = Path(__file__).resolve().parent
DATA = Path(os.environ["LOCALAPPDATA"]) / "ContainerLabDesktop-D2/data/library.sqlite3"
RUN = re.compile(r"(PACK-[0-9a-f]{32}).*?Phiên bản đầu vào: (\d+)", re.S)


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def runs(database, lot_name):
    lot_id, = database.execute("SELECT id FROM lots WHERE name=?", (lot_name,)).fetchone()
    sources = database.execute(
        """SELECT r.id, r.input_version, r.result, i.job FROM runs r
        JOIN input_versions i ON r.lot_id=i.lot_id AND r.input_version=i.version
        WHERE r.lot_id=? ORDER BY r.sequence""", (lot_id,),
    )
    return lot_id, {
        run_id: {"id": run_id, "revision": version, "result": json.loads(result), "job": json.loads(job)}
        for run_id, version, result, job in sources
    }


def extracted(text):
    match = RUN.search(text)
    assert match, text
    return match[1], int(match[2])


def main():
    normal = load("normal.json")
    comparison = load("comparison.json")
    process = load("window-process.json")
    package = load("independent-package.json")
    assert comparison["lot"] == normal["lot"]
    assert process["normal"] == normal["lot"] and process["processId"] > 0
    assert process["sha256"].lower() == package["installed_executable_sha256"]
    assert process["executable"] == package["stable_start_shortcut_target"]
    first, second = (extracted(normal[key]) for key in ("first", "second"))
    assert first[0] != second[0] and first[1] + 1 == second[1]
    assert comparison["doorView"] and comparison["zoom"] == 2
    assert "CT-001-001" in comparison["shapeSelected"] and "CT-001-002" in comparison["selected"]
    assert all(text in comparison["delta"] for text in ("CT-001-001", "300 × 250 × 200", "340 × 250 × 200"))
    with closing(sqlite3.connect(DATA.as_uri() + "?mode=ro", uri=True)) as database:
        lot_id, loaded_runs = runs(database, normal["lot"])
    assert {first[0], second[0]} <= set(loaded_runs)
    assert all(loaded_runs[run_id]["revision"] == revision for run_id, revision in (first, second))
    exported = {}
    for name, expected in (("a", second), ("b", first)):
        raw = (HERE / f"compared-{name}.xlsx").read_bytes()
        original = Path(comparison[f"export{name.upper()}"])
        assert original.read_bytes() == raw
        uid_rows = checked_workbook(raw, lot_id, loaded_runs[expected[0]])
        package = loaded_runs[expected[0]]["result"]["bundle"]
        selected = uid_rows["CT-001-001"]
        assert selected["sku"] == "000211"
        assert package["plan"]["placements"] and len(package["plan"]["placements"]) == 5
        exported[name] = {"lot_id": lot_id, "run_id": expected[0], "input_version": expected[1],
                          "sha256": digest(raw), "selected_uid": "CT-001-001", **selected}
    assert exported["a"]["dimensions"] == (340, 250, 200)
    assert exported["b"]["dimensions"] == (300, 250, 200)
    observations = ["normal.json", "comparison.json", "window-process.json"]
    result = {
        "lot": normal["lot"], "exported_comparison_sides": exported,
        "installed_executable_sha256": process["sha256"].lower(),
    }
    if (HERE / "lifecycle.json").is_file():
        lifecycle = load("lifecycle.json")
        assert lifecycle["executable"] == process["executable"]
        assert lifecycle["appSha256"].lower() == result["installed_executable_sha256"]
        assert lifecycle["before"] == lifecycle["after"]
        assert lifecycle["terminatedSolverPid"] > 0
        assert "Đã dừng" in lifecycle["cancel"] and "Hết thời gian" in lifecycle["retry"]
        observations.append("lifecycle.json")
        result.update(canceled_solver_pid=lifecycle["terminatedSolverPid"], canceled_lot_data_before_after_equal=True)
    if (HERE / "omitted.json").is_file():
        omitted = load("omitted.json")
        assert omitted["source"] == process["executable"]
        assert omitted["sha256"].lower() == result["installed_executable_sha256"]
        assert omitted["omittedGeometryAbsent"] and "CT-003-001" in omitted["selected"]
        observations.append("omitted.json")
        result["omitted_uid_selection"] = omitted["selected"]
    if (HERE / "added.json").is_file():
        added = load("added.json")
        assert added["lot"] == normal["lot"]
        assert added["sha256"].lower() == result["installed_executable_sha256"]
        assert "6/6" in added["a"] and "5/5" in added["b"]
        assert "CT-002-004: chỉ có ở A" in added["diff"]
        third = next(run for run in loaded_runs.values() if run["revision"] == second[1] + 1)
        latest_uids = {unit["uid"] for unit in third["job"]["cargo_units"]}
        earlier_uids = {unit["uid"] for unit in loaded_runs[second[0]]["job"]["cargo_units"]}
        assert latest_uids - earlier_uids == {"CT-002-004"} and earlier_uids <= latest_uids
        observations.append("added.json")
        result["one_side_only"] = {"run_id": third["id"], "input_version": third["revision"], "uid": "CT-002-004"}
    result["reviewed_observations"] = {name: digest((HERE / name).read_bytes()) for name in observations}
    (HERE / "independent-ui-readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
