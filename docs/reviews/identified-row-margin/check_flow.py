"""Compare identical selected M1 snapshot before/after and verify N/A handling."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe';M1=ROOT/'docs/reviews/m1-integration/export.json';M1CSV=ROOT/'docs/reviews/m1-integration/export.csv';AMBIG=ROOT/'docs/reviews/cargo-xlsx/desktop-export.json'
def main():
 results=[];errors=[]
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:')
   with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True)
    for label,w,h in [('desktop',1440,960),('phone',390,844)]:
     page=browser.new_page(viewport={'width':w,'height':h},has_touch=(label=='phone'));page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url,wait_until='networkidle')
     page.locator('#planFile').set_input_files(str(M1));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.get_by_role('button',name='STACK-A-001').click();assert v.locator('#run-id').inner_text()==json.loads(M1.read_bytes())['run']['run_id']
     margin=v.locator('#rowMarginValue').inner_text();detail=v.locator('#rowMarginDetails').inner_text();scope=v.locator('#rowMarginScope').inner_text();assert '18' in margin,(margin,detail,scope)
     assert 'STACK-A-001' in scope and 'STACK-B-002' in scope,(scope,detail)
     v.locator('#rowMarginDetails summary').click();detail=v.locator('#rowMarginBreakdown').inner_text();assert all(x in detail for x in ('900 mm','860 mm','20 mm','882 mm','18 mm')),(detail,scope)
     assert not any(x in detail for x in ('NaN','undefined'))
     page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
     with page.expect_download() as ev:v.locator('#json').click()
     assert ev.value.path().read_bytes()==M1.read_bytes()
     with page.expect_download() as ev:v.locator('#csv').click()
     assert ev.value.path().read_bytes()==M1CSV.read_bytes()
     v.get_by_role('button',name='STACK-A-002').click();assert 'STACK-A-002' in v.locator('#rowMarginScope').inner_text()
     page.locator('#planFile').set_input_files(str(AMBIG));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.get_by_role('button',name='CT-001-001').click();assert 'N/A' in v.locator('#rowMarginValue').inner_text()
     # Fresh native solve, not just historic reopen.
     page.select_option('#case','20DC');page.locator('#payload').fill('1000');page.select_option('#cargoMode','sample');page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000);fresh=page.frame_locator('#viewer');fresh.locator('#rowMarginValue').wait_for();assert fresh.locator('#rowMarginValue').inner_text().strip()
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');results.append({'viewport':label,'selected':'STACK-A-001','margin':margin,'scope':scope,'details':detail,'ambiguous':'N/A','exports_unchanged':True,'passed':True});page.close()
    browser.close()
  finally:proc.terminate();proc.wait(timeout=5)
 assert not errors,errors
 (OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS: row margin 18 mm, selection, N/A and byte-identical export on desktop/phone')
if __name__=='__main__':
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True);OUT=Path(tempfile.mkdtemp(prefix='row-margin-verify-',dir=runs));print('Evidence directory:',OUT,flush=True);main()
