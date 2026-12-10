"""Finite cargo CSV UI evidence, Windows Edge, local service only."""
import csv,hashlib,io,json,os,subprocess
from contextlib import contextmanager
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe'
HEAD=['sku','lot','quantity','length_mm','width_mm','height_mm','mass_kg','max_above_kg']
OLD_ISO=ROOT/'docs/reviews/iso-presets/20DC.json'
OLD_CARGO=ROOT/'docs/reviews/editable-cargo/manifest-export.json'
@contextmanager
def app():
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:'),url
   yield url
  finally:
   proc.terminate()
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
def upload(page,data):
 page.locator('#cargoCsvFile').set_input_files({'name':'cargo.csv','mimeType':'text/csv','buffer':data})
 page.wait_for_function("!document.querySelector('#cargoCsvStatus').textContent.includes('Đang kiểm tra')",timeout=10000)
 return page.locator('#cargoCsvStatus').inner_text()
def csvbytes(rows,delimiter=',',bom=False):
 stream=io.StringIO(newline='');writer=csv.writer(stream,delimiter=delimiter,lineterminator='\r\n');writer.writerows(rows)
 return (('\ufeff' if bom else '')+stream.getvalue()).encode('utf-8')
def vals(page):
 return page.locator('#cargoRows > .cargo-row').evaluate_all("rows=>rows.map(r=>Object.fromEntries([...r.querySelectorAll('[data-field]')].map(x=>[x.dataset.field,x.value])))")
