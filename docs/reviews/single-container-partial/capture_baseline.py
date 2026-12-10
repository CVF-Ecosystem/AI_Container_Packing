"""Capture baseline full-fit failure for same 3-carton input on both viewports."""
import os,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe'
with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
 try:
  url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:')
  with sync_playwright() as pw:
   browser=pw.chromium.launch(channel='msedge',headless=True)
   for label,w,h in [('desktop',1440,960),('phone',390,844)]:
    page=browser.new_page(viewport={'width':w,'height':h});page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('20');page.select_option('#cargoMode','custom')
    row=page.locator('#cargoRows > .cargo-row').first
    for k,v in {'sku':'CARTON','lot':'LOT-A','quantity':'3','length_mm':'500','width_mm':'400','height_mm':'300','mass_kg':'10','max_above_kg':'0'}.items():row.locator('[data-field="'+k+'"]').fill(v)
    with page.expect_response(lambda r:r.url.endswith('/solve')):page.locator('#solve').click()
    page.screenshot(path=OUT/(label+'-before.png'),full_page=True);page.close()
   browser.close()
 finally:proc.terminate();proc.wait(timeout=5)
print('Baseline full-fit failure captured on desktop and phone for 3x10 kg / 20 kg payload.')
