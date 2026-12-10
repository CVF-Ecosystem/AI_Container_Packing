"""Independent Excel-vs-CSV manifest E2E on Edge; output goes to a disposable local run."""
import csv,hashlib,io,json,os,subprocess,tempfile,zipfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from openpyxl import Workbook
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3]; PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe'
OLD_ISO=ROOT/'docs/reviews/iso-presets/20DC.json';OLD_CARGO=ROOT/'docs/reviews/editable-cargo/manifest-export.json';OLD_CSV=ROOT/'docs/reviews/cargo-csv/desktop-export.json'
HEAD=['sku','lot','quantity','length_mm','width_mm','height_mm','mass_kg','max_above_kg']
ROWS=[['000123','Lô, Đỏ',2,500,400,300,10.5,0],['000124','Lô B',1,400,300,200,12,20]]
@contextmanager
def app():
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:'),url;yield url
  finally:
   proc.terminate()
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
def book(rows=ROWS,mode=None):
 w=Workbook();s=w.active;s.append(HEAD)
 for row in rows:s.append(row)
 if mode=='formula':s['G2']='=1+1'
 if mode=='boolean':s['G2']=True
 if mode=='date':s['G2']=datetime(2026,1,1)
 if mode=='error':s['G2']='#VALUE!';s['G2'].data_type='e'
 if mode=='numeric_id':s['A2']=123
 if mode=='duplicate':s['B1']='sku'
 if mode=='extra':s['I1']='extra'
 if mode=='missing':s['H1']=None
 if mode=='merged':s.merge_cells('A2:B2')
 if mode=='multiple':w.create_sheet('Other')
 if mode=='hidden':w.create_sheet('Other').sheet_state='hidden'
 out=io.BytesIO();w.save(out);return out.getvalue()
def patch_zip(data,name,fn):
 src=zipfile.ZipFile(io.BytesIO(data));out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as target:
  for info in src.infolist():
   b=src.read(info.filename)
   if info.filename==name:b=fn(b)
   target.writestr(info,b)
 return out.getvalue()
def csvdata(rows=ROWS):
 s=io.StringIO(newline='');c=csv.writer(s,lineterminator='\r\n');c.writerow(HEAD);c.writerows(rows);return s.getvalue().encode('utf-8')
def val(page):return page.locator('#cargoRows > .cargo-row').evaluate_all("rs=>rs.map(r=>Object.fromEntries([...r.querySelectorAll('[data-field]')].map(x=>[x.dataset.field,x.value])))")
def upload(page,selector,data,name):
 page.locator(selector).set_input_files({'name':name,'mimeType':'application/octet-stream','buffer':data});page.wait_for_function("!document.querySelector('#cargoCsvStatus').textContent.includes('Đang kiểm tra')",timeout=15000);return page.locator('#cargoCsvStatus').inner_text()
def solve(page):
 page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000)
 v=page.frame_locator('#viewer');v.locator('#count').wait_for()
 with page.expect_download() as ev:v.locator('#json').click()
 return ev.value.path().read_bytes()
