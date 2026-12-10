"""Exercise actual Windows child lifetime, publication races and preserved snapshots over loopback."""
import hashlib
import http.client
import json
from pathlib import Path
import subprocess
import sys
from threading import Event, Thread
from concurrent.futures import ThreadPoolExecutor
import tempfile
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "app"))
import container_app as app
from solve_lifecycle import SolveRegistry

root = (ROOT / "app/local-runs").resolve()
root.mkdir(exist_ok=True)
app.STORE = Path(tempfile.mkdtemp(prefix="independent-lifecycle-", dir=root))
prior = (ROOT / "docs/reviews/cargo-xlsx/desktop-export.json").read_bytes()
prior_hash = hashlib.sha256(prior).hexdigest()
(app.STORE / (prior_hash + ".json")).write_bytes(prior)
active = {}
started = {}
simulation = {}
real_popen = subprocess.Popen

def worker_factory(argv, **kwargs):
    run_id = argv[-1]
    mode = simulation.pop("next", "real")
    if mode == "wait":
        argv = [sys.executable, "-B", "-c", "import sys,time;sys.stdin.buffer.read();time.sleep(8)"]
    elif mode == "crash":
        argv = [sys.executable, "-B", "-c", "import sys;sys.stdin.buffer.read();sys.exit(7)"]
    process = real_popen(argv, **kwargs)
    active[run_id] = process
    if "last" in started:
        started["last"].set()
    return process

class IsolatedHandler(app.Handler):
    solves = SolveRegistry(worker_factory=worker_factory)
    def log_message(self, *_unused):
        pass

def communicate(method, route, body=None, token=None, origin=None):
    headers = {"Origin": origin or server_url, "Content-Type": "application/json"}
    if token is not None:
        headers["X-Solve-ID"] = token
    connection = http.client.HTTPConnection("127.0.0.1", server_port,timeout=30)
    try:
        connection.request(method, route, body=json.dumps(body) if body is not None else None,headers=headers)
        response=connection.getresponse()
        content=response.read()
        return response.status, json.loads(content)
    finally:
        connection.close()

def cancel(token):
    return communicate("POST","/cancel",{"request_id":token})

full = {"preset":"20DC","payload":"1000.000"}
partial = {
    "preset":"20DC","payload":"20.000","goal_mode":"BEST_FEASIBLE_PARTIAL",
    "cargo":[{"sku":"BOX","lot":"LOT","quantity":3,"length_mm":500,"width_mm":400,"height_mm":300,
              "mass_kg":"10.000","max_above_kg":"0.000"}],
}

def accepted():
    return {p.stem for p in app.STORE.glob("*.json") if not p.name.startswith("failure-")}

def evidence(runid):
    return [json.loads(p.read_bytes()) for p in app.STORE.glob("failure-*.json")
            if runid.encode() in p.read_bytes()]

