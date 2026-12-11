"""Offline Linux Docker replay of the portable RPC shipped in the RC2 Windows setup."""
import base64
import hashlib
import io
import json
import platform
import struct
import subprocess
import sys
import tempfile
from pathlib import Path, PureWindowsPath
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
RECEIVER = HERE.parents[1] / "desktop-d5" / "receiver"
sys.path.insert(0, str(RECEIVER))
from verify_received import workbook_facts


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unpack(package, record, kit=None):
    build = json.loads(record.read_bytes())
    if kit:
        with ZipFile(kit) as bundle:
            raw = bundle.read(PureWindowsPath(build["installer"]).name)
    else:
        raw = (PROJECT / build["installer"]).read_bytes()
    assert digest(raw) == build["installer_sha256"]
    # .NET manifest resource stores the length of the ZIP immediately before its data.
    start = raw.index(b"PK\x03\x04")
    length = struct.unpack_from("<I", raw, start - 4)[0]
    archive = raw[start:start + length]
    assert digest(archive) == build["payload_sha256"]
    with ZipFile(io.BytesIO(archive)) as z:
        manifest = json.loads(z.read("PACKAGE-MANIFEST.json"))
        assert manifest.get("version") == build.get("version")
        assert digest(z.read("ContainerLab.exe")) == build["app_sha256"]
        files = manifest["files"]
        assert set(z.namelist()) == set(files) | {"PACKAGE-MANIFEST.json"}
        for name, expected in files.items():
            data = z.read(name)
            assert {"sha256": digest(data), "bytes": len(data)} == expected, name
        z.extractall(package)
    return build, len(files)


def main():
    interfaces = sorted(p.name for p in Path("/sys/class/net").iterdir())
    assert interfaces == ["lo"], interfaces
    with tempfile.TemporaryDirectory() as temp:
        scratch = Path(temp)
        package = scratch / "package"
        build, file_count = unpack(package, HERE / "build.json")
        source_package = package
        receiver_package = package
        packages = {"RC2": {"sha256": build["installer_sha256"], "files": file_count}}
        if sys.argv[1:] == ["--historical"]:
            reviews = RECEIVER.parent.parent
            kit_record = json.loads((reviews / "desktop-d6/second-host/kit-verification.json").read_bytes())
            kit = PROJECT / kit_record["archive"]
            assert digest(kit.read_bytes()) == kit_record["archive_sha256"]
            for edition in ("desktop-d5", "desktop-d6"):
                directory = scratch / edition
                historical, count = unpack(directory, reviews / edition / "build.json", kit)
                packages[edition] = {"sha256": historical["installer_sha256"], "files": count}
            source_package = scratch / "desktop-d5"
            receiver_package = scratch / "desktop-d6"

        def rpc(library, action, **args):
            runtime = source_package if library == 'source' else receiver_package
            p = subprocess.run(
                [sys.executable, "-B", str(runtime / "desktop/d2/transfer.py"), "--rpc", str(scratch / library)],
                cwd=runtime, input=json.dumps({"action": action, "args": args}), text=True,
                capture_output=True, check=True, timeout=60)
            return json.loads(p.stdout)

        def good(library, action, **args):
            result = rpc(library, action, **args)
            assert result["ok"], (action, result)
            return result

        fixture = RECEIVER / "example.cllot"
        expected = json.loads((RECEIVER / "expected.json").read_bytes())
        assert digest(fixture.read_bytes()) == expected["file_sha256"]
        for lib in ("source", "receiver"):
            assert good(lib, "list")["lots"] == []
        assert good("source", "import_lot", path=str(fixture))["inserted"] == 1
        exported = scratch / "lot.cllot"
        good("source", "export_lot", id=expected["id"], path=str(exported))
        separate = good("receiver", "create", name="Independent synthetic lot")["lot"]["id"]
        assert good("receiver", "import_lot", path=str(exported))["inserted"] == 1
        assert good("receiver", "import_lot", path=str(exported))["skipped"] == 1
        extra = good("source", "create", name="New source sample")["lot"]["id"]
        backup = scratch / "backup.clbackup"
        good("source", "backup_library", path=str(backup))
        malformed = scratch / "bad.clbackup"
        malformed.write_bytes(b'{"format":')
        before = good("receiver", "list")["lots"]
        assert not rpc("receiver", "restore_library", path=str(malformed))["ok"]
        assert good("receiver", "list")["lots"] == before
        restored = good("receiver", "restore_library", path=str(backup))
        assert (restored["inserted"], restored["skipped"]) == (1, 1)
        again = good("receiver", "restore_library", path=str(backup))
        assert (again["inserted"], again["skipped"]) == (0, 2)
        assert {lot["id"] for lot in good("receiver", "list")["lots"]} == {expected["id"], separate, extra}
        workbooks = []
        for sample in expected["workbooks"]:
            args = {"id": expected["id"], "run_id": sample["run"]}
            view = good("receiver", "inspect_result", **args)["view"]
            assert view["validated"] and view["id"] == sample["run"]
            content = base64.b64decode(good("receiver", "export_result", **args)["xlsx"], validate=True)
            assert workbook_facts(content) == sample
            workbooks.append({"run": sample["run"], "revision": sample["revision"], "rows": len(sample["uids"])})
        print(json.dumps(dict(status="PASS", system=platform.system(), python=platform.python_version(),
                              network_interfaces=interfaces, packages=packages,
                              source_edition=source_package.name, receiver_edition=receiver_package.name,
                              fresh_libraries=2, final_lots=3, duplicate_import_skipped=True,
                              additive_restore=True, malformed_restore_refused=True,
                              repeated_restore_skipped=again["skipped"], verified_excel=workbooks), indent=2))


if __name__ == "__main__":
    main()
