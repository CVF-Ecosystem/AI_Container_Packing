"""Finite editable manifest UI regression, including a fresh 100-unit native run."""
import csv, io, json, os, subprocess, hashlib
from contextlib import contextmanager
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
PYTHON=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe'
OLD=(ROOT/'docs/reviews/iso-presets/20DC.json')
LEGACY=(ROOT/'docs/reviews/m1-integration/export.json')
@contextmanager
def app():
    with subprocess.Popen([str(PYTHON),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
        try:
            url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:'),url
            yield url
        finally:
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
def row(page,n,values):
    item=page.locator('#cargoRows > .cargo-row').nth(n)
    for k,v in values.items():item.locator('[data-field="'+k+'"]').fill(str(v))
def wait_view(page):
    page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000)
    view=page.frame_locator('#viewer');view.locator('#count').wait_for(timeout=15000);return view
def upload(page,data):page.locator('#planFile').set_input_files({'name':'plan.json','mimeType':'application/json','buffer':data})
def base(page,url):
    page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('1000');page.select_option('#cargoMode','custom')
def solve(page):page.locator('#solve').click()
def wait_status(page):page.wait_for_timeout(600);return page.locator('#status').inner_text()
def main():
    results=[];errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True)
        for label,w,h in [('desktop',1440,960),('phone',390,844)]:
            page=browser.new_page(viewport={'width':w,'height':h});page.on('pageerror',lambda e:errors.append(str(e)))
            with app() as url:
                base(page,url)
                good={'sku':'TEST-A','lot':'LOT-A','quantity':'2','length_mm':'500','width_mm':'400','height_mm':'300','mass_kg':'10','max_above_kg':'0'}
                row(page,0,good)
                page.locator('#addCargoRow').click();row(page,1,{'sku':'TEST-A','lot':'LOT-B','quantity':'1','length_mm':'400','width_mm':'300','height_mm':'200','mass_kg':'12','max_above_kg':'20'})
                page.screenshot(path=OUT/(label+'-before.png'),full_page=True)
                solve(page);v=wait_view(page);assert '3/3' in page.locator('#status').inner_text()
                v.locator('#count').wait_for();page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
                downloads={}
                for typ in ('json','csv'):
                    with page.expect_download() as event:v.locator('#'+typ).click()
                    downloads[typ]=event.value.path().read_bytes()
                b=json.loads(downloads['json']);j=b['job'];p=b['plan'];run=b['run']
                assert len(p['placements'])==3 and not p['unplaced']
                assert all(x['status']=='PASS' for x in p['checks'] if x['required'])
                assert p['source']['job_hash']==j['job_hash'] and p['source']['run_id']==run['run_id']
                assert len({u['uid'] for u in j['cargo_units']})==3
                assert {t['lot'] for t in j['cargo_types']}=={'LOT-A','LOT-B'}
                csvrows=list(csv.DictReader(io.StringIO(downloads['csv'].decode('utf-8-sig'))));assert len(csvrows)==3
                assert {x['UID'] for x in csvrows}=={x['uid'] for x in p['placements']}
                assert all(x['Run_ID']==run['run_id'] and x['Plan_hash']==p['plan_hash'] for x in csvrows)
                if label=='desktop':
                    (OUT/'manifest-export.json').write_bytes(downloads['json']);(OUT/'manifest-export.csv').write_bytes(downloads['csv'])
                row(page,0,{'quantity':'1'});assert page.locator('#viewer').is_hidden()
                row(page,0,{'max_above_kg':''});solve(page);s=wait_status(page);assert page.locator('#viewer').is_hidden(),s
                assert any(x in s.lower() for x in ['chưa','thiếu','incomplete','không']),s
                row(page,0,{'max_above_kg':'0'});row(page,1,{'quantity':'100'});solve(page);s=wait_status(page);assert page.locator('#viewer').is_hidden(),s
                for field,bad in [('quantity','0'),('quantity','1.5'),('length_mm','0'),('mass_kg','NaN')]:
                    row(page,1,{'quantity':'1'});row(page,0,{field:bad});solve(page);s=wait_status(page);assert page.locator('#viewer').is_hidden(),(field,s);row(page,0,good)
                page.locator('#payload').fill('10');solve(page);s=wait_status(page);assert page.locator('#viewer').is_hidden(),s
                page.locator('#payload').fill('1000');row(page,0,{'length_mm':'100000'});solve(page);s=wait_status(page);assert page.locator('#viewer').is_hidden(),s
                results.append({'viewport':label,'three_cartons_run':run['run_id'],'job_hash':j['job_hash'],'plan_hash':p['plan_hash'],'json_sha256':hashlib.sha256(downloads['json']).hexdigest(),'passed':True})
            with app() as url:
                page.goto(url,wait_until='networkidle');upload(page,downloads['json']);v=wait_view(page);assert v.locator('#run-id').inner_text()==run['run_id']
                for old in (OLD,LEGACY):upload(page,old.read_bytes());wait_view(page)
                bad=json.loads(downloads['json']);bad['plan']['placements'][0]['body_origin_mm'][0]+=1;upload(page,json.dumps(bad).encode());page.wait_for_function("document.querySelector('#status').textContent.includes('không khớp')");assert page.locator('#viewer').is_hidden()
            page.close()
        # Native upper bound: one row, 100 distinct required cartons, actual solver and validator.
        page=browser.new_page(viewport={'width':1440,'height':960})
        with app() as url:
            base(page,url);row(page,0,{'sku':'TINY','lot':'HUNDRED','quantity':'100','length_mm':'100','width_mm':'100','height_mm':'100','mass_kg':'1','max_above_kg':'0'});solve(page);v=wait_view(page)
            assert '100/100' in page.locator('#status').inner_text()
            with page.expect_download() as event:v.locator('#json').click()
            payload=event.value.path().read_bytes();bundle=json.loads(payload);assert len(bundle['plan']['placements'])==100 and not bundle['plan']['unplaced'];assert all(c['status']=='PASS' for c in bundle['plan']['checks'] if c['required'])
            (OUT/'100-cartons.json').write_bytes(payload);results.append({'viewport':'desktop','case':'100 units native','run_id':bundle['run']['run_id'],'placements':100,'json_sha256':hashlib.sha256(payload).hexdigest(),'passed':True})
        page.close();browser.close()
    assert not errors,errors
    (OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS: desktop/phone editable manifests and 100-unit native case.')
if __name__ == '__main__':
    # Keep the independently reviewed evidence immutable when repeating this test.
    import tempfile
    runs = ROOT / 'app/local-runs'
    runs.mkdir(exist_ok=True)
    OUT = Path(tempfile.mkdtemp(prefix='editable-cargo-verify-', dir=runs))
    print(f'Writing new verification evidence to {OUT}', flush=True)
    main()
