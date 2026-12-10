"""Independent frozen-snapshot arithmetic and fail-closed row checks."""
import copy, json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "app"))
import container_app as app
import row_margin
def make_case(gap=2):
    width, right = 2400, 17
    rows=[
        {"sku":mode,"lot":"01","quantity":1,"length_mm":400,"width_mm":570,
         "height_mm":200,"mass_kg":"1.000","max_above_kg":"5.000"}
        for mode in ("Nominal","Measured","Conservative")
    ]
    job=app.preset_job("20DC","1000.000",rows)
    job["container"]["interior_mm"]=[1200,width,1000]
    job["container"]["door_aperture_mm"]={"y_min_mm":0,"y_max_mm":width,"z_min_mm":0,"z_max_mm":1000}
    job["policy"]["inter_item_gap_world_mm"]=[2,gap,0]
    job["policy"]["container_clearance_faces_mm"]=[0,0,10,right,0,0]
    types=job["cargo_types"]
    values=[
        ("NOMINAL",570,[2,3,4,7,0,0],[0,0,5,5,0,0],None,15),
        ("MEASURED",580,[2,3,8,3,0,0],[0,0,5,5,0,0],[400,580,200],602),
        ("CONSERVATIVE",580,[2,3,5,5,0,0],[0,0,5,5,0,0],None,1200),
    ]
    positions=[]
    for unit,cargo,descriptor in zip(job["cargo_units"],types,values,strict=True):
        mode,body_y,reserve,bulge,measured,env_y=descriptor
        cargo.update(dimension_mode=mode,physical_bulge_faces_mm=bulge,
                     uncertainty_reserve_faces_mm=reserve,measured_outer_mm=measured)
        positions.append({"uid":unit["uid"],"body_origin_mm":[100, env_y + reserve[2], 0],
                          "body_size_mm":[400,body_y,200],"orientation":"XYZ"})
    seed=json.loads((ROOT / "docs/reviews/cargo-xlsx/desktop-export.json").read_bytes())
    run,plan=seed["run"],seed["plan"]
    plan["placements"]=positions
    plan["unplaced"]=[]
    plan["goal_result"]="ALL_TARGET_UNITS_PLACED"
    bundle={"format":"packing-m1","job":job,"run":run,"plan":plan}
    return rebind(bundle)

def rebind(bundle, check=True):
    j,r,p=(bundle[key] for key in ("job","run","plan"))
    j["job_hash"]=app.checks.digest(j,"Job")
    r["job_ref"]={k:j[k] for k in ("job_id","job_revision","job_hash")}
    p["source"]={**r["job_ref"],"run_id":r["run_id"]}
    if check:
        report=app.checks.computed_check_report(j,p)
        p["checks"]=[{key:val for key,val in row.items() if key!="per_uid"} for row in report.values()]
        p["plan_validation"]=app.checks.reduce_plan_validation(j,report)
        assert p["plan_validation"]=="VALIDATED_DECLARED_CHECKS", {k:v["status"] for k,v in report.items()}
    p["plan_hash"]=app.checks.digest(p,"Plan")
    return bundle

def proj(bundle):
    return row_margin.build_projection(*(bundle[key] for key in ("job","run","plan")),app.checks.digest)
def legacy(name):
    return json.loads((ROOT / "docs/reviews" / name).read_bytes())
