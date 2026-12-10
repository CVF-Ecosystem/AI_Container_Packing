"""Real UI, forced timing via browser route only; process kill is verified separately."""
import json,os,subprocess,tempfile
from contextlib import contextmanager
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe';OLD=ROOT/'docs/reviews/single-container-partial/desktop-partial.json'
@contextmanager
def app():
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:'),url;yield url
  finally:
   proc.terminate()
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
def main():
 results=[];errors=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True)
  for label,w,h in [('desktop',1440,960),('phone',390,844)]:
   page=browser.new_page(viewport={'width':w,'height':h});page.on('pageerror',lambda e:errors.append(str(e)))
   with app() as url:
    page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('1000')
    # Delaying a real response proves frontend timing only, not native cancellation.
    page.evaluate("""() => {const orig=window.fetch;window.__releaseSolve=null;window.fetch=async(...args)=>{const res=await orig(...args);if(String(args[0])==='/solve')await new Promise(ok=>window.__releaseSolve=ok);return res}}""")
    page.locator('#solve').click();page.wait_for_function('window.__releaseSolve!==null',timeout=30000);assert page.locator('#cancelSolve').is_visible();page.screenshot(path=OUT/(label+'-pending.png'),full_page=True)
    # Here publication already completed: click cancel must not erase that committed result.
    page.locator('#cancelSolve').click();page.evaluate('window.__releaseSolve()');page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=10000)
    v=page.frame_locator('#viewer');v.locator('#count').wait_for();page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
    assert '5/5' in page.locator('#status').inner_text() and page.locator('#cancelSolve').is_hidden()
    # A stale response is not permitted to restore prior results after changed form.
    page.evaluate('window.__releaseSolve=null');page.locator('#solve').click();page.wait_for_function('window.__releaseSolve!==null',timeout=30000);page.locator('#payload').fill('1001');page.evaluate('window.__releaseSolve()');page.wait_for_timeout(500);assert page.locator('#viewer').is_hidden()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   with app() as url:
    page.goto(url,wait_until='networkidle');page.locator('#planFile').set_input_files(str(OLD));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.locator('#run-id').wait_for();assert v.locator('#run-id').inner_text()==json.loads(OLD.read_bytes())['run']['run_id']
   assert not errors,errors;page.close();results.append({'viewport':label,'ui_completed_before_cancel':'PASS','ui_stale_response':'PASS','legacy_reopen':'PASS','timing':'browser-delayed real response; not worker-cancellation proof'})
  browser.close()
 (OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS: UI completion-before-cancel, stale response and legacy reopen; process proof separate.')
if __name__=='__main__':
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True);OUT=Path(tempfile.mkdtemp(prefix='cancel-timeout-verify-',dir=runs));print('Evidence directory:',OUT,flush=True);main()
