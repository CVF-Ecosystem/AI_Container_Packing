"""Review the exact Windows package using genuine local CAS, solver and archive endpoints."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import runpy
import sys
import tempfile
from threading import Barrier
import uuid
import zipfile

from openpyxl import load_workbook

from independent_measurements import verify as verify_measurements


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PACKAGE = ROOT / "release/Container-Lab-MVP-Windows-x64.zip"
PORTABLE = runpy.run_path(str(HERE.parent / "windows-offline/check_portable.py"))
CORE = runpy.run_path(str(ROOT / "reference/handoff-v4.3.1/qa/check_handoff.py"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def http(port, path, body=None, code=200, token=None):
    headers = {"Origin": f"http://127.0.0.1:{port}", "Content-Type": "application/json"}
    if token:
        headers["X-Solve-ID"] = token
    payload = body if body is None or isinstance(body, bytes) else canonical(body)
    status, data = PORTABLE["request"](port, path, payload, headers)
    if code is not None:
        assert status == code, (path, status, data[:600])
    return status, data


def jf(port, path, body=None, code=200, token=None):
    status,data = http(port,path,body,code,token)
    return status,json.loads(data)


def seed_job(port):
    return jf(port, "/job/active")[1]


def write(port, base, candidate, code=200):
    return jf(port,"/job/commit",{"expected":base,"candidate":candidate},code)


def variant(name, payload="1000.000"):
    return {"preset":"20DC","payload":payload,
            "cargo":[dict(sku=name,lot="L-0001",quantity=1,length_mm=400,width_mm=300,height_mm=200,
                          mass_kg="7.500",max_above_kg="0.000")]}


def leaf_status(port):
    return seed_job(port)["expected"]


def safe_manifest(path, expected_hash, target):
    contents = path.read_bytes()
    assert sha(contents)==expected_hash
    with zipfile.ZipFile(io.BytesIO(contents)) as archive:
        entries = archive.namelist()
        manifest = json.loads(archive.read("PACKAGE-MANIFEST.json"))
        assert len({n.casefold() for n in entries})==len(entries) and set(entries)==set(manifest["files"])|{"PACKAGE-MANIFEST.json"}
        for name in entries:
            path = PurePosixPath(name)
            assert not path.is_absolute() and path.parts and ".." not in path.parts and "\\" not in name and ":" not in name
            assert not set(path.parts).intersection({".git",".env","local-runs","evidence"})
            out = target.joinpath(*path.parts).resolve()
            assert out.is_relative_to(target)
            data = archive.read(name)
            if name != "PACKAGE-MANIFEST.json":
                assert manifest["files"][name]=={"bytes":len(data),"sha256":sha(data)}
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(data)
        assert {"app/active_job.py","app/select_measurements.py","app/measurement_profile.py"} <= set(entries)
    assert not (target / "app/local-runs").exists()
    return manifest


def hashes(folder):
    return {p.name:sha(p.read_bytes()) for p in folder.glob("*.json")}


def verify_real_cas(port_a, port_b, storage):
    base = leaf_status(port_a)
    assert leaf_status(port_b)==base
    ready = Barrier(2)

    def race(port, name):
        ready.wait(timeout=4)
        return write(port,base,variant(name),code=None)

    with ThreadPoolExecutor(max_workers=2) as workers:
        a=workers.submit(race,port_a,"CAS-A")
        b=workers.submit(race,port_b,"CAS-B")
        replies=[a.result(timeout=12),b.result(timeout=12)]
    assert sorted(r[0] for r in replies)==[200,409],replies
    success=next(r[1] for r in replies if r[0]==200)
    conflict=next(r[1] for r in replies if r[0]==409)
    assert conflict["code"]=="STALE_PROPOSAL"
    winner=success["expected"]
    assert winner["job_revision"]==base["job_revision"]+1
    assert winner==leaf_status(port_a)==leaf_status(port_b)
    before=hashes(storage)
    assert len(before)==2,before
    assert all(write(port_a, winner|{field:value}, variant("UNSAVED"), code=409)[1]["code"]=="STALE_PROPOSAL"
               for field,value in [("job_id","DIFFERENT"),("job_revision",winner["job_revision"]+1),("job_hash","0"*64)])
    assert seed_job(port_b)==success and hashes(storage)==before
    assert write(port_b,winner,{"job":success["job"]})[1]==success
    assert hashes(storage)==before
    changed=deepcopy(success["job"])
    changed["container"]["payload_kg"]="1001.000"
    changed["job_hash"]=CORE["digest"](changed,"Job")
    assert changed["job_hash"]!=winner["job_hash"]
    assert jf(port_a,"/job/inspect",changed,code=409)[1]["code"]=="IMPORT_REVISION_CONFLICT"
    assert write(port_b,winner,{"job":changed},code=409)[1]["code"]=="IMPORT_REVISION_CONFLICT"
    assert write(port_b,winner,variant("INVALID INPUT",""),code=400)[1]["error"]
    assert jf(port_b,"/cargo/import-xlsx",b"not an Excel workbook",code=400)[1]["error"]
    assert jf(port_b,"/job/commit",b" "*200001,code=400)[1]["error"]
    assert hashes(storage)==before and winner==leaf_status(port_b)
    staged = jf(port_a,"/cargo/import-csv",
        b"sku,lot,quantity,length_mm,width_mm,height_mm,mass_kg,max_above_kg\nSTAGED,001,1,340,270,200,5,0\n")[1]["rows"]
    assert hashes(storage)==before and winner==leaf_status(port_b)
    newer=write(port_b,winner,variant("SAVED AFTER STAGE"))[1]
    assert newer["expected"]["job_revision"]==winner["job_revision"]+1
    after=hashes(storage)
    assert write(port_a,winner,variant("UNSAVED")|{"cargo":staged},code=409)[1]["code"]=="STALE_PROPOSAL"
    assert after==hashes(storage) and seed_job(port_b)==newer
    return {"race_http":[s for s,_ in replies],"before":base,"winner":winner,"winner_files":before,
            "after_staging":newer["expected"],"final_files":after,"invalid_and_canceled_stage_unchanged":True,
            "id_revision_hash_isolated_conflicts":3,"duplicate_noop":True,"divergent_same_identity_import":"409"}


def solve(port, job):
    result=jf(port,"/solve",{"job":job},token=uuid.uuid4().hex)[1]
    assert result["ok"],result
    raw=http(port,result["view"].replace("/view/","/snapshot/"))[1]
    bundle=json.loads(raw)
    assert sha(raw)==result["view"].rsplit("/",1)[-1]
    plan=bundle["plan"]
    assert plan["source"]["run_id"]==bundle["run"]["run_id"]==result["run_id"]
    assert bundle["job"]==job
    assert plan["plan_hash"]==CORE["digest"](plan,"Plan")
    statuses=CORE["computed_checks"](job,plan)
    assert all(statuses[key]=="PASS" for key in job["policy"]["required_checks"])
    return result,bundle,raw


def verify_packaged_integration(port, measured, active):
    job=json.loads(Path(measured["output_job"]).read_bytes())
    imported=write(port,active,{"job":job})[1]
    outcome,bundle,raw=solve(port,imported["job"])
    assert bundle["job"]["cargo_types"][0]["measurement_source"]["kind"]=="SYNTHETIC"
    assert bundle["plan"]["placements"][0]["body_size_mm"]==[472,310,262]
    assert "SYNTHETIC" in " ".join(bundle["plan"]["disclosure"])
    observed_id=bundle["job"]["cargo_units"][0]["uid"]
    report = http(port,outcome["view"].replace("/view/","/plan-xlsx/"))[1]
    with load_book(report) as sheet:
        observed = next(r for r in sheet.iter_rows(min_row=4,values_only=True) if r[0]==observed_id)
        assert observed[24].startswith("SYNTHETIC · selection-sha256:")
        assert observed[10:13]==(472,310,262)
    old=leaf_status(port)
    req=dict(sku="REQUIRED",lot="LREQ",quantity=1,length_mm=100,width_mm=100,height_mm=100,
             mass_kg="1.000",max_above_kg="0.000",required=True,uncertainty_reserve_faces_mm=[1,3,2,4,0,0])
    opt=dict(sku="OPTION",lot="OPT",quantity=1,length_mm=600,width_mm=500,height_mm=400,
             mass_kg="2.000",max_above_kg="0.000")
    request=variant("unused","2.000")|{"cargo":[req,opt],"goal_mode":"BEST_FEASIBLE_PARTIAL"}
    frozen=write(port,old,request)[1]["job"]
    partial,bundle,packed=solve(port,frozen)
    required=bundle["plan"]["placements"][0]
    assert required["uid"]=="CT-001-001" and required["body_size_mm"]==[100,100,100]
    assert bundle["plan"]["goal_result"]=="REQUIRED_PLACED_PARTIAL"
    assert required["body_origin_mm"][0]>=1 and required["body_origin_mm"][1]>=2 and required["body_origin_mm"][2]==0
    item=bundle["solver_options"]["items"][0]
    assert item["size_mm"]==[106,108,100] and item["copies_min"]==1
    assert {u["uid"] for u in bundle["plan"]["unplaced"]}=={"CT-002-001"}
    report=http(port,partial["view"].replace("/view/","/plan-xlsx/"))[1]
    with load_book(report) as sheet:
        rows=list(sheet.iter_rows(min_row=4,values_only=True))
        assert rows[0][4]=="Có" and rows[0][-1]=="1 / 3 / 2 / 4"
        assert rows[1][4]=="Tùy chọn" and rows[1][10:17]==(None,)*7
    without_required=deepcopy(request)
    del without_required["cargo"][0]["required"]
    legacy_goal=write(port,leaf_status(port),without_required)[1]["job"]
    _,legacy,_=solve(port,legacy_goal)
    assert [p["uid"] for p in legacy["plan"]["placements"]]==["CT-002-001"]
    over=deepcopy(request)
    over["cargo"][0]["width_mm"]=2330
    bad=write(port,leaf_status(port),over)[1]["job"]
    rejected=jf(port,"/solve",{"job":bad},token=uuid.uuid4().hex)[1]
    assert not rejected["ok"] and "view" not in rejected and rejected["status"]=="REQUIRED_CARGO_INFEASIBLE"
    invalid=deepcopy(request)
    invalid["cargo"][0]["uncertainty_reserve_faces_mm"][4]=1
    assert write(port,leaf_status(port),invalid,code=400)[1]["error"]
    return {"measurement_run":outcome["run_id"],"measurement_snapshot_sha256":sha(raw),
            "partial_run":partial["run_id"],"partial_snapshot_sha256":sha(packed),"reserve_mm":[1,3,2,4,0,0],
            "solver_size_mm":item["size_mm"],"body_mm":required["body_size_mm"],"body_origin_mm":required["body_origin_mm"],
            "required_selected_over_larger_optional":True,"legacy_optional_prefers_larger":True,
            "required_envelope_outside_blocks_solve":True,"z_reserve_rejected":True}, raw


class load_book:
    def __init__(self, data):
        self.book=load_workbook(io.BytesIO(data),read_only=True,data_only=False,keep_links=True)
    def __enter__(self):
        assert not self.book._external_links
        assert all(cell.data_type!="f" for sheet in self.book for row in sheet.rows for cell in row)
        return self.book.worksheets[1]
    def __exit__(self, *_):
        self.book.close()


def main(expected):
    root=Path(tempfile.mkdtemp(prefix="Kiểm gói đo đạc ",dir=PORTABLE["RUNTIME"])).resolve()
    install=root/"Cài đặt mới"
    manifest=safe_manifest(PACKAGE,expected,install)
    evidence={"package_sha256":expected,"members":len(manifest["files"])+1,
              "extract":str(install),"startup":{},"peer":{},"restarted":{}}
    output=root/"Hồ sơ số đo"
    output.mkdir()
    evidence["measurement"]=verify_measurements(install,install/"runtime/python/python.exe",output)
    with PORTABLE["launch"](install,evidence["startup"]) as a:
        with PORTABLE["launch"](install,evidence["peer"]) as b:
            storage=install/"app/local-runs/inputs"
            evidence["cas"]=verify_real_cas(a,b,storage)
            evidence["integration"],raw=verify_packaged_integration(a,evidence["measurement"],
                                                                      evidence["cas"]["after_staging"])
            current=seed_job(b)
            active_files=hashes(storage)
    with PORTABLE["launch"](install,evidence["restarted"]) as a:
        assert current==seed_job(a) and hashes(storage)==active_files
        reopened=jf(a,"/reopen",raw)[1]
        assert http(a,reopened["view"].replace("/view/","/snapshot/"))[1]==raw
        evidence["restarted"]["job_persisted"]=True
        evidence["restarted"]["prior_plan_exact_bytes"]=True
    print(json.dumps(evidence,indent=2),flush=True)


if __name__=="__main__":
    main(sys.argv[1])
