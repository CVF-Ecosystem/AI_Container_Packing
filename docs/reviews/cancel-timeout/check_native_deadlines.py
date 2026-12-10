"""Replay the two frozen Jobs through a genuine local worker with its normal native budget."""
import hashlib
import json
from pathlib import Path
import subprocess
import time
from urllib.request import Request, urlopen
import uuid


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PYTHON = ROOT / ".cvf/runtime/m1-native/venv/Scripts/python.exe"


def replay(url, evidence):
    job = json.loads((HERE / evidence).read_bytes())["job"]
    token = uuid.uuid4().hex
    request = Request(url + "/solve", data=json.dumps({"job": job}).encode(),
                      headers={"Origin": url, "Content-Type": "application/json", "X-Solve-ID": token})
    started = time.monotonic()
    with urlopen(request, timeout=32) as response:
        result = json.load(response)
    elapsed = round(time.monotonic() - started, 3)
    observation = {"input": evidence, "request_id": token, "job_hash": job["job_hash"],
                   "seconds": elapsed, "status": result.get("run_state") or result["status"]}
    if result["ok"]:
        with urlopen(url + result["view"].replace("/view/", "/snapshot/"), timeout=5) as response:
            raw = response.read()
        bundle = json.loads(raw)
        assert bundle["job"] == job and bundle["run"]["run_state"] == observation["status"]
        assert bundle["plan"]["source"]["run_id"] == bundle["run"]["run_id"]
        assert all(c["status"] == "PASS" for c in bundle["plan"]["checks"] if c["required"])
        observation.update(placed=result["units"], run_id=bundle["run"]["run_id"],
                           snapshot=hashlib.sha256(raw).hexdigest())
    else:
        assert "view" not in result
        observation.update(run_id=result.get("run_id"), view=None)
    return observation


if __name__ == "__main__":
    with subprocess.Popen([str(PYTHON), "-B", "app/container_app.py", "--no-browser"],
                          cwd=ROOT, stdout=subprocess.PIPE, text=True) as server:
        try:
            url = server.stdout.readline().strip().rstrip("/")
            for source in ("native-timeout-rejected.json", "native-timeout-plan.json"):
                print(json.dumps(replay(url, source)), flush=True)
        finally:
            server.terminate()
            server.wait(timeout=5)
