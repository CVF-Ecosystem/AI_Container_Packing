"""Independent native dimension profiles, validation and legacy identity checks."""
from copy import deepcopy
import hashlib
import json
from math import prod
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"app"))
import container_app as app
import cargo_csv
import cargo_manifest
import cargo_xlsx
import row_margin

NOMINAL="NOMINAL"
OUTER="MEASURED"
CONSERVATIVE="CONSERVATIVE"
ALL="CAN_ALL_FIT"
PARTIAL="BEST_FEASIBLE_PARTIAL"
FACE_KEY="physical_bulge_faces_mm"
MODE_KEY="dimension_mode"
FACES=[2,3,4,5,6,7]

def row(sku="BOX", dim=(500,400,300), kg="10.000", quantity=1, above="0.000", mode=None, faces=None):
    item=dict(sku=sku,lot="LOT-01",quantity=quantity,length_mm=dim[0],width_mm=dim[1],height_mm=dim[2],
              mass_kg=kg,max_above_kg=above)
    if mode is not None:
        item[MODE_KEY]=mode
    if faces is not None:
        item[FACE_KEY]=faces
    return item

def frozen(rows, payload="1000.000", goal=ALL):
    return app.preset_job("20DC",payload,rows,goal)

def run_checked(job, expected_uids):
    result=app.run_job(job)
    assert result["ok"], result.get("status")
    bundle=result["bundle"]
    plan=bundle["plan"]
    assert app.checks.digest(job,"Job")==job["job_hash"]==plan["source"]["job_hash"]==bundle["run"]["job_ref"]["job_hash"]
    assert app.checks.digest(plan,"Plan")==plan["plan_hash"]
    assert plan["source"]["run_id"]==bundle["run"]["run_id"]
    checks=app.checks.computed_checks(job,plan)
    assert len(job["policy"]["required_checks"])==11
    assert all(checks[key]=="PASS" for key in job["policy"]["required_checks"])
    assert set(expected_uids)=={p["uid"] for p in plan["placements"]}
    assert bundle["solver_options"]["bin_copies"]==1
    assert bundle["solver_options"]["canonical_job_sha256"]==hashlib.sha256(app.canonical(job)).hexdigest()
    return bundle

