import json, subprocess, uuid
from pathlib import Path
root=Path('.cvf/runtime/d5-ui').resolve()
root.mkdir(parents=True, exist_ok=True)
install=json.loads(Path('docs/reviews/desktop-d5/installation.json').read_text(encoding='utf-8-sig'))
app=Path(install['exe']).parent
python=app/'runtime/python/python.exe'
script=app/'desktop/d2/transfer.py'
def rpc(data,action,args):
    r=subprocess.run([str(python),'-E','-s','-B',str(script),'--rpc',str(data)],input=json.dumps({'action':action,'args':args}).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=app,check=True)
    out=json.loads(r.stdout)
    assert out['ok'],out
    return out
for tag in ('sender','recover'):
    data=root/(tag+'-'+uuid.uuid4().hex)
    created=rpc(data,'create',{'name':'D5 UI '+tag+' unique','payload':'1000'})
    id=created['lot']['id']
    target=root/('inbound.cllot' if tag=='sender' else 'recovery.clbackup')
    rpc(data,'export_lot' if tag=='sender' else 'backup_library',{'id':id,'path':str(target)} if tag=='sender' else {'path':str(target)})
    print(tag,id,target)
(root/'invalid.cllot').write_text('{bad json',encoding='utf-8')
