"""Finite Edge UI evidence for four ISO-minimum presets, one synthetic Job."""
import csv, hashlib, io, json, os, subprocess
from contextlib import contextmanager
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PYTHON = ROOT / '.cvf/runtime/m1-native/venv/Scripts/python.exe'
OLD_EXPORT = ROOT / 'docs/reviews/m1-integration/export.json'
PRESETS = {'20DC': [5867,2330,2350], '40DC': [11998,2330,2350], '40HC': [11998,2330,2655], '45HC': [13542,2330,2655]}
DOORS = {'20DC': [2286,2261], '40DC': [2286,2261], '40HC': [2286,2566], '45HC': [2286,2566]}

@contextmanager
def app():
    with subprocess.Popen([str(PYTHON), '-B', 'app/container_app.py', '--no-browser'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=ROOT, env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
        try:
            url = proc.stdout.readline().strip()
            if not url.startswith('http://127.0.0.1:'): raise RuntimeError('Application did not start: '+url)
            yield url
        finally:
            proc.terminate()
            try: proc.wait(timeout=5)
            except subprocess.TimeoutExpired: proc.kill(); proc.wait(timeout=5)

def upload(page, data):
    page.locator('#planFile').set_input_files({'name':'plan.json','mimeType':'application/json','buffer':data})

def wait_frame(page):
    page.wait_for_function("!document.querySelector('#viewer').hidden")
    view=page.frame_locator('#viewer')
    view.locator('#count').wait_for(timeout=20000)
    return view

def run():
    results=[]; bundles={}; errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True)
        for label,width,height in [('desktop',1440,960),('phone',390,844)]:
            page=browser.new_page(viewport={'width':width,'height':height})
            page.on('pageerror',lambda e:errors.append(str(e)))
            with app() as url:
                page.goto(url,wait_until='networkidle')
                assert page.locator('#case option[value="20DC"]').count()==1
                metadata=page.evaluate("fetch('/presets').then(r=>r.json())")
                for key in PRESETS:
                    assert metadata[key]['interior_mm']==PRESETS[key]
                    assert metadata[key]['door_mm']==DOORS[key]
                assert page.locator('#payload').input_value()==''
                page.select_option('#case','20DC'); page.locator('#solve').click()
                assert page.locator('#viewer').is_hidden()
                assert page.locator('#payload').get_attribute('aria-invalid')=='true'
                for bad in ['0','abc','-1','1.2345']:
                    page.locator('#payload').fill(bad);page.locator('#solve').click()
                    assert page.locator('#viewer').is_hidden(), (label,bad)
                    assert page.locator('#payload').get_attribute('aria-invalid')=='true', (label,bad)
                page.locator('#payload').fill('50'); page.locator('#solve').click()
                page.wait_for_function("document.querySelector('#status').textContent.includes('50.000')")
                assert page.locator('#viewer').is_hidden()
                for key,dims in PRESETS.items():
                    page.select_option('#case',key)
                    assert page.locator('#payload').input_value()==''
                    page.locator('#payload').fill('1000')
                    if key=='20DC':page.screenshot(path=OUT/(label+'-before.png'),full_page=True)
                    page.locator('#solve').click(); view=wait_frame(page)
                    assert '5/5' in page.locator('#status').inner_text()
                    assert '5 / 5' in view.locator('#count').inner_text()
                    assert 'chưa được kiểm tra' in view.locator('.warn').inner_text().lower()
                    if key=='20DC':
                        view.get_by_role('button',name='STACK-B-001').click()
                        assert '12 kg' in view.locator('#detail').inner_text()
                        view.locator('#reset').click();view.locator('#next').click()
                        assert '1 / 5' in view.locator('#count').inner_text()
                        view.locator('#play').click();page.wait_for_timeout(250);view.locator('#play').click();view.locator('#prev').click()
                        while '5 / 5' not in view.locator('#count').inner_text():
                            view.locator('#next').click()
                        page.evaluate('scrollTo(0,0)')
                        page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
                    downloads={}
                    for typ in ('json','csv'):
                        with page.expect_download() as event:view.locator('#'+typ).click()
                        downloads[typ]=event.value.path().read_bytes()
                    bundle=json.loads(downloads['json']);job=bundle['job'];plan=bundle['plan'];run=bundle['run']
                    assert job['container']['container_id']==key and job['container']['interior_mm']==dims
                    assert job['container']['payload_kg']=='1000.000' and not job['container']['verified_for_real_unit']
                    assert len(plan['placements'])==5 and not plan['unplaced']
                    assert all(c['status']=='PASS' for c in plan['checks'] if c['required'])
                    assert plan['source']['job_hash']==job['job_hash'] and plan['source']['run_id']==run['run_id']
                    rows=list(csv.DictReader(io.StringIO(downloads['csv'].decode('utf-8-sig'))))
                    assert len(rows)==5
                    for row,pl in zip(rows,plan['placements']):
                        assert row['UID']==pl['uid'] and row['Run_ID']==run['run_id'] and row['Plan_hash']==plan['plan_hash']
                        assert [int(row[n]) for n in ('X_mm','Y_mm','Z_mm')]==pl['body_origin_mm']
                        assert [int(row[n]) for n in ('Cont_Dai_mm','Cont_Rong_mm','Cont_Cao_mm')]==dims
                        assert row['Loai_container']==key and float(row['Tai_cho_phep_kg'])==1000
                    if label=='desktop':
                        bundles[key]=downloads['json'];(OUT/(key+'.json')).write_bytes(downloads['json']);(OUT/(key+'.csv')).write_bytes(downloads['csv'])
                    results.append({'viewport':label,'preset':key,'run_id':run['run_id'],'job_hash':job['job_hash'],'plan_hash':plan['plan_hash'],'interior_mm':dims,'json_sha256':hashlib.sha256(downloads['json']).hexdigest(),'passed':True})
                    page.locator('#payload').fill('1001')
                    assert page.locator('#viewer').is_hidden()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            with app() as url:
                page.goto(url,wait_until='networkidle')
                for key in PRESETS:
                    upload(page,bundles[key]);view=wait_frame(page)
                    assert view.locator('#run-id').inner_text()==json.loads(bundles[key])['run']['run_id']
                    assert page.locator('#case').input_value()==key
                    assert page.locator('#payload').input_value()=='1000.000'
                upload(page,OLD_EXPORT.read_bytes());view=wait_frame(page)
                assert view.locator('#run-id').inner_text()==json.loads(OLD_EXPORT.read_bytes())['run']['run_id']
                altered=json.loads(bundles['20DC']);altered['plan']['placements'][0]['body_origin_mm'][0]+=1
                upload(page,json.dumps(altered).encode());page.wait_for_function("document.querySelector('#status').textContent.includes('không khớp')")
                assert page.locator('#viewer').is_hidden()
            page.close()
        browser.close()
    assert not errors,errors
    assert len({x['run_id'] for x in results})==8
    (OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS: eight new native runs; payload, stale, CSV, four reopen and legacy/tamper cases on desktop and phone.')

if __name__=='__main__':run()
