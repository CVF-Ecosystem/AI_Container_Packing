"""Exercise real local viewer XLSX export for old full/partial and a fresh solve."""
import csv, io, json, os, subprocess, tempfile
from pathlib import Path
from openpyxl import load_workbook
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3]
PY=ROOT/'.cvf/runtime/m1-native/venv/Scripts/python.exe'
FULL=ROOT/'docs/reviews/m1-integration/export.json'
PART=ROOT/'docs/reviews/single-container-partial/desktop-partial.json'

def check(path,bundle):
 w=load_workbook(path, data_only=False)
 assert w.sheetnames==['Tổng quan','Review_hien_truong']
 summary={r[0].value:r[1].value for r in list(w.worksheets[0].rows)[3:] if r[0].value is not None}
 assert summary['Job SHA-256']==bundle['job']['job_hash'] and summary['Plan SHA-256']==bundle['plan']['plan_hash'] and summary['Mã lần chạy']==bundle['run']['run_id']
 rows=list(w.worksheets[1].iter_rows(min_row=4)); units={u['uid']:u for u in bundle['job']['cargo_units']}; types={t['cargo_type_id']:t for t in bundle['job']['cargo_types']}; placed={x['uid']:x for x in bundle['plan']['placements']}; unplaced={x['uid']:x for x in bundle['plan']['unplaced']}
 assert {r[0].value for r in rows}==set(units)
 for r in rows:
  uid=r[0].value; typ=types[units[uid]['cargo_type_id']]
  assert r[1].value==typ['sku'] and r[2].value==typ['lot'] and r[1].data_type=='s' and r[2].data_type=='s'
  assert all(c.data_type!='f' for c in r) and all(c.value is None for c in r[19:24])
  if uid in placed:
   p=placed[uid]; assert r[5].value=='Đã xếp' and [x.value for x in r[10:13]]==p['body_size_mm'] and [x.value for x in r[13:16]]==p['body_origin_mm'] and r[16].value==p['orientation']
  else: assert r[5].value=='Chưa xếp' and r[6].value==unplaced[uid]['reason_code'] and all(c.value is None for c in r[10:17])
 for sh in w:
  assert all(c.data_type!='f' for row in sh for c in row)
 assert not w._external_links
 return {'uids':len(rows),'placed':len(placed),'unplaced':len(unplaced),'run':bundle['run']['run_id']}

def check_csv(data,bundle):
 rows=list(csv.DictReader(io.StringIO(data.decode('utf-8-sig')))); placed={x['uid']:x for x in bundle['plan']['placements']}; unplaced={x['uid']:x for x in bundle['plan']['unplaced']}
 assert {r['UID'] for r in rows}==set(placed)|set(unplaced)
 for r in rows:
  assert r['Run_ID']==bundle['run']['run_id'] and r['Plan_hash']==bundle['plan']['plan_hash']
  if r['UID'] in placed:
   p=placed[r['UID']]; assert [int(r[k]) for k in ('X_mm','Y_mm','Z_mm')]==p['body_origin_mm'] and [int(r[k]) for k in ('Dai_mm','Rong_mm','Cao_mm')]==p['body_size_mm']
  else: assert r['Trang_thai']=='UNPLACED' and r['Ly_do']==unplaced[r['UID']]['reason_code'] and all(not r[k] for k in ('X_mm','Y_mm','Z_mm','Dai_mm','Rong_mm','Cao_mm','Huong'))

def main():
 records=[]; errors=[]
 with subprocess.Popen([str(PY),'-B','app/container_app.py','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(os.environ,PYTHONUNBUFFERED='1')) as proc:
  try:
   url=proc.stdout.readline().strip();assert url.startswith('http://127.0.0.1:')
   with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True)
    for label,width,height in [('desktop',1440,960),('phone',390,844)]:
     page=browser.new_page(viewport={'width':width,'height':height});page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url,wait_until='networkidle')
     for case,source in [('full',FULL),('partial',PART)]:
      page.locator('#planFile').set_input_files(str(source));page.wait_for_function("!document.querySelector('#viewer').hidden");v=page.frame_locator('#viewer');v.locator('#planXlsx').wait_for();bundle=json.loads(source.read_bytes()); assert v.locator('#run-id').inner_text()==bundle['run']['run_id']
      if case=='full': v.get_by_role('button',name='STACK-A-001').click();page.screenshot(path=OUT/(label+'-after.png'),full_page=True)
      with page.expect_download() as dl:v.locator('#planXlsx').click()
      path=OUT/(label+'-'+case+'.xlsx');dl.value.save_as(path);records.append({'viewport':label,'case':case,**check(path,bundle)})
      with page.expect_download() as dl:v.locator('#json').click()
      assert dl.value.path().read_bytes()==source.read_bytes()
      with page.expect_download() as dl:v.locator('#csv').click()
      data=dl.value.path().read_bytes();(OUT/(label+'-'+case+'.csv')).write_bytes(data);check_csv(data,bundle)
     page.locator('#cargoMode').select_option('custom');page.locator('#case').select_option('20DC');page.locator('#payload').fill('5000');row=page.locator('#cargoRows > .cargo-row').first
     for key,val in [('sku','=TEST'),('lot','00001'),('quantity','1'),('length_mm','500'),('width_mm','400'),('height_mm','300'),('mass_kg','10'),('max_above_kg','0')]:row.locator('[data-field="'+key+'"]').fill(val)
     page.locator('#solve').click();page.wait_for_function("!document.querySelector('#viewer').hidden",timeout=30000);v=page.frame_locator('#viewer');v.locator('#planXlsx').wait_for()
     with page.expect_download() as dl:v.locator('#json').click()
     raw=dl.value.path().read_bytes();(OUT/(label+'-live.json')).write_bytes(raw);bundle=json.loads(raw)
     with page.expect_download() as dl:v.locator('#csv').click()
     data=dl.value.path().read_bytes();(OUT/(label+'-live.csv')).write_bytes(data);check_csv(data,bundle)
     with page.expect_download() as dl:v.locator('#planXlsx').click()
     path=OUT/(label+'-live.xlsx');dl.value.save_as(path);records.append({'viewport':label,'case':'live',**check(path,bundle)});page.close()
    browser.close()
  finally:proc.terminate();proc.wait(timeout=5)
 assert not errors,errors
 (OUT/'results.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS',json.dumps(records,ensure_ascii=False))
if __name__=='__main__':
 runs=ROOT/'app/local-runs';runs.mkdir(exist_ok=True);OUT=Path(tempfile.mkdtemp(prefix='xlsx-export-verify-',dir=runs));print('Evidence directory:',OUT,flush=True);main()