def main():
    case=make_case()
    assert proj(case)["source"]["planHash"]==case["plan"]["plan_hash"]
    before=app.canonical(case)
    rows=proj(case)["byUid"]
    uids=case["job"]["goal"]["target_uids"]
    assert set(rows)==set(uids) and rows[uids[0]]==rows[uids[1]]==rows[uids[2]]
    row=rows[uids[0]]
    assert row["status"]=="OK"
    expected={"spanMm":2400,"clearanceMinusMm":10,"clearancePlusMm":17,"usableMm":2373,
              "bodyTotalMm":1730,"reserveTotalMm":32,"minimumGapTotalMm":4,"requiredSpanMm":1766,
              "residualMm":607,"startSlackMm":5,"endSlackMm":593,"internalExtraMm":[4,5]}
    assert all(row[key]==value for key,value in expected.items()),row
    assert [(m["mode"],m["bodyMm"],m["reserveMinusMm"],m["reservePlusMm"]) for m in row["members"]]==[
        ("NOMINAL",570,4,7),("MEASURED",580,8,3),("CONSERVATIVE",580,5,5)]
    assert app.canonical(case)==before
    print("PASS mixed-mode/mixed Y reserve/n-1 gaps, positional and budget identities, immutable projection")
    gap_zero=make_case(gap=0)
    r=proj(gap_zero)["byUid"][uids[1]]
    assert r["minimumGapTotalMm"]==0 and r["residualMm"]==611 and r["internalExtraMm"]==[6,7]
    print("PASS zero min gap retains actual excess")
    exact=make_case()
    exact['job']['container']['interior_mm'][1]=1793
    exact['job']['container']['door_aperture_mm']['y_max_mm']=1793
    for p,shift in zip(exact["plan"]["placements"],[5,9,14]):
        p["body_origin_mm"][1]-=shift
    rebind(exact)
    row=proj(exact)["byUid"][uids[1]]
    assert row["status"]=="OK" and row["residualMm"]==row["startSlackMm"]==row["endSlackMm"]==0 and row["internalExtraMm"]==[0,0]
    print("PASS exact zero is an identified row, not unavailable")
    legacy_m1=legacy("m1-integration/export.json")
    r=proj(legacy_m1)["byUid"]
    assert r["STACK-A-001"]["uids"]==["STACK-A-001","STACK-B-002"] and r["STACK-A-001"]["residualMm"]==18
    assert r["STACK-A-002"]["uids"]==["STACK-A-002"] and r["STACK-A-002"]["residualMm"]==460
    print("PASS legacy stacked exact row and distinct adjacent layer")
    legacy_xlsx=legacy("cargo-xlsx/desktop-export.json")
    r=proj(legacy_xlsx)["byUid"]
    assert r["CT-001-001"]["reasonCode"]==r["CT-002-001"]["reasonCode"]=="AMBIGUOUS_CORRIDOR"
    assert r["CT-001-002"]["residualMm"]==1930
    print("PASS unselected positive-area corridor interference and distinct adjacent X row")
    partial=legacy("single-container-partial/desktop-partial.json")
    r=proj(partial)["byUid"]
    assert set(r)=={"CT-001-001","CT-001-002"} and all(x["residualMm"]==1930 for x in r.values())
    print("PASS unplaced UID excluded from identified group")
    bad=copy.deepcopy(case)
    bad["plan"]["source"]["job_revision"]+=1
    assert proj(bad)["reasonCode"]=="SOURCE_MISMATCH"
    bad=copy.deepcopy(case)
    bad["plan"]["placements"][0]["body_origin_mm"][1]+=1
    assert proj(bad)["reasonCode"]=="SOURCE_MISMATCH"
    print("PASS mismatched source and unauthenticated placement change")
    for name, mutate, expected in (
        ("declared zone unsupported",lambda b:b["job"]["container"].update(restricted_zones=[{"unknown":True}]),"UNSUPPORTED_GEOMETRY"),
        ("unknown reserve",lambda b:b["job"]["cargo_types"][0].pop("uncertainty_reserve_faces_mm"),"INVALID_GEOMETRY"),
        ("unknown gap",lambda b:b["job"]["policy"].pop("inter_item_gap_world_mm"),"INVALID_GEOMETRY"),
        ("non-XYZ orientation",lambda b:b["plan"]["placements"][0].update(orientation="XZY"),"UNSUPPORTED_GEOMETRY"),
        ("unknown mode",lambda b:b["job"]["cargo_types"][0].update(dimension_mode="UNSUPPORTED"),"UNSUPPORTED_GEOMETRY"),
        ("zero/negative span",lambda b:b["job"]["container"]["interior_mm"].__setitem__(1,0),"INVALID_GEOMETRY"),
        ("wall bounds violation",lambda b:b["job"]["policy"]["container_clearance_faces_mm"].__setitem__(2,16),"INVALID_GEOMETRY"),
        ("overlap",lambda b:b["plan"]["placements"][1]["body_origin_mm"].__setitem__(1,590),"INVALID_GEOMETRY"),
        ("missing UID",lambda b:b["plan"]["placements"].pop(),"INVALID_GEOMETRY"),
        ("duplicate UID",lambda b:b["plan"]["placements"][0].update(uid=uids[1]),"INVALID_GEOMETRY"),
        ("canceled Run",lambda b:b["run"].update(run_state="CANCELED"),"SOURCE_MISMATCH"),
    ):
        bad=copy.deepcopy(case)
        mutate(bad)
        rebind(bad,check=False)
        result=proj(bad)
        assert result.get("reasonCode")==expected,(name,result)
        print("PASS",name,result["reasonCode"])


if __name__ == '__main__':
    main()

