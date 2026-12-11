"""Independent synthetic replay against the exact installed D5 candidate."""
import base64
from contextlib import closing
from copy import deepcopy
from decimal import Decimal
from io import BytesIO
import json
from pathlib import Path
import platform
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from uuid import uuid4
from zipfile import ZipFile

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "desktop-d4"))
from check_installed_rpc import InstalledRpc, checked_workbook, digest

ENDPOINT = "desktop/d2/transfer.py"
RUN_AUDIT = """
import pathlib, runpy, sys
endpoint = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(endpoint.parent))
sys.argv = sys.argv[1:]
def prevent_process(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.exec', 'os.spawn', 'os.posix_spawn'):
        raise SystemExit('Unexpected child process in transfer or result readback')
sys.addaudithook(prevent_process)
runpy.run_path(str(endpoint), run_name='__main__')
"""
CRASH_AUDIT = """
import pathlib, runpy, sqlite3, sys, time
mode, marker, endpoint, data = sys.argv[1:]
marker, endpoint = pathlib.Path(marker), pathlib.Path(endpoint)
def barrier(detail):
    marker.write_text(detail, encoding='utf-8')
    time.sleep(60)
def audit(event, args):
    if mode == 'backup' and event == 'os.rename' and str(args[1]).endswith('.clbackup'):
        barrier('temporary file flushed; final publication pending')
def connect_traced(*args, **kwargs):
    db = original_connect(*args, **kwargs)
    wrote = False
    def trace(statement):
        nonlocal wrote
        statement = statement.upper().lstrip()
        if statement.startswith('INSERT INTO LOTS'):
            wrote = True
        if wrote and statement == 'COMMIT':
            barrier('lot inserts executed; COMMIT pending')
    db.set_trace_callback(trace)
    return db
original_connect = sqlite3.connect
if mode == 'restore':
    sqlite3.connect = connect_traced
sys.addaudithook(audit)
sys.path.insert(0, str(endpoint.parent))
sys.argv = [str(endpoint), '--rpc', data]
runpy.run_path(str(endpoint), run_name='__main__')
"""


def write(path, data):
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())


def read(path):
    return json.loads(path.read_bytes())


def check_exact_package(package, installer, payload):
    manifest = read(package / "PACKAGE-MANIFEST.json")
    assert manifest["product"] == "Container Lab Desktop D5"
    payload_hash = digest(payload.read_bytes())
    assert package.name == payload_hash[:20]
    with ZipFile(payload) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names)) and set(names) == set(manifest["files"]) | {"PACKAGE-MANIFEST.json"}
        for name in names:
            data = archive.read(name)
            assert (package / name).read_bytes() == data, name
            if name != "PACKAGE-MANIFEST.json":
                assert manifest["files"][name] == {"bytes": len(data), "sha256": digest(data)}, name
    for source, checksum in manifest["build_source_sha256"].items():
        assert digest((ROOT / source).read_bytes()) == checksum, source
    return {
        "os": platform.platform(), "architecture": platform.machine(),
        "installer_sha256": digest(installer.read_bytes()), "installer_payload_sha256": payload_hash,
        "installed_executable_sha256": digest((package / "ContainerLab.exe").read_bytes()),
        "verified_installed_files": len(names), "verified_source_inputs": manifest["build_source_sha256"],
    }


def snapshot(rpc):
    database = rpc.data / "library.sqlite3"
    assert database.is_file(), database
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (1,)
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        lots = db.execute("SELECT * FROM lots ORDER BY id").fetchall()
        versions = db.execute("SELECT * FROM input_versions ORDER BY lot_id, version").fetchall()
        runs = db.execute(
            "SELECT id, lot_id, input_version, request_revision, created_utc, ok, result "
            "FROM runs ORDER BY lot_id, sequence"
        ).fetchall()
    return {
        row[0]: (row, [v for v in versions if v[0] == row[0]], [r for r in runs if r[1] == row[0]])
        for row in lots
    }