def success(page,url):
 page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('1000');page.select_option('#cargoMode','custom')
 with page.expect_download() as event:page.locator('#cargoCsvTemplate').click()
 template=event.value.path().read_bytes();assert template
 assert 'Đã nhập' in upload(page,template)
 page.screenshot(path=OUT/(label+'-before.png'),full_page=True)
 rows=[HEAD,['SKU, \"X\"','Lô; Đỏ','2','500','400','300','10,5','0'],['MẶT HÀNG','Lô B','1','400','300','200','12','20']]
 assert 'Đã nhập' in upload(page,csvbytes(rows,',',True));v=vals(page)
 assert len(v)==2 and v[0]['sku']=='SKU, \"X\"' and v[0]['lot']=='Lô; Đỏ' and v[1]['sku']=='MẶT HÀNG',v
 page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000)
 assert '3/3' in page.locator('#status').inner_text()
 page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
 with page.expect_download() as event:page.frame_locator('#viewer').locator('#json').click()
 bundle=event.value.path().read_bytes();obj=json.loads(bundle);assert len(obj['plan']['placements'])==3
 assert obj['plan']['source']['job_hash']==obj['job']['job_hash']==obj['run']['job_ref']['job_hash']
 assert {x['lot'] for x in obj['job']['cargo_types']}=={'Lô; Đỏ','Lô B'}
 with page.expect_download() as event:page.frame_locator('#viewer').locator('#csv').click()
 layout=event.value.path().read_bytes(); (OUT/(label+'-export.json')).write_bytes(bundle); (OUT/(label+'-export.csv')).write_bytes(layout)
 csvrows=list(csv.DictReader(io.StringIO(layout.decode('utf-8-sig')))); assert len(csvrows)==len(obj['plan']['placements'])
 for row,placement in zip(csvrows,obj['plan']['placements']):
  assert row['UID']==placement['uid'] and row['Run_ID']==obj['run']['run_id'] and row['Plan_hash']==obj['plan']['plan_hash']
  unit=next(u for u in obj['job']['cargo_units'] if u['uid']==row['UID']); typ=next(t for t in obj['job']['cargo_types'] if t['cargo_type_id']==unit['cargo_type_id']); assert row['Lo']==typ['lot']
 previous=vals(page);previous_status=page.locator('#status').inner_text();assert not page.locator('#viewer').is_hidden()
 invalid=[b'\xff\xfe',b'sku;lot;quantity;length_mm;width_mm;height_mm;mass_kg;max_above_kg\nA;L;1;1;1;1;\"1,5\";0',b'sku;lot;quantity;length_mm;width_mm;height_mm;mass_kg;max_above_kg\nA;L;1;1;1;1;1;\"1,5\"',csvbytes([HEAD,rows[1][:-1]]),csvbytes([HEAD,rows[1],['bad','row']]),csvbytes([HEAD+['extra'],rows[1]+['x']]),csvbytes([HEAD[:-1],rows[1][:-1]]),csvbytes([HEAD[:-1]+['sku'],rows[1]]),csvbytes([HEAD,['A','L','101','1','1','1','1','0']]),csvbytes([HEAD,['A','L','0','1','1','1','1','0']]),csvbytes([HEAD,['A','L','1.5','1','1','1','1','0']]),csvbytes([HEAD,['A','L','1','1','1','1','NaN','0']]),('sku,lot,quantity,length_mm,width_mm,height_mm,mass_kg,max_above_kg\n"unfinished').encode(),layout]
 for diagnostic in invalid[1:3]:
  cells=next(csv.reader(io.StringIO(diagnostic.decode()),delimiter=";")); values=next(csv.reader(io.StringIO(diagnostic.decode().splitlines()[1]),delimiter=";")); assert len(cells)==len(values)==8 and values[6 if diagnostic is invalid[1] else 7]=="1,5"
 for i,data in enumerate(invalid):
  msg=upload(page,data);assert page.locator('#cargoCsvStatus').get_attribute('data-error')=='true',(i,msg)
  assert vals(page)==previous and page.locator('#status').inner_text()==previous_status and not page.locator('#viewer').is_hidden(),(i,msg)
 # A validated replacement invalidates the old result, keeps blank as unknown.
 unknown=[HEAD,['HÀNG','Lô C','1','100','100','100','1','']]
 assert 'Đã nhập' in upload(page,csvbytes(unknown,';',False))
 assert page.locator('#viewer').is_hidden() and vals(page)[0]['max_above_kg']==''
 with page.expect_response(lambda response: response.url.endswith('/solve')) as ev:page.locator('#solve').click()
 blank=ev.value.json();assert blank.get('status')=='INCOMPLETE',blank
 assert 'native_certificate' not in blank and 'native_result' not in blank and 'search_attempts' not in blank
 assert any(c.get('id')=='S02' and c.get('status')=='NOT_CHECKED' for c in blank.get('checks',[])),blank
 assert page.locator('#viewer').is_hidden()
 (OUT/(label+'-blank-strength.json')).write_text(json.dumps(blank,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 # Semicolon with unquoted decimal comma, quoted delimiter and BOM.
 sem=[HEAD,['SKU;A','Lô \"C\"','1','120','130','140','1,25','0']]
 assert 'Đã nhập' in upload(page,csvbytes(sem,';',True));assert vals(page)[0]['sku']=='SKU;A'
 assert '1,25' in vals(page)[0]['mass_kg'] or vals(page)[0]['mass_kg']=='1.250'
 # 100 accepted at import boundary; 101 already rejected.
 assert 'Đã nhập' in upload(page,csvbytes([HEAD,['A','L','100','100','100','100','1','0']]))
 assert vals(page)[0]['quantity']=='100'
 # Delayed response must not overwrite subsequent edit.
 page.evaluate("""() => {const original=window.fetch; window.__releaseImport=null; window.fetch=async (...args)=> {const res=await original(...args);if(String(args[0]).includes('/cargo/import-csv')) await new Promise(ok=>window.__releaseImport=ok);return res};}""")
 page.locator('#cargoCsvFile').set_input_files({'name':'race.csv','mimeType':'text/csv','buffer':csvbytes([HEAD,['RACE','L','1','1','1','1','1','0']])})
 page.wait_for_function('window.__releaseImport !== null')
 page.locator('#cargoRows > .cargo-row').first.locator('[data-field="sku"]').fill('USER-EDIT')
 page.evaluate('window.__releaseImport()');page.wait_for_timeout(500)
 assert vals(page)[0]['sku']=='USER-EDIT' and 'bỏ qua' in page.locator('#cargoCsvStatus').inner_text().lower()
 return {'viewport':label,'run_id':obj['run']['run_id'],'job_hash':obj['job']['job_hash'],'plan_hash':obj['plan']['plan_hash'],'json_sha256':hashlib.sha256(bundle).hexdigest(),'invalid_cases':len(invalid),'passed':True}
def run():
 global label
 results=[];errors=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True)
  for label,w,h in [('desktop',1440,960),('phone',390,844)]:
   page=browser.new_page(viewport={'width':w,'height':h});page.on('pageerror',lambda e:errors.append(str(e)))
   with app() as url:results.append(success(page,url));assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
   with app() as url:
    page.goto(url,wait_until='networkidle')
    new=(OUT/(label+'-export.json')).read_bytes()
    page.locator('#planFile').set_input_files({'name':'new.json','mimeType':'application/json','buffer':new});page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=10000)
    assert page.frame_locator('#viewer').locator('#run-id').inner_text()==json.loads(new)['run']['run_id']
    with page.expect_download() as event:page.frame_locator('#viewer').locator('#json').click()
    assert event.value.path().read_bytes()==new
    for old in (OLD_ISO,OLD_CARGO):
     page.locator('#planFile').set_input_files(str(old));page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=10000)
   page.close()
  browser.close()
 assert not errors,errors
 (OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('PASS: desktop/phone CSV template, both separators, 14 invalid cases, race and legacy reopen.')
if __name__=='__main__':
 import tempfile
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True)
 OUT=Path(tempfile.mkdtemp(prefix='cargo-csv-verify-',dir=runs))
 print(f'Writing new verification evidence to {OUT}',flush=True)
 run()
