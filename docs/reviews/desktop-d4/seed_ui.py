"""Prepare named synthetic inputs via the installed editor's public operations."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INSTALL = Path(sys.argv[1]).resolve().parent
DATA = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D2/data'

def rpc(action, **args):
    out = subprocess.run([str(INSTALL/'runtime/python/python.exe'), '-E','-s','-B',
        str(INSTALL/'desktop/d2/result_view.py'), '--rpc', str(DATA)], cwd=INSTALL,
        input=json.dumps({'action':action,'args':args}).encode(), capture_output=True, check=True)
    value = json.loads(out.stdout)
    if not value['ok']:
        raise ValueError(value)
    return value

def seed(label, rows, mode, payload):
    name = 'D4-' + label + '-' + str(time.time_ns())[-12:]
    lot = rpc('create', name=name)['lot']
    saved = rpc('cargo_save', id=lot['id'], name=name, expected_revision=lot['revision'],
        preset='20DC', payload=payload, goal_mode=mode, rows=rows)['lot']
    return {'name':name,'id':lot['id'],'revision':saved['revision']}

def row(sku, mass, required):
    return dict(sku=sku,lot='D4',quantity=1,length_mm=300,width_mm=200,height_mm=100,
                mass_kg=str(mass),max_above_kg='0',required=required)

partial = [row('000211',6,True),row('000212',6,False),row('000213',11,False)]
heavy = json.loads((HERE.parent/'cancel-timeout/native-timeout-plan.json').read_bytes())
cases = {
    'partial':seed('partial',partial,'BEST_FEASIBLE_PARTIAL','10'),
    'failure':seed('load',partial,'CAN_ALL_FIT','10'),
    'deadline':seed('deadline',heavy['cargo_rows'],'BEST_FEASIBLE_PARTIAL','2200'),
}
(HERE/'installed-test-lots.json').write_text(json.dumps(cases,indent=2))
