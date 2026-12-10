"""Finite one-container partial UI checks; output separate from retained proof."""
import csv,hashlib,io,json,os,subprocess,tempfile
from contextlib import contextmanager
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe';OLD=ROOT/'docs/reviews/cargo-xlsx/desktop-export.json';OLD_CSV=ROOT/'docs/reviews/cargo-xlsx/desktop-export.csv'
@contextmanager
def app():
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:'),url;yield url
  finally:
   proc.terminate()
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
def setrow(page,values,n=0):
 row=page.locator('#cargoRows > .cargo-row').nth(n)
 for key,value in values.items():row.locator('[data-field="'+key+'"]').fill(str(value))
def download(page,view,kind):
 with page.expect_download() as event:view.locator('#'+kind).click()
 return event.value.path().read_bytes()
def solve(page):
 with page.expect_response(lambda r:r.url.endswith('/solve'),timeout=30000) as event:page.locator('#solve').click()
 return event.value.json()
def run(label,width,height,browser):
 page=browser.new_page(viewport={'width':width,'height':height});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 with app() as url:
  page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('20');page.select_option('#cargoMode','custom')
  setrow(page,{'sku':'CARTON','lot':'LOT-A','quantity':'3','length_mm':'500','width_mm':'400','height_mm':'300','mass_kg':'10','max_above_kg':'0'})
  assert page.locator('#goalMode').input_value()=='CAN_ALL_FIT'
  full=solve(page);assert not full['ok'] and page.locator('#viewer').is_hidden()
  page.select_option('#goalMode','BEST_FEASIBLE_PARTIAL');partial=solve(page);assert partial['ok'],partial
  page.wait_for_function("!document.querySelector('#viewer').hidden");view=page.frame_locator('#viewer');view.locator('#count').wait_for()
  page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
  data=download(page,view,'json');bundle=json.loads(data);plan=bundle['plan'];job=bundle['job']
  assert len(plan['placements'])==2 and len(plan['unplaced'])==1
  placed={p['uid'] for p in plan['placements']};unplaced={u['uid'] for u in plan['unplaced']};assert not placed&unplaced and placed|unplaced=={u['uid'] for u in job['cargo_units']}
  assert all(c['status']=='PASS' for c in plan['checks'] if c['required'])
  assert job['goal']['mode']=='BEST_FEASIBLE_PARTIAL' and job['goal']['priority_policy_id']=='optional-count-then-nominal-volume-v1'
  assert all(not unit['required'] for unit in job['cargo_units']) and plan['goal_result']=='REQUIRED_PLACED_PARTIAL'
  assert all(item['reason_code']=='UNKNOWN' for item in plan['unplaced'])
  assert view.locator('#payloadUsed').inner_text().strip()=='20'
  assert view.locator('#outsideList').is_visible() and next(iter(unplaced)) in view.locator('#outsideList').inner_text()
  csv_data=download(page,view,'csv');(OUT/(label+'-partial.csv')).write_bytes(csv_data);rows=list(csv.DictReader(io.StringIO(csv_data.decode('utf-8-sig'))));assert len(rows)==3
  for row in rows:
   assert row['Trang_thai'] in ('PLACED','UNPLACED')
   if row['Trang_thai']=='UNPLACED':assert row['UID'] in unplaced and row['Ly_do']=='UNKNOWN' and all(not row[k] for k in ('X_mm','Y_mm','Z_mm','Dai_mm','Rong_mm','Cao_mm','Huong'))
   else:assert row['UID'] in placed
  (OUT/(label+'-partial.json')).write_bytes(data)
  # Input change invalidates the current result.
  page.locator('#payload').fill('100');assert page.locator('#viewer').is_hidden()
  outcome=solve(page);assert outcome['ok'];page.wait_for_function("!document.querySelector('#viewer').hidden")
  # Same input changes goal by revision, not by identity.
  current=page.frame_locator('#viewer');current.locator('#count').wait_for();partial_full=json.loads(download(page,current,'json'));assert partial_full['job']['goal']['mode']=='BEST_FEASIBLE_PARTIAL' and partial_full['job']['job_revision']==2
  page.select_option('#goalMode','CAN_ALL_FIT');outcome=solve(page);assert outcome['ok'];page.wait_for_function("!document.querySelector('#viewer').hidden");current=page.frame_locator('#viewer');current.locator('#count').wait_for();allfit=json.loads(download(page,current,'json'))
  assert allfit['job']['job_id']==partial_full['job']['job_id'] and allfit['job']['job_revision']==1 and allfit['job']['job_hash']!=partial_full['job']['job_hash']
  page.select_option('#goalMode','BEST_FEASIBLE_PARTIAL')
  # Same two 100mm no-stack units can fit the exact 2kg declared payload.
  page.locator('#payload').fill('2');setrow(page,{'quantity':'2','length_mm':'100','width_mm':'100','height_mm':'100','mass_kg':'1','max_above_kg':'0'});outcome=solve(page);assert outcome['ok'],outcome;page.wait_for_function("!document.querySelector('#viewer').hidden");current=page.frame_locator('#viewer');current.locator('#count').wait_for();cubes=json.loads(download(page,current,'json'));assert len(cubes['plan']['placements'])==2 and not cubes['plan']['unplaced']
  page.locator('#payload').fill('100');setrow(page,{'quantity':'1','length_mm':'500','width_mm':'400','height_mm':'300','mass_kg':'10','max_above_kg':'0'})
  # A valid small item remains when another single item is too large for the bin.
  setrow(page,{'quantity':'1'});page.locator('#addCargoRow').click();setrow(page,{'sku':'OVERSIZE','lot':'LOT-B','quantity':'1','length_mm':'100000','width_mm':'400','height_mm':'300','mass_kg':'10','max_above_kg':'0'},1)
  outcome=solve(page);assert outcome['ok'],outcome;page.wait_for_function("!document.querySelector('#viewer').hidden");vv=page.frame_locator('#viewer');vv.locator('#count').wait_for()
  over=json.loads(download(page,vv,'json'));assert len(over['plan']['placements'])==1 and len(over['plan']['unplaced'])==1;assert over['plan']['unplaced'][0]['reason_code']=='ITEM_OUT_OF_BOUNDS'
  page.locator('#cargoRows > .cargo-row').last.locator('.removeCargoRow').click()
  # Blank unknown strength and zero-fit do not expose a plan.
  setrow(page,{'max_above_kg':''});res=solve(page);assert not res['ok'] and page.locator('#viewer').is_hidden()
  setrow(page,{'max_above_kg':'0','length_mm':'100000'});res=solve(page);assert not res['ok'] and page.locator('#viewer').is_hidden()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 with app() as url:
  page.goto(url,wait_until='networkidle');page.locator('#planFile').set_input_files(str(OUT/(label+'-partial.json')));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.locator('#count').wait_for();assert v.locator('#run-id').inner_text()==bundle['run']['run_id'];assert v.locator('#outsideList').is_visible()
  with page.expect_download() as ev:v.locator('#json').click()
  assert ev.value.path().read_bytes()==data
  page.locator('#planFile').set_input_files(str(OLD));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.locator('#count').wait_for()
  with page.expect_download() as ev:v.locator('#csv').click()
  assert ev.value.path().read_bytes()==OLD_CSV.read_bytes()
 assert not errors,errors;page.close();return {'viewport':label,'run_id':bundle['run']['run_id'],'placed':sorted(placed),'unplaced':sorted(unplaced),'json_sha256':hashlib.sha256(data).hexdigest(),'passed':True}
def main():
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True);results=[run('desktop',1440,960,browser),run('phone',390,844,browser)];browser.close()
 (OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS: partial, all-fit, no-fit, CSV and reopen on desktop/phone')
if __name__=='__main__':
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True);OUT=Path(tempfile.mkdtemp(prefix='partial-verify-',dir=runs));print('Evidence directory:',OUT,flush=True);main()
