"""Independently replay the exact repaired package and the frozen native contracts."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import ctypes
from ctypes import wintypes
import hashlib
import json
import math
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time
import uuid


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PORTABLE = runpy.run_path(str(HERE.parent / "measurement-atomic-cargo/check_portable.py"))
CORE = runpy.run_path(str(ROOT / "reference/handoff-v4.3.1/qa/check_handoff.py"))
ARCHIVE = PORTABLE["ZIP"]
TIMEOUT_SAMPLE = HERE.parent / "cancel-timeout/native-timeout-plan.json"
CASE = HERE / "original-failure.json"
FIXTURE_WIDTH300 = HERE / "original-width300.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def http(port, path, body=None, token=None):
    headers = {"Origin": f"http://127.0.0.1:{port}", "Content-Type": "application/json"}
    if token:
        headers["X-Solve-ID"] = token
    raw = None if body is None else json.dumps(body,separators=(",",":")).encode()
    return PORTABLE["request"](port,path,raw,headers)


def solve(port, request, token=None):
    status, raw = http(port, "/solve", request, token or uuid.uuid4().hex)
    assert status == 200, (status, raw[:400])
    return json.loads(raw)


def source_bundle(port, result):
    snapshot_path=result["view"].replace("/view/","/snapshot/")
    status, raw=http(port,snapshot_path)
    assert status==200 and sha(raw)==snapshot_path.rsplit("/",1)[-1]
    bundle=json.loads(raw)
    job,run,plan=(bundle[key] for key in ("job","run","plan"))
    assert run["run_id"]==result["run_id"]==plan["source"]["run_id"]
    identity={key:job[key] for key in ("job_id","job_revision","job_hash")}
    assert run["job_ref"]==identity and all(plan["source"][key]==value for key,value in identity.items())
    assert plan["plan_hash"]==CORE["digest"](plan,"Plan")
    statuses=CORE["computed_checks"](job,plan)
    assert len(job["policy"]["required_checks"])==11
    assert all(statuses[key]=="PASS" for key in job["policy"]["required_checks"])
    return bundle,raw


def used_options(bundle):
    return bundle["search_attempts"][bundle["selected_search_attempt"]-1]["options"]


def check_same_job(port):
    old=json.loads(FIXTURE_WIDTH300.read_bytes())
    captured=json.loads(CASE.read_bytes())
    original_job=captured["job"]
    assert sha(CASE.read_bytes())=="6a5e3bc077a05f5eea1145badff778e7ba2bf449a615daf475a7560b34402871"
    assert sha(FIXTURE_WIDTH300.read_bytes())=="a8859f60ef1912d97022e607a9c77fff81ab2f20f8734d72130c908eeac09f1d"
    assert captured["outcome"]["status"]=="NO_VALIDATED_PLAN" and "view" not in captured["outcome"]
    initial=captured["outcome"]["search_attempts"][0]
    assert initial["observed_candidates"][0]["placed"]==0
    assert next(c["status"] for c in initial["observed_candidates"][0]["checks"] if c["id"]=="GOAL01")=="FAIL"
    runs=[]
    for job in (old["job"],original_job):
        result=solve(port,{"job":job})
        assert result["ok"] and result["units"]==3 and result["target_units"]==4 and result["mass_kg"]=="34.000",result
        bundle,raw=source_bundle(port,result)
        attempts=bundle["search_attempts"]
        assert bundle["job"]==job
        picked={p["uid"] for p in bundle["plan"]["placements"]}
        required_item=next(p for p in bundle["plan"]["placements"] if p["uid"]=="CT-001-001")
        assert "CT-001-001" in picked and len(picked-{"CT-001-001"})==2
        assert required_item["body_size_mm"]==job["cargo_types"][0]["measured_outer_mm"]
        options=used_options(bundle)
        assert options==bundle["solver_options"] and attempts[0]["options"]["time_limit_s"]==15
        assert options["items"][0]["copies_min"]==1 and options["items"][1]["copies_min"]==0
        assert len(bundle["native_certificate"].splitlines())==5,bundle["native_certificate"]
        if job==original_job:
            assert len(attempts)==2 and bundle["selected_search_attempt"]==2
            assert 0<options["time_limit_s"]<15
            assert options["items"][0]["profit"]>3*options["items"][1]["profit"]
            original_items=initial["options"]["items"]
            assert attempts[0]["options"]==initial["options"]
            assert attempts[0]["observed_candidates"][0]["certificate"]==initial["observed_candidates"][0]["certificate"]
            assert next(x["status"] for x in attempts[0]["observed_candidates"][0]["checks"] if x["id"]=="GOAL01")=="FAIL"
            assert all({k:v for k,v in row.items() if k!="profit"}=={k:v for k,v in prior.items() if k!="profit"}
                       for row,prior in zip(options["items"],original_items,strict=True))
            assert options["items"][1]["profit"]==original_items[1]["profit"]
        else:
            assert len(attempts)==1 and bundle["selected_search_attempt"]==1
            assert bundle["solver_options"]==old["solver_options"]
        assert any(candidate["certificate"]==bundle["native_certificate"]
                   for candidate in attempts[bundle["selected_search_attempt"]-1]["observed_candidates"])
        runs.append({"job_hash":job["job_hash"],"job_revision":job["job_revision"],"run_id":result["run_id"],
                     "selected":sorted(picked),"body_mm":required_item["body_size_mm"],"snapshot_sha256":sha(raw),
                     "attempt_budgets_seconds":[attempt["options"]["time_limit_s"] for attempt in attempts],
                     "attempt_native_seconds":[attempt["seconds"] for attempt in attempts],
                     "selected_attempt":bundle["selected_search_attempt"],
                     "profits":[i["profit"] for i in options["items"]],"published_certificate_sha256":sha(bundle["native_certificate"].encode())})
    return runs


def row(sku, dims, qty=1, mass="1.000", required=False):
    return {"sku":sku,"lot":"DATAMOCK-QA","quantity":qty,"length_mm":dims[0],"width_mm":dims[1],
            "height_mm":dims[2],"mass_kg":mass,"max_above_kg":"0.000","required":required}


def check_ranking(port):
    required=row("REQ",(100,100,100),required=True)
    large=row("LARGE",(650,350,260),mass="2.000")
    small=row("SMALL",(120,110,100),qty=2)
    request={"preset":"20DC","payload":"3.000","cargo":[required,large,small],"goal_mode":"BEST_FEASIBLE_PARTIAL"}
    outcomes={}
    for name,data,expected in (
        ("optional_count",request,{"CT-001-001","CT-003-001","CT-003-002"}),
        ("optional_count_reordered",request|{"cargo":[required,small,large]},
         {"CT-001-001","CT-002-001","CT-002-002"}),
        ("optional_nominal",request|{"payload":"2.000","cargo":[required,large|{"mass_kg":"1.000"},small]},
         {"CT-001-001","CT-002-001"}),
        ("legacy_optional_only",request|{"payload":"2.000","cargo":[required|{"required":False},large]},
         {"CT-002-001"}),
        ("legacy_no_stack_alternate",request|{"payload":"2.000","cargo":[required|{"required":False,"quantity":2}]},
         {"CT-001-001","CT-001-002"}),
        ("legacy_all_fit",{"preset":"20DC","payload":"1000.000"},
         {"STACK-A-001","STACK-A-002","STACK-A-003","STACK-B-001","STACK-B-002"}),
    ):
        result=solve(port,data)
        assert result["ok"],(name,result)
        bundle,_=source_bundle(port,result)
        actual={p["uid"] for p in bundle["plan"]["placements"]}
        assert actual==expected,(name,actual,expected)
        if name.startswith("optional_count"):
            assert len(bundle["search_attempts"])==bundle["selected_search_attempt"]==1
            assert "required_bonus" not in bundle["solver_options"]["priority"]
        if name=="legacy_no_stack_alternate":
            assert [r["options"]["objective"] for r in bundle["search_attempts"]]==["Knapsack","OpenDimensionZ"]
        outcomes[name]=sorted(actual)
    for name,data,status in (
        ("required_hard_overweight",request|{"payload":"0.500"},"REQUIRED_CARGO_INFEASIBLE"),
        ("all_optional_too_heavy",request|{"payload":"0.500","cargo":[required|{"required":False},large,small]},
          "NO_VALIDATED_PLAN"),
        ("unknown_stack_strength",request|{"cargo":[required,large|{"max_above_kg":None},small]},"INCOMPLETE"),
    ):
        result=solve(port,data)
        assert not result["ok"] and "view" not in result and result["status"]==status,(name,result)
        outcomes[name]=status
    return outcomes


def check_exact_score(install):
    code = """