def main():
    old_path=ROOT/"docs/reviews/cargo-xlsx/desktop-export.json"
    old=json.loads(old_path.read_bytes())
    old_job=old["job"]
    assert app.canonical(old_job)==app.canonical(frozen(old["cargo_rows"]))
    explicit_legacy=[dict(x, **{MODE_KEY:OUTER, FACE_KEY:[0]*6}) for x in old["cargo_rows"]]
    assert app.canonical(old_job)==app.canonical(frozen(explicit_legacy))
    partial=json.loads((ROOT/"docs/reviews/single-container-partial/desktop-partial.json").read_bytes())
    assert app.canonical(partial["job"])==app.canonical(frozen(partial["cargo_rows"],"20.000",PARTIAL))
    assert cargo_csv.read_manifest(cargo_csv.TEMPLATE)==cargo_xlsx.read_manifest((ROOT/"app/mau-danh-sach-kien.xlsx").read_bytes())
    print("PASS old measured legacy all-fit/partial byte identity, explicit zero/default equivalence, CSV and XLSX parity")

    mixed=[
        row("M",mode=OUTER,faces=[0]*6),
        row("N",dim=(301,201,101),mode=NOMINAL),
        row("C",dim=(402,302,202),mode=CONSERVATIVE,faces=FACES),
    ]
    job=frozen(mixed)
    types=job["cargo_types"]
    assert [r["dimension_mode"] for r in types]==[OUTER,NOMINAL,CONSERVATIVE]
    assert all(t["measurement_source"]["kind"]=="DECLARED" and t["uncertainty_reserve_faces_mm"]==[0]*6 for t in types)
    assert [app.checks.body_local(t) for t in types]==[[500,400,300],[301,201,101],[407,311,215]]
    assert types[0]["measured_outer_mm"]==[500,400,300]
    assert all(t.get("measured_outer_mm") is None for t in types[1:])
    bundle=run_checked(job,job["goal"]["target_uids"])
    options={i["cargo_type_id"]:i["size_mm"] for i in bundle["solver_options"]["items"]}
    assert list(options.values())==[[502,402,300],[303,203,101],[409,313,215]]
    assert [p["body_size_mm"] for p in bundle["plan"]["placements"]]==[[500,400,300],[301,201,101],[407,311,215]]
    assert sum(prod(p["body_size_mm"]) for p in bundle["plan"]["placements"])==93_324_656
    assert frozen(cargo_manifest.rows_from_job(job))==job
    change_faces=deepcopy(mixed)
    change_faces[2][FACE_KEY]=[3,2,4,5,6,7]
    same_body=frozen(change_faces)
    assert app.checks.body_local(same_body["cargo_types"][2])==[407,311,215]
    assert (same_body["job_id"],same_body["job_hash"])!=(job["job_id"],job["job_hash"])
    assert same_body["cargo_types"][2]["profile_revision"]!=types[2]["profile_revision"]
    plain=frozen([row("COPY",mode=NOMINAL)])
    physical=frozen([row("COPY",mode=CONSERVATIVE,faces=[0]*6)])
    assert (plain["job_id"],plain["job_hash"],plain["cargo_types"][0]["profile_revision"])!=(physical["job_id"],physical["job_hash"],physical["cargo_types"][0]["profile_revision"])
    print("PASS all three in each row, volume+certificate BODY, asymmetric axes including Z, reversible rows, face-only and mode-only lineage/profile revision")

    hazard=row("LONG",dim=(5865,400,300),mode=CONSERVATIVE,faces=[2,2,0,0,0,0])
    normal=row("SMALL",dim=(100,100,100),mode=NOMINAL)
    failed=app.run_job(frozen([hazard,normal]))
    assert not failed["ok"] and failed["status"]=="ITEM_OUT_OF_BOUNDS" and "bundle" not in failed
    job=frozen([hazard,normal],goal=PARTIAL)
    subset=run_checked(job,{"CT-002-001"})
    assert subset["plan"]["unplaced"]==[{"uid":"CT-001-001","reason_code":"ITEM_OUT_OF_BOUNDS"}]
    assert subset["solver_options"]["items"][0]["cargo_type_id"]=="CT-002"
    print("PASS bulge-only oversize enforced in all-fit and exact partial exclusion")

    compete=[row("BIG-BODY",dim=(90,90,90),kg="1.000",mode=CONSERVATIVE,faces=[20]*6),
             row("BIG-NOMINAL",dim=(100,100,100),kg="1.000",mode=NOMINAL)]
    job=frozen(compete,"1.000",PARTIAL)
    ranked=run_checked(job,{"CT-002-001"})
    assert ranked["plan"]["unplaced"]==[{"uid":"CT-001-001","reason_code":"UNKNOWN"}]
    assert ranked["solver_options"]["items"][1]["profit"]>ranked["solver_options"]["items"][0]["profit"]
    print("PASS nominal volume wins same-count ranking over larger physical BODY")

    margin_job=frozen([mixed[2]])
    margin_bundle=run_checked(margin_job,{"CT-001-001"})
    projection=row_margin.build_projection(margin_job,margin_bundle["run"],margin_bundle["plan"],app.checks.digest)
    xy=projection["byUid"]["CT-001-001"]
    assert xy["bodyTotalMm"]==311 and xy["reserveTotalMm"]==0 and xy["residualMm"]==2019
    print("PASS selected one-row margin uses physical BODY and keeps reserve separate")

    unknown=app.run_job(frozen([row(above=None,mode=CONSERVATIVE,faces=FACES)],goal=PARTIAL))
    assert not unknown["ok"] and unknown["status"]=="INCOMPLETE" and unknown["checks"]==[{"id":"S02","status":"NOT_CHECKED"}]
    print("PASS unknown S02 retained, no published PLAN")
    for name, invalid in (
        ("zero nominal",row(dim=(0,400,300),mode=NOMINAL)),
        ("negative face",row(mode=CONSERVATIVE,faces=[-1,0,0,0,0,0])),
        ("fraction face",row(mode=CONSERVATIVE,faces=[0.5,0,0,0,0,0])),
        ("boolean face",row(mode=CONSERVATIVE,faces=[True,0,0,0,0,0])),
        ("missing face array",row(mode=CONSERVATIVE)),
        ("5 face entries",row(mode=CONSERVATIVE,faces=[0]*5)),
        ("face over 100000",row(mode=CONSERVATIVE,faces=[100001,0,0,0,0,0])),
        ("BODY over 100000",row(dim=(100000,400,300),mode=CONSERVATIVE,faces=[0,1,0,0,0,0])),
        ("nonconservative bulge",row(mode=OUTER,faces=FACES)),
        ("unsupported mode",row(mode="UNKNOWN")),
        ("external reserve field",{**row(mode=CONSERVATIVE,faces=FACES),"uncertainty_reserve_faces_mm":[0,0,0,1,0,0]}),
        ("101 cartons",row(quantity=101,mode=CONSERVATIVE,faces=FACES)),
    ):
        try: frozen([invalid])
        except ValueError: print("PASS rejected",name)
        else: raise AssertionError(name)
    assert len(frozen([row(quantity=100, mode=CONSERVATIVE,faces=FACES)])["cargo_units"])==100
    print("PASS 100 unit bound")


if __name__ == '__main__':
    main()

