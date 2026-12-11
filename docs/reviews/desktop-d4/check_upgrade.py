"""Snapshot the shared D2-D4 library around the local D4 Windows upgrade."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INSTALL = Path(os.environ['LOCALAPPDATA']) / 'ContainerLabDesktop-D2'
spec = importlib.util.spec_from_file_location('previous_upgrade', HERE.parent / 'desktop-d3/check_upgrade.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory():
    record = previous.record_state()
    record['files']['D3 setup'] = sha(ROOT / 'release/desktop-d3/Container-Lab-Desktop-D3-Setup.exe')
    record['programs'] = {p.parent.name: sha(p) for p in (INSTALL / 'app').glob('*/ContainerLab.exe')}
    return record

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('before','rebuild','installed','opened','final'))
    stage = parser.parse_args().stage
    record = inventory()
    baseline = HERE / 'upgrade-before.json'
    if stage in ('rebuild','installed','opened'):
        baseline = HERE / 'upgrade-before-final-installer.json'
    if stage in ('before','rebuild'):
        with baseline.open('x', encoding='utf-8') as stream:
            json.dump(record, stream, indent=2)
    else:
        before = json.loads(baseline.read_bytes())
        assert before['schema'] == record['schema'] == 1
        assert before['files'] == record['files']
        assert before['programs'].items() <= record['programs'].items()
        for table, rows in before['records'].items():
            assert rows.items() <= record['records'][table].items()
        if stage != 'final':
            assert before['records'] == record['records']
        path = HERE / ('upgrade-' + stage + '.json')
        path.write_text(json.dumps(dict(unchanged_prior_records={k:len(v) for k,v in before['records'].items()},
            schema=record['schema'], earlier_payloads_preserved=len(before['programs']), earlier_artifacts=before['files']), indent=2))