def perform(page,url,label):
 page.goto(url,wait_until='networkidle');page.select_option('#case','20DC');page.locator('#payload').fill('1000');page.select_option('#cargoMode','custom')
 with page.expect_download() as ev:page.locator('#cargoXlsxTemplate').click()
 template=ev.value.path().read_bytes();(OUT/(label+'-template.xlsx')).write_bytes(template)
 assert 'Đã nhập' in upload(page,'#cargoXlsxFile',template,'template.xlsx')
 page.screenshot(path=OUT/(label+'-before.png'),full_page=True)
 assert 'Đã nhập' in upload(page,'#cargoCsvFile',csvdata(),'cargo.csv');csv_rows=val(page);csv_json=solve(page);csv_bundle=json.loads(csv_json);(OUT/(label+'-csv-source-export.json')).write_bytes(csv_json)
 assert 'Đã nhập' in upload(page,'#cargoXlsxFile',book(),'cargo.xlsx');assert page.locator('#viewer').is_hidden();xlsx_rows=val(page)
 assert csv_rows==xlsx_rows and xlsx_rows[0]['sku']=='000123' and xlsx_rows[0]['lot']=='Lô, Đỏ',(csv_rows,xlsx_rows)
 string_rows=[[str(v) for v in row] for row in ROWS]
 assert 'Đã nhập' in upload(page,'#cargoXlsxFile',book(string_rows),'string-numbers.xlsx');assert val(page)==csv_rows
 xlsx_json=solve(page);bundle=json.loads(xlsx_json);assert csv_bundle['job']==bundle['job'];assert len(bundle['plan']['placements'])==3
 assert all(c['status']=='PASS' for c in bundle['plan']['checks'] if c['required'])
 (OUT/(label+'-export.json')).write_bytes(xlsx_json)
 with page.expect_download() as ev:page.frame_locator('#viewer').locator('#csv').click()
 layout=ev.value.path().read_bytes();(OUT/(label+'-export.csv')).write_bytes(layout)
 entries=list(csv.DictReader(io.StringIO(layout.decode('utf-8-sig'))));assert len(entries)==3 and {e['UID'] for e in entries}=={p['uid'] for p in bundle['plan']['placements']}
 assert all(e['Run_ID']==bundle['run']['run_id'] and e['Plan_hash']==bundle['plan']['plan_hash'] for e in entries)
 page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
 previous=val(page);status=page.locator('#status').inner_text()
 invalid=[('invalid.zip',b'not a zip'),('malformed-xml.xlsx',patch_zip(book(),'xl/worksheets/sheet1.xml',lambda b:b'<broken')),('formula.xlsx',book(mode='formula')),('cached-formula.xlsx',patch_zip(book(mode='formula'),'xl/worksheets/sheet1.xml',lambda b:b.replace(b'<f>1+1</f><v></v>',b'<f>1+1</f><v>2</v>'))),('bool.xlsx',book(mode='boolean')),('date.xlsx',book(mode='date')),('error.xlsx',book(mode='error')),('numeric-id.xlsx',book(mode='numeric_id')),('duplicate.xlsx',book(mode='duplicate')),('extra.xlsx',book(mode='extra')),('missing.xlsx',book(mode='missing')),('merged.xlsx',book(mode='merged')),('multiple.xlsx',book(mode='multiple')),('hidden.xlsx',book(mode='hidden')),('over-100.xlsx',book([['A','L',101,1,1,1,1,0]])),('aggregate-row3.xlsx',book([['A','L',60,1,1,1,1,0],['B','L',50,1,1,1,1,0]])),('zero.xlsx',book([['A','L',0,1,1,1,1,0]])),('fraction.xlsx',book([['A','L',1.5,1,1,1,1,0]])),('too-big.xlsx',b'x'*2000001),('legacy.xls',template)]
 # 100% synthetic negative workbooks; all errors must preserve the form and current result.
 for name,data in invalid:
  msg=upload(page,'#cargoXlsxFile',data,name);assert page.locator('#cargoCsvStatus').get_attribute('data-error')=='true',(name,msg)
  if name=='aggregate-row3.xlsx': assert '3' in msg,(name,msg)
  assert val(page)==previous and page.locator('#status').inner_text()==status and not page.locator('#viewer').is_hidden(),(name,msg)
 hundred=book([['TINY','LÔ-100',100,100,100,100,1,0]])
 assert 'Đã nhập' in upload(page,'#cargoXlsxFile',hundred,'hundred.xlsx') and val(page)[0]['quantity']=='100'
 unknown=book([['000010','Lô trống',1,100,100,100,1,None]])
 assert 'Đã nhập' in upload(page,'#cargoXlsxFile',unknown,'unknown.xlsx');assert page.locator('#viewer').is_hidden() and val(page)[0]['max_above_kg']==''
 with page.expect_response(lambda rsp:rsp.url.endswith('/solve')) as ev:page.locator('#solve').click()
 missing=ev.value.json();assert missing['status']=='INCOMPLETE' and any(x.get('id')=='S02' and x.get('status')=='NOT_CHECKED' for x in missing.get('checks',[]));assert 'native_result' not in missing
 (OUT/(label+'-blank.json')).write_text(json.dumps(missing,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 # Late Excel response must not overwrite a more recent edit.
 page.evaluate("""() => {const orig=window.fetch;window.__releaseXlsx=null;window.fetch=async(...args)=>{const res=await orig(...args);if(String(args[0]).includes('/cargo/import-xlsx'))await new Promise(ok=>window.__releaseXlsx=ok);return res}}""")
 page.locator('#cargoXlsxFile').set_input_files({'name':'race.xlsx','mimeType':'application/octet-stream','buffer':book()});page.wait_for_function('window.__releaseXlsx!==null');page.locator('#cargoRows > .cargo-row').first.locator('[data-field="sku"]').fill('USER-EDIT');page.evaluate('window.__releaseXlsx()');page.wait_for_timeout(500);assert val(page)[0]['sku']=='USER-EDIT'
 # A newer CSV import supersedes an in-flight XLSX response.
 page.evaluate('window.__releaseXlsx=null')
 page.locator('#cargoXlsxFile').set_input_files({'name':'race.xlsx','mimeType':'application/octet-stream','buffer':book()});page.wait_for_function('window.__releaseXlsx!==null')
 assert 'Đã nhập' in upload(page,'#cargoCsvFile',csvdata([['CSV-NEW','L',1,100,100,100,1,0]]),'new.csv')
 page.evaluate('window.__releaseXlsx()');page.wait_for_timeout(500);assert val(page)[0]['sku']=='CSV-NEW'
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 return {'viewport':label,'job_hash':bundle['job']['job_hash'],'csv_job_hash':csv_bundle['job']['job_hash'],'run_id':bundle['run']['run_id'],'plan_hash':bundle['plan']['plan_hash'],'json_sha256':hashlib.sha256(xlsx_json).hexdigest(),'invalid_cases':len(invalid),'passed':True}
def main():
 results=[];errors=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True)
  for label,w,h in [('desktop',1440,960),('phone',390,844)]:
   page=browser.new_page(viewport={'width':w,'height':h});page.on('pageerror',lambda e:errors.append(str(e)))
   with app() as url:results.append(perform(page,url,label))
   with app() as url:
    page.goto(url,wait_until='networkidle')
    for old in (OUT/(label+'-export.json'),OLD_ISO,OLD_CARGO,OLD_CSV):
     oldbytes=old.read_bytes();page.locator('#planFile').set_input_files(str(old));page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=10000)
     v=page.frame_locator('#viewer');v.locator('#run-id').wait_for();assert v.locator('#run-id').inner_text()==json.loads(oldbytes)['run']['run_id']
     if old==OUT/(label+'-export.json'):
      with page.expect_download() as ev:v.locator('#json').click()
      assert ev.value.path().read_bytes()==oldbytes
   page.close()
  browser.close()
 assert not errors,errors
 (OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS: XLSX vs CSV, template, blank/zero, 20 rejects, race and reopen on desktop/phone')
if __name__=='__main__':
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True);OUT=Path(tempfile.mkdtemp(prefix='cargo-xlsx-verify-',dir=runs));print('Evidence directory:',OUT,flush=True);main()
