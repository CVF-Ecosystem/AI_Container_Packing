"""Prepare disposable D1 and ZIP import sources with independently bound expectations."""

import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
REVIEW = ROOT / 'docs/reviews'
VALID_D1_ID = 'acb94cd1002c4ac9ba06c621f70a245f'
DRAFT_D1_ID = 'da220000000000000000000000000001'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True), encoding='utf-8')


def run_expectation(bundle):
    job, run, plan = (bundle[name] for name in ('job', 'run', 'plan'))
    positions = {row['uid']: row['body_origin_mm'] for row in plan['placements']}
    masses = {row['cargo_type_id']: Decimal(row['gross_mass_kg']) for row in job['cargo_types']}
    mass = sum(masses[row['cargo_type_id']] for row in job['cargo_units'] if row['uid'] in positions)
    return {
        'run_id': run['run_id'],
        'job_id': job['job_id'],
        'job_revision': job['job_revision'],
        'job_hash': job['job_hash'],
        'plan_hash': plan['plan_hash'],
        'placements': positions,
        'mass_kg': str(mass),
    }


def directory_hashes(folder):
    return {p.relative_to(folder).as_posix(): sha(p.read_bytes())
            for p in sorted(folder.rglob('*')) if p.is_file()}


def prepare(folder):
    folder.mkdir(parents=True, exist_ok=False)
    d1 = folder / 'd1-copy'
    d1.mkdir()
    conflict = folder / 'd1-conflict'
    conflict.mkdir()
    runs = folder / 'zip-copy/app/local-runs'
    inputs = runs / 'inputs'
    inputs.mkdir(parents=True)
    prior = json.loads((REVIEW / 'desktop-d1/desktop-flow.json').read_bytes().decode('utf-8-sig'))
    prior_file = Path(prior['savedLotPath'])
    d1_bytes = prior_file.read_bytes()
    d1_run = json.loads(d1_bytes)
    assert d1_run['id'] == VALID_D1_ID and prior_file.stem == VALID_D1_ID
    assert sha(d1_bytes) == prior['retainedFileSha256'].lower()
    (d1 / prior_file.name).write_bytes(d1_bytes)
    d1_draft = dict(d1_run, id=DRAFT_D1_ID, name='D2 independent imported draft', result=None)
    write_json(d1 / (DRAFT_D1_ID + '.json'), d1_draft)
    conflict_d1 = dict(d1_run, name='D2 independent conflicting lot name')
    write_json(conflict / prior_file.name, conflict_d1)
    (d1 / 'broken-d1.json').write_bytes(b'{broken-D1}')
    (runs / 'broken-zip.json').write_bytes(b'{broken-ZIP}')
    expected = {'d1_run': run_expectation(d1_run['result']['bundle']), 'zip_runs': []}
    for path in sorted((REVIEW / 'm3-datamock-comparison').glob('*-snapshot.json')):
        raw = path.read_bytes()
        (runs / (sha(raw) + '.json')).write_bytes(raw)
        expected['zip_runs'].append(run_expectation(json.loads(raw)))
    assert len(expected['zip_runs']) == 2
    job_bytes = (REVIEW / 'measurement-atomic-cargo/datamock-base-job.json').read_bytes()
    job = json.loads(job_bytes)
    job_key = json.dumps([job['job_id'], job['job_revision']], separators=(',', ':'))
    (inputs / (sha(job_bytes) + '.json')).write_bytes(job_bytes)
    write_json(inputs / 'active.json', {'job': job, 'known': {job_key: job['job_hash']}})
    expected['zip_job_without_run'] = {key: job[key] for key in ('job_id', 'job_revision', 'job_hash')}
    expected['source_hashes'] = directory_hashes(folder)
    write_json(folder / 'expected.json', expected)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    prepare(parser.parse_args().folder)
