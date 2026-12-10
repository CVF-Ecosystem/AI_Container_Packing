"""Compare same historic Job before/after and exercise a fresh changed Job."""
import hashlib,json,os,subprocess,tempfile
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe'
SOURCE=ROOT/'docs/reviews/cargo-xlsx/desktop-export.json'
@contextmanager
def app():
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:'),url;yield url
  finally:
   proc.terminate()
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
def dec(text):
 s=text.strip().replace('%','').replace(' ','').replace('.','').replace(',','.');return Decimal(s)
def metrics(v):
 names=['volumeUsed','volumeTotal','volumeRemaining','volumePercent','payloadUsed','payloadLimit','payloadRemaining','payloadPercent'];return {name:v.locator('#'+name).inner_text().strip() for name in names}
def assert_close(v,expected,tol=Decimal('0.000001')):assert abs(dec(v)-expected)<=tol,(v,str(expected))
def open_snapshot(page,path):
 page.locator('#planFile').set_input_files(str(path));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.locator('#count').wait_for();return v
def main():
 records=[];source=SOURCE.read_bytes();bundle=json.loads(source);assert bundle['run']['run_id']=='PACK-b69083debdf344b7935a75b0877c6523';assert hashlib.sha256(source).hexdigest()=='d681bf1610ddbb26a678085e049c43de571ee454c977ebf56447fdb1814b0a47'
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True)
  for label,w,h in [('desktop',1440,960),('phone',390,844)]:
   page=browser.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   with app() as url:
    page.goto(url,wait_until='networkidle');v=open_snapshot(page,SOURCE);assert v.locator('#run-id').inner_text()==bundle['run']['run_id']
    m=metrics(v);assert_close(m['volumeUsed'],Decimal('0.144'));assert_close(m['volumeTotal'],Decimal('32.1247585'));assert_close(m['volumeRemaining'],Decimal('31.9807585'))
    assert_close(m['volumePercent'],Decimal('0.45'),Decimal('0.005'));assert_close(m['payloadUsed'],Decimal('33'));assert_close(m['payloadLimit'],Decimal('1000'));assert_close(m['payloadRemaining'],Decimal('967'));assert_close(m['payloadPercent'],Decimal('3.3'))
    page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
    with page.expect_download() as ev:v.locator('#json').click()
    assert ev.value.path().read_bytes()==source
    with page.expect_download() as ev:v.locator('#csv').click()
    assert ev.value.path().read_bytes()==(ROOT/'docs/reviews/cargo-xlsx/desktop-export.csv').read_bytes()
    # Fresh user-entered Job differs in size and mass from the old snapshot.
    page.select_option('#case','20DC');page.locator('#payload').fill('200');page.select_option('#cargoMode','custom')
    while page.locator('#cargoRows > .cargo-row').count()>1: page.locator('#cargoRows > .cargo-row').last.locator('.removeCargoRow').click()
    row=page.locator('#cargoRows > .cargo-row').first
    for key,value in {'sku':'UNIT','lot':'NEW','quantity':'1','length_mm':'200','width_mm':'200','height_mm':'200','mass_kg':'2','max_above_kg':'0'}.items():row.locator('[data-field="'+key+'"]').fill(value)
    page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000);v=page.frame_locator('#viewer');v.locator('#volumeUsed').wait_for();new=metrics(v)
    assert_close(new['volumeUsed'],Decimal('0.008'));assert_close(new['volumeTotal'],Decimal('32.1247585'));assert_close(new['payloadUsed'],Decimal('2'));assert_close(new['payloadLimit'],Decimal('200'));assert_close(new['payloadRemaining'],Decimal('198'));assert_close(new['payloadPercent'],Decimal('1'))
    with page.expect_download() as ev:v.locator('#json').click()
    new_bundle=json.loads(ev.value.path().read_bytes());assert new_bundle['job']['job_hash']!=bundle['job']['job_hash']
    page.locator('#payload').fill('201');assert page.locator('#viewer').is_hidden()
    # Old snapshot must still show its own frozen payload, not the edited form.
    v=open_snapshot(page,SOURCE);assert_close(metrics(v)['payloadLimit'],Decimal('1000'));assert v.locator('#run-id').inner_text()==bundle['run']['run_id']
    records.append({'viewport':label,'legacy_run':bundle['run']['run_id'],'legacy_metrics':m,'fresh_run':new_bundle['run']['run_id'],'fresh_metrics':new,'source_sha256':hashlib.sha256(source).hexdigest(),'passed':True})
   assert not errors,errors;page.close()
  browser.close()
 (OUT/'results.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS: legacy and fresh snapshot utilization on desktop and phone.')
if __name__=='__main__':
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True);OUT=Path(tempfile.mkdtemp(prefix='utilization-verify-',dir=runs));print('Evidence directory:',OUT,flush=True);main()
