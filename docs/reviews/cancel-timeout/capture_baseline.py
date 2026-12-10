"""Capture pre-change solve flow using same sample on both viewports."""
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
    page=browser.new_page(viewport={'width':w,'height':h});page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('1000');page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000);page.frame_locator('#viewer').locator('#count').wait_for();page.screenshot(path=OUT/(label+'-before.png'),full_page=True);page.close()
   browser.close()
 finally:proc.terminate();proc.wait(timeout=5)
print('Captured pre-change default 5-carton solve on desktop and phone.')
