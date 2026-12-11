"""Freeze a synthetic sender lot and expected workbook data from the accepted D4 run records."""
from decimal import Decimal
from pathlib import Path
import hashlib
import json
import os
import sqlite3
import sys

from receiver.verify_received import rpc

HERE = Path(__file__).resolve().parent
OLDER = HERE.parent/'desktop-d4'
DEST = HERE/'receiver'

def main(package):
    data = Path(os.environ['LOCALAPPDATA'])/'ContainerLabDesktop-D2/data'
    lot = json.loads((OLDER/'independent-ui-readback.json').read_bytes())['exported_comparison_sides']['a']['lot_id']
    source = DEST/'example.cllot'
    rpc(package,data,'export_lot',id=lot,path=str(source))
    expect = []
    with sqlite3.connect((data/'library.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
        rows = db.execute('SELECT r.id,r.input_version,r.result,i.job FROM runs r JOIN input_versions i ON i.lot_id=r.lot_id AND i.version=r.input_version WHERE r.lot_id=? ORDER BY r.sequence',(lot,))
        for run,version,raw,jraw in rows:
            j = json.loads(jraw)
            b = json.loads(raw)['bundle']
            pl = {x['uid']:x for x in b['plan']['placements']}
            types = {x['cargo_type_id']:x for x in j['cargo_types']}
            units=[]
            mass=Decimal(0)
            for u in sorted(j['cargo_units'],key=lambda x:x['uid']):
                cargo=types[u['cargo_type_id']]
                placement=pl[u['uid']]
                mass+=Decimal(cargo['gross_mass_kg'])
                x,y,z=map(str,placement['body_origin_mm'])
                units.append({'A':u['uid'],'B':cargo['sku'],'F':'Đã xếp','N':x,'O':y,'P':z})
            expect.append(dict(lot=lot,revision=str(version),run=run,plan=b['plan']['plan_hash'],mass=format(mass,'f'),payload=j['container']['payload_kg'],uids=units))
    assert len(expect)==3, 'Unexpected synthetic sender history'
    out=dict(id=lot,exe_sha256=hashlib.sha256((package/'ContainerLab.exe').read_bytes()).hexdigest(),file_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),workbooks=expect)
    (DEST/'expected.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