import copy,json,sys
sys.path.insert(0,'app')
import container_app as app
import cargo_manifest
L,W,H=app.PRESETS['45HC']['interior_mm']
item=dict(sku='REQUIRED',lot='SYNTHETIC',quantity=99,length_mm=L,width_mm=W,height_mm=H,
    mass_kg='1.000',max_above_kg='0.000',required=True)
job=app.preset_job('45HC','1000.000',[item,dict(item,sku='OPTIONAL',quantity=1,required=False)],
                   'BEST_FEASIBLE_PARTIAL')
options=cargo_manifest.solver_input(job,15)
retry=cargo_manifest.required_retry_options(options,14)
assert 'required_bonus' not in options['priority']
assert retry['time_limit_s']==14
wide=copy.deepcopy(job)
wide['container']['interior_mm']=[25000,25000,25000]
try:
    cargo_manifest.required_retry_options(cargo_manifest.solver_input(wide,15),14)
except ValueError:
    pass
else:
    raise AssertionError('Expected invalid retry precision for internal out-of-contract fixture')
print(json.dumps(retry))
"""
    executable = install/"runtime/python/python.exe"
    env = PORTABLE["ENV"]
    options=json.loads(subprocess.check_output([executable,"-I","-B","-c",code],cwd=install,env=env,timeout=10))
    base_volume=math.prod([13542,2330,2655])
    unboosted=3*base_volume+1
    mandatory,optional=options["items"]
    assert mandatory["copies"]==99 and mandatory["copies_min"]==99 and optional["copies"]==1
    assert optional["profit"]==unboosted and mandatory["profit"]-unboosted > optional["profit"]
    total=sum(i["copies"]*i["profit"] for i in options["items"])
    upper=100*unboosted+99*(100*unboosted+1)
    assert total==upper<2**53 and float(total)==total
    assert all(float(i["profit"])==i["profit"] for i in options["items"])
    return {"eligible_units":100,"required_units":99,"volume_mm3":base_volume,"proof_upper":upper,
            "actual_score":total,"exact_double_limit":2**53,"oversized_internal_vector_refused":True}


def native_worker_pids(install):
    command = """
