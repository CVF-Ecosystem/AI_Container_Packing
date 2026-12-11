"""Compare the UI-exported workbook against the frozen sender facts."""
import importlib.util
import json
import hashlib
from pathlib import Path

base = Path(__file__).resolve().parent
record = json.loads((base / 'same-host-ui-history.json').read_text(encoding='utf-8-sig'))
spec = importlib.util.spec_from_file_location('receiver', base / 'receiver/verify_received.py')
receiver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(receiver)
raw = Path(record['workbook']).read_bytes()
actual = receiver.workbook_facts(raw)
expected = json.loads((base / 'receiver/expected.json').read_text(encoding='utf-8'))['workbooks']
assert actual in expected
assert hashlib.sha256(raw).hexdigest() == record['workbookSha256']
assert actual == record['actual']
print('Matched frozen sender:', actual['run'], 'revision', actual['revision'], 'UIDs', len(actual['uids']))
