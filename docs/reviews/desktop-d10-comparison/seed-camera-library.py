"""Load the preserved five-carton stack through the exact installed result backend."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from uuid import uuid4

HERE = Path(__file__).resolve().parent


def prepare(edition, build):
    base = Path(os.environ["LOCALAPPDATA"]) / ("ContainerLabDesktop-" + edition)
    package = base / "app" / build["payload_sha256"][:20]
    assert sha256((package / "ContainerLab.exe").read_bytes()).hexdigest() == build["app_sha256"]
    library = uuid4().hex
    helpers = runpy.run_path(str(HERE.parent / "desktop-d7-result/check-lifecycle.py"))
    rpc = helpers["InstalledRpc"](package, "desktop/d2/transfer.py", base / "test-libraries" / library / "data")
    with TemporaryDirectory(dir=HERE) as scratch:
        stack = helpers["check_archived_stack"](rpc, Path(scratch))
    return {"edition": edition, "app_sha256": build["app_sha256"], "library": library,
            "run": stack["run_id"], "placed": 5, "total": 5, "snapshot": stack}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition")
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.edition, json.loads(args.build.read_bytes())), indent=2))
