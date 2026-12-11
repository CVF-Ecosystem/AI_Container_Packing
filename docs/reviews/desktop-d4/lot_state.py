from pathlib import Path
import json
import os
import sqlite3
import sys

path = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D2/data/library.sqlite3'
with sqlite3.connect(path.as_uri() + '?mode=ro', uri=True) as db:
    draft = db.execute('SELECT revision, draft_version FROM lots WHERE id=?', (sys.argv[1],)).fetchone()
    runs = db.execute('SELECT id FROM runs WHERE lot_id=? ORDER BY sequence', (sys.argv[1],)).fetchall()
print(json.dumps(dict(draft=draft,runs=runs)))
