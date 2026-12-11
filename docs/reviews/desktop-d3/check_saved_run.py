"""Read back the installed worker UI lot and verify the actual selected cargo and plan."""
from collections import Counter
from decimal import Decimal
import json
import os
from pathlib import Path
import sqlite3

here = Path(__file__).resolve().parent
flow = json.loads((here / 'worker-flow.json').read_text(encoding='utf-8-sig'))
db_file = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D2/data/library.sqlite3'
with sqlite3.connect(db_file.as_uri() + '?mode=ro', uri=True) as db:
    records = db.execute(
        'SELECT r.result, v.job FROM lots l JOIN runs r ON r.lot_id=l.id '
        'JOIN input_versions v ON v.lot_id=l.id AND v.version=r.input_version '
        'WHERE l.name=? AND l.draft_version=r.input_version AND r.ok=1', (flow['lot'],)
    ).fetchall()
assert len(records) == 1, 'Expected one successful run belonging to the saved draft'
result, job = map(json.loads, records[0])
bundle = result['bundle']
assert bundle['job'] == job and bundle['plan']['source']['job_hash'] == job['job_hash']
types = {t['cargo_type_id']: t for t in job['cargo_types']}
items = {u['uid']: types[u['cargo_type_id']] for u in job['cargo_units']}
skus = Counter(t['sku'] for t in items.values())
assert skus == {'LY-THUY-TINH': 3, 'KHAY-TRE': 2}
assert {p['uid'] for p in bundle['plan']['placements']} == set(items)
assert Decimal(result['mass_kg']) == sum(Decimal(t['gross_mass_kg']) for t in items.values()) == 37
print(json.dumps({'lot': flow['lot'], 'units': len(items), 'mass_kg': 37, 'skus': skus,
                  'run_id': bundle['run']['run_id'], 'validation': bundle['plan']['plan_validation']},
                 ensure_ascii=False))
