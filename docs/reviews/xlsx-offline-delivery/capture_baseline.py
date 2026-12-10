"""Capture pre-change selected item for the same frozen M1 run."""
import json,os,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe';SOURCE=ROOT/'docs/reviews/m1-integration/export.json'
with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
 try:
  url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:')
  with sync_playwright() as pw:
   browser=pw.chromium.launch(channel='msedge',headless=True)
   for label,w,h in [('desktop',1440,960),('phone',390,844)]:
    page=browser.new_page(viewport={'width':w,'height':h});page.goto(url,wait_until='networkidle');page.locator('#planFile').set_input_files(str(SOURCE));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.get_by_role('button',name='STACK-A-001').click();assert v.locator('#run-id').inner_text()==json.loads(SOURCE.read_bytes())['run']['run_id'];page.screenshot(path=OUT/(label+'-before.png'),full_page=True);page.close()
   browser.close()
 finally:proc.terminate();proc.wait(timeout=5)
print('Baseline captured for same frozen M1 snapshot and selected UID.')