class Replay(InstalledRpc):
    def __init__(self, package, data):
        super().__init__(package, ENDPOINT, data)

    def instrument(self, script, *args):
        return [str(self.package / "runtime/python/python.exe"), "-E", "-s", "-B", "-c", script, *args]

    @staticmethod
    def request(action, args):
        return json.dumps({"action": action, "args": args}).encode()

    def guarded(self, action, **args):
        response = subprocess.run(
            self.instrument(RUN_AUDIT, str(self.endpoint), "--rpc", str(self.data)),
            cwd=self.package, input=self.request(action, args),
            capture_output=True, check=True, timeout=25,
        )
        result = json.loads(response.stdout)
        assert result["ok"], (action, result)
        return result

    def refused(self, action, **args):
        result = self(action, **args)
        assert not result["ok"] and result.get("error"), (action, result)
        return result

    def kill_before_publication(self, mode, marker, action, **args):
        command = self.instrument(CRASH_AUDIT, mode, str(marker), str(self.endpoint), str(self.data))
        with subprocess.Popen(command, cwd=self.package, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
            child.stdin.write(self.request(action, args))
            child.stdin.close()
            deadline = monotonic() + 15
            while (not marker.is_file() or not marker.stat().st_size) and child.poll() is None:
                if monotonic() >= deadline:
                    child.kill()
                    raise AssertionError(f"{mode} never reached the exact write boundary")
                sleep(0.025)
            assert child.poll() is None, (child.returncode, child.stdout.read(), child.stderr.read())
            child.kill()
            child.wait(timeout=5)
            assert child.returncode != 0
            return {"pid": child.pid, "exit_code": child.returncode,
                    "boundary": marker.read_text(encoding="utf-8")}


def run_with_data(source):
    rows = [("000201", "Required", 2, 300, 220, 180, 10, 0, "true")]
    lot = source.create("Lô đối chiếu độc lập", rows, "CAN_ALL_FIT", 80)
    complete, _ = source.solve(lot)
    assert complete["ok"] and complete["state"] == "COMPLETED"
    lot_id = lot["id"]
    impossible = source.good("save", id=lot_id, expected_revision=lot["revision"],
                             name=lot["name"], payload="5")["lot"]
    failed, _ = source.solve(impossible)
    assert not failed["ok"] and failed["state"] in ("FAILED", "TIMEOUT"), failed
    draft = source.good("save", id=lot_id, expected_revision=impossible["revision"],
                        name=lot["name"], payload="90")["lot"]
    assert draft["draft_revision"] > failed["revision"] > complete["revision"]
    return draft, complete, failed


def check_workbook(raw, lot_id, run, view):
    units = checked_workbook(raw, lot_id, run)
    plan = run["result"]["bundle"]["plan"]
    positions = {p["uid"]: p["body_origin_mm"] for p in plan["placements"]}
    assert {r["uid"]: r["origin"] for r in view["rows"]} == positions
    assert view["revision"] == run["revision"] and view["id"] == run["id"]
    payload = Decimal(run["job"]["container"]["payload_kg"])
    assert Decimal(view["payload_kg"]) == payload == Decimal(80)
    assert Decimal(view["remaining_kg"]) == Decimal(60)
    workbook = load_workbook(BytesIO(raw), read_only=True, data_only=False)
    try:
        summary = {row[0]: row[1] for row in workbook.worksheets[0].values if len(row) > 1}
        assert Decimal(str(summary["Tải hàng cho phép (kg)"])) == payload
        assert Decimal(str(summary["Tải trọng đã xếp (kg)"])) == Decimal(20)
    finally:
        workbook.close()
    return {"uids": units, "payload_kg": str(payload), "remaining_kg": view["remaining_kg"],
            "run_id": run["id"], "job_hash": run["job"]["job_hash"], "plan_hash": plan["plan_hash"],
            "version": run["revision"], "sha256": digest(raw)}


def changed_file(folder, label, original, mutate, extension=".cllot"):
    snapshot = deepcopy(original)
    mutate(snapshot)
    path = folder / (label + extension)
    write(path, snapshot)
    return path


def roundtrip(source, target, folder):
    source_lot, good, bad = run_with_data(source)
    lot_id = source_lot["id"]
    lot_file = folder / "lot.cllot"
    source.good("export_lot", id=lot_id, path=str(lot_file))
    assert target.good("list")["lots"] == []
    result = target.guarded("import_lot", path=str(lot_file))
    assert result["inserted"] == 1 and result["id"] == lot_id
    recorded = snapshot(source)
    assert snapshot(target) == recorded
    opened = target.guarded("open", id=lot_id)["lot"]
    assert opened == source.good("open", id=lot_id)["lot"]
    assert [run["id"] for run in opened["runs"]] == [bad["id"], good["id"]]
    for run in (good, bad):
        assert target.guarded("run", id=lot_id, run_id=run["id"])["run"] == run
    view = target.guarded("inspect_result", id=lot_id, run_id=good["id"])["view"]
    raw = base64.b64decode(target.guarded("export_result", id=lot_id, run_id=good["id"])["xlsx"])
    workbook = check_workbook(raw, lot_id, good, view)
    (HERE / "independent-transferred.xlsx").write_bytes(raw)
    invalid = target.guarded("inspect_result", id=lot_id, run_id=bad["id"])["view"]
    assert invalid["validated"] is False and all(row["origin"] is None for row in invalid["rows"])
    target.refused("export_result", id=lot_id, run_id=bad["id"])
    assert snapshot(target) == recorded
    return lot_file, source_lot, {
        "lot_id": lot_id, "created_utc": source_lot["created_utc"], "draft_version": source_lot["draft_revision"],
        "source_receiver_all_records_equal": True, "input_versions": len(recorded[lot_id][1]),
        "failed_history": {"version": bad["revision"], "state": bad["state"], "run_id": bad["id"]},
        "workbook": workbook, "file_sha256": digest(lot_file.read_bytes()),
        "guarded_import_and_readback_without_child_process": True,
    }


def duplicate_conflicts(source, target, folder, lot_file, source_lot):
    original = read(lot_file)
    before = snapshot(target)
    repeat = target.good("import_lot", path=str(lot_file))
    assert (repeat["inserted"], repeat["skipped"]) == (0, 1)
    lot = lambda package: package["lots"][0]["lot"]
    variants = {
        "same_lot_diverged": lambda p: lot(p).update(name="Diverged"),
        "run_id_other_lot": lambda p: lot(p).update(id=uuid4().hex),
    }
    cases = {}
    for name, change in variants.items():
        path = changed_file(folder, name, original, change)
        cases[name] = target.refused("import_lot", path=str(path))
        assert cases[name].get("code") == "CONFLICT" and snapshot(target) == before
    duplicate_name = source.good("create", name=source_lot["name"])["lot"]
    assert duplicate_name["id"] != source_lot["id"]
    legacy_source = folder / "legacy-source"
    legacy_source.mkdir()
    (legacy_source / "seed.json").write_text(before[source_lot["id"]][1][0][2], encoding="utf-8")
    report = source.good("import_legacy", path=str(legacy_source))["report"]
    assert report["imported"] == 1, report
    legacy_id, = [id for id, record in snapshot(source).items() if record[0][-1] is not None]
    legacy_file = folder / "legacy.cllot"
    source.good("export_lot", id=legacy_id, path=str(legacy_file))
    target.good("import_lot", path=str(legacy_file))
    before = snapshot(target)
    collision = changed_file(folder, "legacy-id-collision", read(legacy_file),
                             lambda p: lot(p).update(id=uuid4().hex))
    cases["legacy_job_other_lot"] = target.refused("import_lot", path=str(collision))
    assert cases["legacy_job_other_lot"].get("code") == "CONFLICT" and snapshot(target) == before
    return {"duplicate": repeat, "conflicts": cases, "same_name_distinct_ids": True}


def backup_restore(source, target, folder):
    backup = folder / "whole.clbackup"
    source.good("backup_library", path=str(backup))
    complete = snapshot(source)
    clean = Replay(source.package, folder / "clean-backup-target")
    assert clean.good("list")["lots"] == []
    result = clean.good("restore_library", path=str(backup))
    assert result["inserted"] == len(complete) and snapshot(clean) == complete
    unrelated = target.good("create", name="Receiver only")["lot"]["id"]
    before = snapshot(target)
    document = read(backup)
    lots = document["lots"]
    missing = [record for record in lots if record["lot"]["id"] not in before]
    overlap = [record for record in lots if record["lot"]["id"] in before]
    assert missing and overlap
    document["lots"] = [*missing, *overlap]
    overlap[0]["lot"]["name"] = "Conflict after addable lot"
    conflict = folder / "restore-conflict.clbackup"
    write(conflict, document)
    failure = target.refused("restore_library", path=str(conflict))
    assert failure.get("code") == "CONFLICT" and snapshot(target) == before
    added = target.good("restore_library", path=str(backup))
    assert (added["inserted"], added["skipped"]) == (len(missing), len(overlap))
    assert snapshot(target) == {**complete, unrelated: before[unrelated]}
    names = [row["name"] for row in target.good("list")["lots"]]
    assert names.count("Lô đối chiếu độc lập") == 2
    return backup, {"clean": result, "additive": added, "late_conflict": failure,
                    "late_conflict_addable_lots_rolled_back": len(missing),
                    "unrelated_preserved": unrelated, "whole_sha256": digest(backup.read_bytes())}


def corrupt_inputs(target, folder, lot_file):
    original = read(lot_file)
    raw = lot_file.read_bytes()
    cases = {}
    for name, payload in {
        "malformed": b'{"version": }', "truncated": raw[: len(raw) // 2],
        "duplicate_key": raw.replace(b'"format":', b'"format":null,"format":', 1),
        "invalid_utf8": b'\xff\xff',
        "overdeep": b'{"version":1,"format":"container-lab-lot","lots":' + b"[" * 100 + b"]" * 100 + b"}",
    }.items():
        cases[name] = folder / (name + ".cllot")
        cases[name].write_bytes(payload)
    assert b'"format":null,"format":' in cases["duplicate_key"].read_bytes()
    cases["oversized"] = folder / "oversized.cllot"
    with cases["oversized"].open("wb") as stream:
        stream.truncate((64 << 20) + 1)
    successful = next(run for run in original["lots"][0]["runs"] if run["ok"])
    mutations = {
        "unsupported": lambda p: p.update(version=99),
        "wrong_type": lambda p: p.update(version=True),
        "wrong_format": lambda p: p.update(format="container-lab-library"),
        "wrong_lot_link": lambda p: p["lots"][0]["lot"].update(draft_version=999),
        "wrong_run_version": lambda p: p["lots"][0]["runs"][0].update(input_version=999),
        "wrong_plan_source": lambda p: p["lots"][0]["runs"][0]["result"]["bundle"]["plan"]["source"].update(run_id="another"),
        "failed_supplies_plan": lambda p: p["lots"][0]["runs"][1]["result"].update(bundle=successful["result"]["bundle"]),
    }
    for name, mutate in mutations.items():
        cases[name] = changed_file(folder, name, original, mutate)
    before = snapshot(target)
    result = {}
    for name, path in cases.items():
        result[name] = target.refused("import_lot", path=str(path))
        assert snapshot(target) == before, name
    arbitrary = folder / "unrelated.clbackup"
    arbitrary.write_bytes(b"Important independent local file")
    result["unrecognized_existing_output"] = target.refused("backup_library", path=str(arbitrary))
    assert arbitrary.read_bytes() == b"Important independent local file"
    return result


def interrupt(source, folder, backup):
    previous = backup.read_bytes()
    source.good("create", name="Saved after initial backup")
    new_path = folder / "incoming.clbackup"
    result = {
        name: source.kill_before_publication("backup", folder / (name + ".marker"),
                                            "backup_library", path=str(path))
        for name, path in (("replacement", backup), ("new_path", new_path))
    }
    assert backup.read_bytes() == previous and not new_path.exists()
    check = Replay(source.package, folder / "old-backup-target")
    assert check.good("restore_library", path=str(backup))["inserted"] > 0
    source.good("backup_library", path=str(new_path))
    assert new_path.is_file() and new_path.read_bytes() != previous
    source.good("backup_library", path=str(backup))
    assert backup.read_bytes() == new_path.read_bytes()
    target = Replay(source.package, folder / "interrupted-restore-target")
    target.good("create", name="Receiver local only")
    before = snapshot(target)
    result["restore_precommit"] = target.kill_before_publication(
        "restore", folder / "restore.marker", "restore_library", path=str(new_path),
    )
    assert snapshot(target) == before
    retry = target.good("restore_library", path=str(new_path))
    assert retry["inserted"] == len(snapshot(source))
    assert snapshot(target) == {**before, **snapshot(source)}
    return {**result, "old_backup_reopened": True, "unfinished_final_path_absent": True,
            "restore_rollback_verified": True, "backup_retry_succeeded": True, "restore_retry": retry}


def main():
    installation, build = read(HERE / "installation.json"), read(HERE / "build.json")
    package = Path(installation["exe"]).parent
    package_check = check_exact_package(
        package, Path(build["installer"]), Path(installation["payload"]),
    )
    assert package_check["installer_sha256"] == build["installer_sha256"]
    assert package_check["installed_executable_sha256"] == build["app_sha256"]
    assert package_check["installer_payload_sha256"] == build["payload_sha256"]
    write(HERE / "independent-package.json", package_check)
    with TemporaryDirectory(prefix="desktop-d5-review-", dir=ROOT / ".cvf/runtime") as scratch:
        folder = Path(scratch)
        source, target = [Replay(package, folder / name) for name in ("sender", "receiver")]
        lot_file, lot, b01 = roundtrip(source, target, folder)
        b02 = duplicate_conflicts(source, target, folder, lot_file, lot)
        backup, b03 = backup_restore(source, target, folder)
        b04 = corrupt_inputs(target, folder, lot_file)
        b05 = interrupt(source, folder, backup)
        observations = {"build": build, "B01": b01, "B02": b02, "B03": b03, "B04": b04, "B05": b05}
    write(HERE / "independent-transfer.json", observations)


if __name__ == "__main__":
    main()