$qaBase=$env:CVF_PACK_REVIEW_INSTALL
Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -and $_.CommandLine.Contains($qaBase) -and $_.CommandLine.Contains('--worker') } |
    Select-Object -ExpandProperty ProcessId
"""
    ps=Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
    env=PORTABLE["ENV"]|{"CVF_PACK_REVIEW_INSTALL":str(install)}
    result=subprocess.check_output([ps,"-NoProfile","-Command",command],env=env,timeout=7,
                                   creationflags=subprocess.CREATE_NO_WINDOW)
    return [int(line) for line in result.splitlines() if line.strip().isdigit()]


def check_cancellation(port, install, job):
    token=uuid.uuid4().hex
    with ThreadPoolExecutor(max_workers=1) as runner:
        active=runner.submit(solve,port,{"job":job},token)
        before=time.monotonic()
        pids=[]
        while not pids and not active.done() and time.monotonic()-before<8:
            pids=native_worker_pids(install)
        assert pids,"No actual native child observed before requesting cancellation"
        kernel=ctypes.WinDLL("kernel32",use_last_error=True)
        kernel.OpenProcess.restype=wintypes.HANDLE
        kernel.OpenProcess.argtypes=(wintypes.DWORD,wintypes.BOOL,wintypes.DWORD)
        kernel.WaitForSingleObject.argtypes=(wintypes.HANDLE,wintypes.DWORD)
        kernel.CloseHandle.argtypes=(wintypes.HANDLE,)
        handles={pid:kernel.OpenProcess(0x00100000,False,pid) for pid in pids}
        try:
            assert all(handles.values()),handles
            status,body=http(port,"/cancel",{"request_id":token})
            canceled=json.loads(body)
            response=active.result(timeout=15)
            assert status==200 and canceled["run_state"]==response["run_state"]=="CANCELED"
            assert canceled["worker_stopped"] is True and "view" not in response
            assert all(kernel.WaitForSingleObject(handle,5000)==0 for handle in handles.values())
        finally:
            for handle in handles.values():
                if handle:
                    kernel.CloseHandle(handle)
    return {"state":"CANCELED","run_id":response["run_id"],"pids_observed_and_exited":pids,
            "worker_stopped":True,"no_view":True}


def check_timeout_cancel(port, install):
    job=json.loads(TIMEOUT_SAMPLE.read_bytes())["job"]
    cancellation=check_cancellation(port,install,job)
    start=time.monotonic()
    result=solve(port,{"job":job})
    elapsed=round(time.monotonic()-start,3)
    assert result["run_state"]=="TIMEOUT" and elapsed<22.5,result
    timed={"run_state":"TIMEOUT","run_id":result["run_id"],"elapsed_seconds":elapsed,"view":bool(result.get("view"))}
    if result["ok"]:
        bundle,raw=source_bundle(port,result)
        assert bundle["job"]==job and bundle["run"]["run_state"]=="TIMEOUT"
        timed.update(placed=result["units"],snapshot_sha256=sha(raw))
    else:
        assert "view" not in result
    # A normal solve after both terminal states must still use the actual worker.
    recovery=solve(port,{"job":json.loads(FIXTURE_WIDTH300.read_bytes())["job"]})
    assert recovery["ok"] and recovery["units"]==3
    return {"cancel":cancellation,"timeout":timed,"subsequent_normal_solve":recovery["run_id"]}


def main(expected, archive):
    assert sha(archive.read_bytes())==expected
    PORTABLE["extract"].__globals__["ZIP"]=archive
    install=PORTABLE["RUNTIME"]/("Kiểm sửa ca thực nghiệm "+uuid.uuid4().hex[:8])
    manifest=PORTABLE["extract"](install)
    assert sha(archive.read_bytes())==expected
    proof={"archive_sha256":expected,"archive_members":len(manifest["files"])+1,"launcher":{}}
    proof["exact_score"]=check_exact_score(install)
    with PORTABLE["launch"](install,proof["launcher"]) as port:
        proof["same_job_native"]=check_same_job(port)
        proof["ranking_and_failure"]=check_ranking(port)
        proof["lifecycle"]=check_timeout_cancel(port,install)
    print(json.dumps(proof,indent=2),flush=True)


if __name__=="__main__":
    main(sys.argv[1],Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ARCHIVE)
