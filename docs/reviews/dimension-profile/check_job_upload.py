"""Independent raw Job inspection, editing/reopen and legacy spreadsheet import via Edge."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'reference/handoff-v4.3.1/qa'))
from check_handoff import digest as source_digest
VENV=ROOT/".cvf/runtime/m1-native/venv/Scripts/python.exe"
LEGACY=ROOT/"docs/reviews/cargo-xlsx/desktop-export.json"
XLSX=ROOT/"app/mau-danh-sach-kien.xlsx"
CSV=ROOT/"docs/reviews/cargo-csv/mau-danh-sach-kien.csv"

@contextmanager
def app():
    with subprocess.Popen([str(VENV),"-B","app/container_app.py","--no-browser"],stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL,text=True,cwd=ROOT) as child:
        try:
            yield child.stdout.readline().strip()
        finally:
            child.terminate()
            child.wait(timeout=5)

def field(row,key):
    return row.locator(f'[data-field="{key}"]')

def set_file(page,selector,filename,raw):
    page.locator(selector).set_input_files({"name":filename,"mimeType":"application/json","buffer":raw})

def solve_and_download(page):
    page.locator("#solve").click()
    page.wait_for_function("!document.getElementById('viewer').hidden",timeout=30000)
    viewer=page.frame_locator("#viewer")
    viewer.locator("#count").wait_for()
    with page.expect_download() as event:
        viewer.locator("#json").click()
    return event.value.path().read_bytes()

def inspect_setting(page, mode):
    rows=page.locator("#cargoRows > .cargo-row")
    assert rows.count() == 2
    assert [field(rows.nth(i),"dimension_mode").input_value() for i in (0,1)]==[mode,"MEASURED"]
    assert [field(rows.first,key).input_value() for key in ("length_mm","width_mm","height_mm")]==["500","400","300"]
    assert [rows.first.locator(f'[data-face="{i}"]').input_value() for i in range(6)]==["1","2","3","4","5","6"]

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge",headless=True)
        page=browser.new_page(viewport={"width":390,"height":844})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        with app() as url:
            page.goto(url,wait_until="networkidle")
            page.locator("#planFile").set_input_files(str(LEGACY))
            page.wait_for_function("!document.getElementById('viewer').hidden")
            row=page.locator("#cargoRows > .cargo-row").first
            field(row,"dimension_mode").select_option("CONSERVATIVE")
            assert page.locator("#viewer").is_hidden()
            assert all(row.locator(f'[data-face="{i}"]').input_value()=="" for i in range(6))
            for i,val in enumerate(("1","2","3","4","5","6")):
                row.locator(f'[data-face="{i}"]').fill(val)
            assert "503 \u00d7 407 \u00d7 311" in row.locator(".bodyPreview").inner_text()
            initial=solve_and_download(page)
            bundle=json.loads(initial)
            job=bundle["job"]
            run=bundle["run"]["run_id"]
            assert all(t["measurement_source"]["kind"]=="DECLARED" for t in job["cargo_types"])
        with app() as url:
            page.goto(url,wait_until="networkidle")
            set_file(page,"#planFile","snapshot.json",initial)
            page.wait_for_function("!document.getElementById('viewer').hidden")
            assert page.frame_locator("#viewer").locator("#run-id").inner_text()==run
            inspect_setting(page, "CONSERVATIVE")
            with page.expect_download() as event:
                page.frame_locator("#viewer").locator("#json").click()
            assert event.value.path().read_bytes()==initial
            print("PASS conservative snapshot fresh-server reopen restores mode, all six faces, and byte-exact JSON")
            raw=json.dumps(job,ensure_ascii=False).encode()
            set_file(page,"#jobFile","job.json",raw)
            page.wait_for_function("document.getElementById('status').textContent.includes('Job.')")
            inspect_setting(page,"CONSERVATIVE")
            repeated=solve_and_download(page)
            repeated_bundle=json.loads(repeated)
            assert repeated_bundle["job"]==job
            assert repeated_bundle["run"]["run_id"]!=run
            print("PASS standalone raw Job upload restores full profile and same canonical Job runs as new attempt")
            row=page.locator("#cargoRows > .cargo-row").first
            row.locator('[data-face="0"]').fill("2")
            assert page.locator("#viewer").is_hidden()
            changed=json.loads(solve_and_download(page))
            assert changed["job"]["job_hash"] != job["job_hash"]
            assert changed["job"]["cargo_types"][0]["physical_bulge_faces_mm"] == [2,2,3,4,5,6]
            assert changed["plan"]["placements"][0]["body_size_mm"] == [504,407,311]
            print("PASS a face-only edit of uploaded Job clears current result and re-solves with newly frozen BODY")
            bad=json.loads(raw)
            bad["cargo_types"][0]["uncertainty_reserve_faces_mm"]=[0,0,1,0,0,0]
            bad["job_hash"]=source_digest(bad,"Job")
            set_file(page,"#jobFile","invalid-reserve-job.json",json.dumps(bad).encode())
            page.wait_for_function("!document.getElementById('solve').disabled")
            text=page.locator("#status").inner_text()
            assert "không" in text or "chưa" in text, text
            assert row.locator('[data-face="0"]').input_value()=="2"
            print("PASS payload with internally consistent Job hash but unsupported reserve was rejected before changing editor")
            imported=[]
            for format,path in (("Csv",CSV),("Xlsx",XLSX)):
                page.locator(f"#cargo{format}File").set_input_files(str(path))
                page.wait_for_function("document.getElementById('cargoCsvStatus').textContent.includes('nhập 1 dòng')")
                assert field(page.locator("#cargoRows > .cargo-row").first,"dimension_mode").input_value()=="MEASURED"
                imported.append(json.loads(solve_and_download(page))["job"])
            assert imported[0]==imported[1]
            print("PASS older eight-column CSV and XLSX remain measured and same frozen result identity")
        assert not errors,errors
        browser.close()
    print("Conservative Run",run,"SHA",hashlib.sha256(initial).hexdigest())


if __name__ == '__main__':
    main()

