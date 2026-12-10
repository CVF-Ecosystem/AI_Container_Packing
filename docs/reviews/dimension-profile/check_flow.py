"""Per-row mode E2E; no product modifications, outputs in ignored local-runs."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe';OLD=ROOT/'docs/reviews/cargo-xlsx/desktop-export.json';OLDCSV=ROOT/'docs/reviews/cargo-xlsx/desktop-export.csv'
def main():
 records=[];errors=[]
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:')
   with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True)
    for label,w,h in [('desktop',1440,960),('phone',390,844)]:
     page=browser.new_page(viewport={'width':w,'height':h});page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url,wait_until='networkidle')
     page.locator('#planFile').set_input_files(str(OLD));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.locator('#count').wait_for();page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
     with page.expect_download() as ev:v.locator('#json').click()
     assert ev.value.path().read_bytes()==OLD.read_bytes()
     with page.expect_download() as ev:v.locator('#csv').click()
     assert ev.value.path().read_bytes()==OLDCSV.read_bytes()
     row=page.locator('#cargoRows > .cargo-row').first;mode=row.locator('[data-field="dimension_mode"]');assert mode.input_value()=='MEASURED'
     # Conservative uses existing nominal dimensions 500/400/300 plus explicit six faces.
     mode.select_option('CONSERVATIVE');assert page.locator('#viewer').is_hidden()
     for i,value in enumerate(['1','2','3','4','5','6']):row.locator('[data-face="'+str(i)+'"]').fill(value)
     preview=row.locator('.bodyPreview').inner_text();assert all(str(x) in preview for x in (503,407,311)),preview
     page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000);v=page.frame_locator('#viewer');v.locator('#count').wait_for()
     with page.expect_download() as ev:v.locator('#json').click()
     bundle=json.loads(ev.value.path().read_bytes());(OUT/(label+'-conservative.json')).write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');page.screenshot(path=OUT/(label+'-conservative.png'),full_page=True);typ=bundle['job']['cargo_types'][0];assert typ['dimension_mode']=='CONSERVATIVE' and typ['physical_bulge_faces_mm']==[1,2,3,4,5,6] and typ['uncertainty_reserve_faces_mm']==[0]*6
     unit=next(u for u in bundle['job']['cargo_units'] if u['cargo_type_id']==typ['cargo_type_id']);place=next(x for x in bundle['plan']['placements'] if x['uid']==unit['uid']);assert place['body_size_mm']==[503,407,311]
     # Invalid or missing face must not produce a current result.
     row.locator('[data-face="0"]').fill('');assert page.locator('#viewer').is_hidden();page.locator('#solve').click();page.wait_for_timeout(400);assert page.locator('#viewer').is_hidden()
     row.locator('[data-face="0"]').fill('-1');page.locator('#solve').click();page.wait_for_timeout(400);assert page.locator('#viewer').is_hidden()
     mode.select_option('NOMINAL');page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000);v=page.frame_locator('#viewer');v.locator('#count').wait_for()
     with page.expect_download() as ev:v.locator('#json').click()
     nom=json.loads(ev.value.path().read_bytes());assert nom['job']['cargo_types'][0]['dimension_mode']=='NOMINAL' and nom['job']['job_hash']!=bundle['job']['job_hash']
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');records.append({'viewport':label,'conservative_body_mm':place['body_size_mm'],'conservative_job_hash':bundle['job']['job_hash'],'nominal_job_hash':nom['job']['job_hash'],'legacy_bytes_equal':True,'passed':True});page.close()
    browser.close()
  finally:proc.terminate();proc.wait(timeout=5)
 assert not errors,errors
 (OUT/'results.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS: conservative/nominal, invalid faces and legacy snapshot on desktop/phone')
if __name__=='__main__':
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True);OUT=Path(tempfile.mkdtemp(prefix='dimension-profile-verify-',dir=runs));print('Evidence directory:',OUT,flush=True);main()
