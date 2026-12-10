import csv,hashlib,io,json,os,subprocess,tempfile,time,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[4]; ZIP=ROOT/'release/Container-Lab-MVP-Windows-x64.zip'; OUT=Path(__file__).resolve().parent; TEMP=ROOT/'.cvf/runtime/windows-packaging';TEMP.mkdir(parents=True,exist_ok=True)
DEST=Path(tempfile.mkdtemp(prefix='Thử cài đặt 5 SKU ',dir=TEMP));print('EXTRACT',DEST,flush=True)
with zipfile.ZipFile(ZIP) as z:z.extractall(DEST)
assert not (DEST/'app/local-runs').exists()
env={k:v for k,v in os.environ.items() if not k.upper().startswith('PYTHON') and k.upper()!='VIRTUAL_ENV'};env['PATH']=str(Path(os.environ['SystemRoot'])/'System32');env['PYTHONUNBUFFERED']='1'
def start():
 p=subprocess.Popen([str(Path(os.environ['SystemRoot'])/'System32/cmd.exe'),'/d','/c',r'.\Mo-ung-dung.cmd','--no-browser'],cwd=DEST,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);url=p.stdout.readline().strip().rstrip('/');assert url.startswith('http://127.0.0.1:'),url;return p,url
def stop(p):
 subprocess.run([str(Path(os.environ['SystemRoot'])/'System32/taskkill.exe'),'/PID',str(p.pid),'/T','/F'],capture_output=True);p.wait(timeout=5)

def process_memory(pid):
 # Capture current working sets of the launcher process tree after the result; worker peak is not measured.
 ps=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
 code=f"$all=Get-CimInstance Win32_Process; $ids=@({pid}); for($i=0;$i -lt 4;$i++){{$ids+=@($all | Where-Object {{$_.ParentProcessId -in $ids}} | Select-Object -ExpandProperty ProcessId)}}; Get-Process -Id ($ids | Select-Object -Unique) -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,WorkingSet64 | ConvertTo-Json -Compress"
 result=subprocess.run([str(ps),'-NoProfile','-Command',code],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=20)
 if result.returncode: return {'status':'NOT_RUN','reason':'process enumeration unavailable'}
 value=json.loads(result.stdout or '[]');return {'status':'OBSERVED_AFTER_RESULT','processes':value if isinstance(value,list) else [value], 'worker_peak':'NOT_RUN'}

def main():
 blocked=[];errors=[];records=[];p,url=start()
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking'])
   for label,w,h in [('desktop',1440,960),('phone',390,844)]:
    page=browser.new_page(viewport={'width':w,'height':h});page.on('pageerror',lambda e:errors.append(str(e)))
    def route(r):
     if r.request.url.startswith(url+'/'):r.continue_()
     else:blocked.append(r.request.url);r.abort()
    page.route('**/*',route);t=time.monotonic();page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('1000');page.select_option('#cargoMode','custom')
    for n in range(5):
     if n:page.locator('#addCargoRow').click()
     row=page.locator('#cargoRows > .cargo-row').nth(n)
     for k,v in {'sku':f'SKU-{n+1:02d}','lot':f'LOT-{n+1:02d}','quantity':'2','length_mm':str(400+20*n),'width_mm':'300','height_mm':'200','mass_kg':'10','max_above_kg':'0'}.items():row.locator('[data-field="'+k+'"]').fill(v)
    page.screenshot(path=OUT/(label+'-input.png'),full_page=True);ts=time.monotonic();page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000);v=page.frame_locator('#viewer');v.locator('#count').wait_for();elapsed=time.monotonic()-ts;v.locator('.box-item').first.click();page.screenshot(path=OUT/(label+'-result.png'),full_page=True)
    data={}
    for kind,sel in [('json','#json'),('csv','#csv'),('xlsx','#planXlsx')]:
     with page.expect_download() as dl:v.locator(sel).click()
     data[kind]=dl.value.path().read_bytes();(OUT/(label+'-representative.'+kind)).write_bytes(data[kind])
    b=json.loads(data['json']);assert len(b['job']['cargo_types'])==5 and len(b['job']['cargo_units'])==10 and len(b['plan']['placements'])==10
    rows=list(csv.DictReader(io.StringIO(data['csv'].decode('utf-8-sig'))));assert len(rows)==10 and all(x['Plan_hash']==b['plan']['plan_hash'] for x in rows)
    records.append({'viewport':label,'run':b['run']['run_id'],'job_hash':b['job']['job_hash'],'plan_hash':b['plan']['plan_hash'],'sku_rows':5,'units':10,'solve_seconds':round(elapsed,3),'memory':process_memory(p.pid),'entry_to_export_seconds':round(time.monotonic()-t,3)});page.close()
   browser.close()
 finally:stop(p)
 p,url=start()
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking']);page=browser.new_page();page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url+'/') else r.abort());page.goto(url);raw=(OUT/'desktop-representative.json').read_bytes();page.locator('#planFile').set_input_files({'name':'plan.json','mimeType':'application/json','buffer':raw});page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.locator('#json').wait_for()
   with page.expect_download() as dl:v.locator('#json').click()
   assert dl.value.path().read_bytes()==raw;browser.close()
 finally:stop(p)
 assert not blocked and not errors,(blocked,errors)
 result={'archive_sha256':hashlib.sha256(ZIP.read_bytes()).hexdigest(),'extraction':str(DEST),'records':records,'reopen_identical':True,'network_scope':'Browser requests restricted to this loopback origin; OS-wide network isolation not asserted.'};(OUT/'representative-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
