"""Actual browser cancellation on bounded irregular native workload; no route interception."""
import csv,io,json,os,subprocess,tempfile,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3];PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe'
HEAD=['sku','lot','quantity','length_mm','width_mm','height_mm','mass_kg','max_above_kg']
def cargo():
 s=io.StringIO(newline='');w=csv.writer(s);w.writerow(HEAD)
 for i in range(30):w.writerow([f'C{i:02d}','LOT-A',3,550+(i*137)%950,320+(i*83)%570,1250+(i*113)%650,10,0])
 return s.getvalue().encode()
def main():
 results=[]
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:')
   with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True)
    for label,width,height in [('desktop',1440,960),('phone',390,844)]:
     page=browser.new_page(viewport={'width':width,'height':height});page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('1000');page.select_option('#cargoMode','custom')
     page.locator('#cargoCsvFile').set_input_files({'name':'synthetic.csv','mimeType':'text/csv','buffer':cargo()});page.wait_for_function("document.querySelector('#cargoCsvStatus').textContent.includes('Đã nhập')");page.select_option('#goalMode','BEST_FEASIBLE_PARTIAL')
     with page.expect_response(lambda r:r.url.endswith('/cancel'),timeout=10000) as response:
      page.locator('#solve').click();page.locator('#cancelSolve').wait_for(state='visible');start=time.monotonic();page.locator('#cancelSolve').click()
     result=response.value.json();latency=round((time.monotonic()-start)*1000,1);assert result['run_state']=='CANCELED',result
     page.wait_for_function("document.querySelector('#cancelSolve').hidden",timeout=10000);assert page.locator('#viewer').is_hidden();page.screenshot(path=OUT/(label+'-canceled.png'),full_page=True)
     # A fresh unmodified sample run must work after cancellation.
     page.select_option('#cargoMode','sample');page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000);assert '5/5' in page.locator('#status').inner_text()
     results.append({'viewport':label,'cancel_response':result,'cancel_latency_ms':latency,'next_sample_run':'PASS'});page.close()
    browser.close()
  finally:proc.terminate();proc.wait(timeout=5)
 (OUT/'actual-cancel-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS: actual browser cancellation and subsequent native run on desktop/phone')
if __name__=='__main__':
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True);OUT=Path(tempfile.mkdtemp(prefix='actual-cancel-verify-',dir=runs));print('Evidence directory:',OUT,flush=True);main()
