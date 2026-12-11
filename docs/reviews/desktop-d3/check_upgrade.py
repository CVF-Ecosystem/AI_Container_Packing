"""Compare pre-upgrade D2 records and executable identities with the installed D3 library."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D2/data/library.sqlite3'
START = Path(os.environ['APPDATA']) / 'Microsoft/Windows/Start Menu/Programs/Container Lab Desktop D2.lnk'
TABLES = {'lots': ('id',), 'input_versions': ('lot_id', 'version'), 'runs': ('id',)}


def record_state():
    with sqlite3.connect(DATA.as_uri() + '?mode=ro', uri=True) as db:
        db.row_factory = sqlite3.Row
        records = {}
        for table, columns in TABLES.items():
            records[table] = {}
            for row in db.execute('SELECT * FROM ' + table):
                key = json.dumps([row[col] for col in columns], separators=(',', ':'))
                data = json.dumps(dict(row), sort_keys=True, ensure_ascii=False).encode()
                records[table][key] = hashlib.sha256(data).hexdigest()
        version = db.execute('PRAGMA user_version').fetchone()[0]
    paths = [START, ROOT / 'release/desktop/Container-Lab-Windows-x64-Setup.exe',
             ROOT / 'release/desktop-d2/Container-Lab-Desktop-D2-Setup.exe']
    return {'schema': version, 'records': records,
            'files': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=('before', 'after'))
    phase = parser.parse_args().phase
    path = HERE / 'upgrade-before.json'
    state = record_state()
    if phase == 'before':
        with path.open('x', encoding='utf-8') as f:
            json.dump(state, f, indent=2)
    else:
        old = json.loads(path.read_text())
        assert old['schema'] == state['schema'] == 1 and old['files'] == state['files']
        for table, items in old['records'].items():
            for key, digest in items.items():
                assert state['records'][table].get(key) == digest, (table, key)
        result = {'all_prior_records_unchanged': True, 'schema': state['schema'],
                  'verified_prior_counts': {t: len(items) for t, items in old['records'].items()},
                  'unchanged_files': state['files']}
        (HERE / 'upgrade-after.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(json.dumps(result, ensure_ascii=False))
