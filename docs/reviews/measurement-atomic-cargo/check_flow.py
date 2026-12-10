"""E2E in isolated extraction with working tree overlay, preserving active user Jobs."""
import json,os,shutil,subprocess,tempfile,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
TMP=ROOT/'.cvf/runtime/windows-packaging';DEST=Path(tempfile.mkdtemp(prefix='CAS E2E ',dir=TMP))
with zipfile.ZipFile(ROOT/'release/Container-Lab-MVP-Windows-x64.zip') as z:z.extractall(DEST)
assert not (DEST/'app/local-runs').exists()
if os.environ.get('PACKAGED_ONLY') != '1':
 for d in ['app','preview','probes']:
  shutil.copytree(ROOT/d,DEST/d,dirs_exist_ok=True,ignore=shutil.ignore_patterns('local-runs','__pycache__'))
(DEST/'app/local-runs').mkdir(exist_ok=True)
shutil.copy2(ROOT/'app/local-runs/f5cf62f72a764b02bf3bc1562c2997136aee4a7f43b21eec6c93eaf6d162fb52.json',DEST/'app/local-runs')
env={k:v for k,v in os.environ.items() if not k.upper().startswith('PYTHON') and k.upper()!='VIRTUAL_ENV'};env['PATH']=str(Path(os.environ['SystemRoot'])/'System32');env['PYTHONUNBUFFERED']='1'
def start():
 p=subprocess.Popen([str(Path(os.environ['SystemRoot'])/'System32/cmd.exe'),'/d','/c',r'.\Mo-ung-dung.cmd','--no-browser'],cwd=DEST,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);u=p.stdout.readline().strip();assert u.startswith('http://127.0.0.1:');return p,u
def stop(p):
 subprocess.run([str(Path(os.environ['SystemRoot'])/'System32/taskkill.exe'),'/PID',str(p.pid),'/T','/F'],capture_output=True);p.wait(timeout=5)
def row(p,n,data):
 r=p.locator('#cargoRows > .cargo-row').nth(n)
 for k,v in data.items():r.locator('[data-field="'+k+'"]').fill(str(v))
 return r
def setup(p,u):
 p.goto(u,wait_until='networkidle');p.select_option('#case','20DC');p.locator('#payload').fill('20');p.select_option('#cargoMode','custom');p.select_option('#goalMode','BEST_FEASIBLE_PARTIAL')
def main():
 p,url=start();records=[];errors=[]
 try:
  with sync_playwright() as pw:
   b=pw.chromium.launch(channel='msedge',headless=True)
   for label,w,h in [('desktop',1440,960),('phone',390,844)]:
    a=b.new_page(viewport={'width':w,'height':h});a.on('pageerror',lambda e:errors.append(str(e)));a.goto(url,wait_until='networkidle');a.locator('#planFile').set_input_files(str(ROOT/'docs/reviews/m1-integration/export.json'));a.wait_for_function("!document.querySelector('#viewer').hidden");old=a.frame_locator('#viewer');old.get_by_role('button',name='STACK-A-001').click();a.screenshot(path=OUT/(label+'-after.png'),full_page=True);setup(a,url)
    r=row(a,0,dict(sku='REQUIRED',lot='L1',quantity='1',length_mm='200',width_mm='200',height_mm='200',mass_kg='10',max_above_kg='0'));r.locator('.requiredCargo').check();r.locator('details').first.locator('summary').click()
    for i,x in enumerate(['2','3','4','5']):r.locator('[data-reserve="'+str(i)+'"]').fill(x)
    a.locator('#addCargoRow').click();row(a,1,dict(sku='OPTIONAL',lot='L2',quantity='2',length_mm='500',width_mm='400',height_mm='300',mass_kg='10',max_above_kg='0'))
    with a.expect_download(timeout=10000) as ev:a.locator('#saveJob').click()
    raw=ev.value.path().read_bytes();job=json.loads(raw);assert len(job['cargo_units'])==3 and sum(u['required'] for u in job['cargo_units'])==1
    assert job['cargo_types'][0]['uncertainty_reserve_faces_mm']==[2,3,4,5,0,0]
    (OUT/(label+'-job.json')).write_bytes(raw);assert a.locator('#viewer').is_hidden()
    a.locator('#readActiveJob').click();a.wait_for_function("document.querySelector('#status').textContent.includes('Đã mở Job')")
    with a.expect_response(lambda x:x.url.endswith('/solve'),timeout=30000) as ev:a.locator('#solve').click()
    result=ev.value.json();assert result['ok'],result;a.wait_for_function("!document.querySelector('#viewer').hidden");v=a.frame_locator('#viewer');v.locator('#count').wait_for()
    with a.expect_download() as ev:v.locator('#json').click()
    bundle=json.loads(ev.value.path().read_bytes());req={u['uid'] for u in bundle['job']['cargo_units'] if u['required']};placed={x['uid'] for x in bundle['plan']['placements']};assert req<=placed and len(placed)==2 and len(bundle['plan']['unplaced'])==1
    (OUT/(label+'-result.json')).write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');a.screenshot(path=OUT/(label+'-new-workflow.png'),full_page=True)
    # Both clients load the same active base, then the first commits a change.
    c=b.new_page();setup(c,url);c.locator('#readActiveJob').click();c.wait_for_function("document.querySelector('#status').textContent.includes('Đã mở Job')")
    a.locator('#payload').fill('21')
    with a.expect_download() as ev:a.locator('#saveJob').click()
    newer=json.loads(ev.value.path().read_bytes());c.locator('#payload').fill('22');c.locator('#saveJob').click();c.wait_for_function("document.querySelector('#status').textContent.includes('đã thay đổi')",timeout=10000)
    assert c.locator('#payload').input_value()=='22';c.locator('#readActiveJob').click();c.wait_for_function("document.querySelector('#status').textContent.includes('Đã mở Job')");assert c.locator('#payload').input_value() in ('21','21.000')
    records.append({'viewport':label,'required':list(req),'placed':sorted(placed),'unplaced':len(bundle['plan']['unplaced']),'new_revision':newer['job_revision'],'stale_conflict':True,'after_explicit_reload':True});c.close();a.close()
   b.close()
 finally:stop(p)
 assert not errors,errors;(OUT/'results.json').write_text(json.dumps({'source':'exact ZIP' if os.environ.get('PACKAGED_ONLY')=='1' else 'working tree overlay','archive_sha256':__import__('hashlib').sha256((ROOT/'release/Container-Lab-MVP-Windows-x64.zip').read_bytes()).hexdigest(),'historical_fixture_injected_for_same_workflow':True,'records':records},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS',json.dumps(records,ensure_ascii=False))
if __name__=='__main__':main()