with app.ThreadingHTTPServer(("127.0.0.1",0),IsolatedHandler) as server:
    server_port=server.server_port
    server_url=f"http://127.0.0.1:{server_port}"
    server_thread=Thread(target=server.serve_forever,daemon=True)
    server_thread.start()
    try:
        assert cancel("invalid")[0] == 400
        assert communicate("POST","/cancel",origin="http://localhost.invalid")[0]==403
        token=uuid4().hex
        before=accepted()
        signature=cancel(token)[1]
        assert signature["run_state"]=="CANCELED" and signature["worker_stopped"]
        workers=len(active)
        assert communicate("POST","/solve",full,token)[1]["run_state"]=="CANCELED"
        assert len(active)==workers and accepted()==before and len(evidence(signature["run_id"]))==1
        assert cancel(token)[1]["run_id"]==signature["run_id"]
        print("PASS cancel before registration, repeated cancel, invalid/origin controls")
        with ThreadPoolExecutor(max_workers=3) as pool:
            token_a=uuid4().hex
            token_b=uuid4().hex
            started["last"]=Event()
            simulation["next"]="wait"
            a=pool.submit(communicate,"POST","/solve",full,token_a)
            assert started["last"].wait(5)
            assert communicate("POST","/solve",full,token_a)[0]==409
            b=pool.submit(communicate,"POST","/solve",partial,token_b)
            canceled=cancel(token_a)[1]
            assert canceled["run_state"]=="CANCELED" and canceled["worker_stopped"]
            canceled_process = active[canceled["run_id"]]
            assert canceled_process.poll() is not None
            print("Canceled PID", canceled_process.pid, "exit", canceled_process.returncode)
            status_a, result_a=a.result(timeout=15)
            status_b,result_b=b.result(timeout=15)
            assert status_a==200 and result_a["status"]=="CANCELED" and "view" not in result_a
            assert status_b==200 and result_b["ok"] and result_b["units"]==2
            assert result_a["run_id"]!=result_b["run_id"] and len(evidence(result_a["run_id"]))==1
            assert accepted()==before|{result_b["view"].split("/")[-1]}
            assert cancel(token_a)[1]["worker_stopped"]
            assert cancel(token_b)[1]["run_state"]=="COMPLETED"
            print("PASS concurrent A real child killed/reaped, duplicate token rejected, B native partial committed, too-late B cancel")
            publication_entered=Event()
            publication_release=Event()
            original=app.publish_solve
            token=uuid4().hex
            def delayed_publish(ticket, job, result):
                if ticket.request_id==token:
                    publication_entered.set()
                    assert publication_release.wait(8)
                return original(ticket,job,result)
            app.publish_solve=delayed_publish
            winner=pool.submit(communicate,"POST","/solve",full,token)
            assert publication_entered.wait(8)
            late=pool.submit(cancel,token)
            assert not late.done()
            publication_release.set()
            response=winner.result(timeout=10)[1]
            assert response["ok"] and late.result(timeout=10)[1]["run_state"]=="COMPLETED"
            committed=app.STORE/(response["view"].split("/")[-1]+".json")
            expected=hashlib.sha256(committed.read_bytes()).hexdigest()
            assert committed.stem==expected
            assert communicate("GET","/snapshot/"+expected)[1]["run"]["run_id"]==response["run_id"]
            app.publish_solve=original
            print("PASS publication lock wins and late cancel preserves bytes")
        before=accepted()
        app.WORKER_LIMIT_S=0.2
        simulation["next"]="wait"
        status,hard=communicate("POST","/solve",partial,uuid4().hex)
        assert status==408 and hard["status"]=="TIMEOUT" and hard["run_state"]=="TIMEOUT" and "view" not in hard
        hard_process = active[hard["run_id"]]
        assert hard_process.poll() is not None and accepted()==before and len(evidence(hard["run_id"]))==1
        print("Hard deadline PID", hard_process.pid, "exit", hard_process.returncode)
        app.WORKER_LIMIT_S=22
        print("PASS actual Windows child hard deadline with injected short test limit, reaped and no snapshot")
        simulation["next"]="crash"
        status,crash=communicate("POST","/solve",partial,uuid4().hex)
        assert status>=400 and crash["run_state"]=="ERROR" and "view" not in crash
        assert len(evidence(crash["run_id"]))==1 and accepted()==before
        print("PASS crash remains ERROR and stored actual run diagnostic")
        legacy=communicate("POST","/solve",full)[1]
        assert legacy["ok"]
        assert communicate("POST","/reopen",json.loads(prior))[1]["view"]=="/view/"+prior_hash
        assert (app.STORE/(prior_hash+".json")).read_bytes()==prior
        print("PASS legacy /solve no token, historical snapshot reopen and exact bytes")
    finally:
        IsolatedHandler.solves.shutdown()
        server.shutdown()
        server_thread.join(timeout=5)
print("Test evidence:", app.STORE)
