"""Check the exact installed D3 payload against its installer and exercise its RPC."""

from collections import Counter
from contextlib import closing
from copy import deepcopy
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import uuid
from zipfile import ZipFile

from openpyxl import Workbook


ROOT = Path(__file__).resolve().parents[3]
INSTALLER = ROOT / 'release/desktop-d3/Container-Lab-Desktop-D3-Setup.exe'
STAGING = ROOT / '.cvf/runtime'
HEADERS = ['sku', 'lot', 'quantity', 'length_mm', 'width_mm', 'height_mm',
           'mass_kg', 'max_above_kg']


def digest(value):
    return hashlib.sha256(value).hexdigest()


def fixtures(folder):
    five = [['000101', 'L Review A', 2, 300, 250, 200, 7.5, 0],
            ['000102', 'L Review B', 3, 250, 200, 150, 5, 0]]
    hundred = [['R100', 'L Review 100', 100, 100, 100, 100, 1, 0]]
    invalid = [['TRAP-A', 'First', 1, 250, 200, 150, 5, 0],
               ['TRAP-B', 'Middle', 0, 250, 200, 150, 5, 0],
               ['TRAP-C', 'Last', 1, 250, 200, 150, 5, 0]]
    for name, rows in (('valid-5', five), ('valid-100', hundred), ('invalid-middle', invalid)):
        with (folder / f'{name}.csv').open('w', newline='', encoding='utf-8') as output:
            csv.writer(output).writerows([HEADERS, *rows])
        workbook = Workbook()
        workbook.active.title = 'Cargo'
        for row in [HEADERS, *rows]:
            workbook.active.append(row)
        workbook.save(folder / f'{name}.xlsx')
        workbook.close()
    paste = [HEADERS + ['required'],
             ['000211', 'P Review A', 2, 300, 250, 200, 7.5, 0, 'true'],
             ['000212', 'P Review B', 3, 250, 200, 150, 5, 0, 'false']]
    tsv = '\r\n'.join('\t'.join(map(str, row)) for row in paste)
    (folder / 'paste-5.tsv').write_bytes(tsv.encode())
    return tsv


def verify_payload(executable, payload):
    install = executable.parent
    with ZipFile(payload) as archive:
        names = archive.namelist()
        assert len(set(names)) == len(names)
        manifest = json.loads(archive.read('PACKAGE-MANIFEST.json'))
        assert manifest['product'] == 'Container Lab Desktop D3'
        assert set(names) - {'PACKAGE-MANIFEST.json'} == set(manifest['files'])
        for name in names:
            data = archive.read(name)
            assert data == (install / name).read_bytes(), name
            if name != 'PACKAGE-MANIFEST.json':
                assert manifest['files'][name] == {'bytes': len(data), 'sha256': digest(data)}, name
        for name, expected in manifest['build_source_sha256'].items():
            assert digest((ROOT / name).read_bytes()) == expected, name
    return {
        'installer_sha256': digest(INSTALLER.read_bytes()),
        'embedded_payload_sha256': digest(payload.read_bytes()),
        'installed_executable_sha256': digest(executable.read_bytes()),
        'verified_installed_files': len(names),
        'verified_source_inputs': manifest['build_source_sha256'],
    }


def read_library(data):
    with closing(sqlite3.connect((data / 'library.sqlite3').as_uri() + '?mode=ro', uri=True)) as db:
        return [db.execute(f'SELECT * FROM {table} ORDER BY rowid').fetchall()
                for table in ('lots', 'input_versions', 'runs')]


def verify_reviewed_ui(executable, observation):
    """Bind separately captured keyboard/UI observations to committed Jobs and run."""
    observed = json.loads(observation.read_text(encoding='utf-8-sig'))
    assert Path(observed['executable']).resolve() == executable
    assert observed['sha256'].lower() == digest(executable.read_bytes())
    database = executable.parents[2] / 'data/library.sqlite3'
    with closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)) as db:
        identity, draft_version = db.execute(
            'SELECT id, draft_version FROM lots WHERE name=?', (observed['lot'],)
        ).fetchone()
        inputs = {version: json.loads(source) for version, source in db.execute(
            'SELECT version, job FROM input_versions WHERE lot_id=? ORDER BY version', (identity,)
        )}
        runs = [(run_id, version, json.loads(result)) for run_id, version, result in db.execute(
            'SELECT id, input_version, result FROM runs WHERE lot_id=?', (identity,)
        )]

    def inventory(job):
        skus = {row['cargo_type_id']: row['sku'] for row in job['cargo_types']}
        return Counter((skus[unit['cargo_type_id']], unit['required']) for unit in job['cargo_units'])

    edited = [version for version, job in inputs.items()
              if inventory(job) == {('000211', True): 4, ('000212', False): 3}]
    assert edited, 'No saved version contains the exact manually edited + pasted partial lot.'
    hundred = [version for version, job in inputs.items()
               if sum(inventory(job).values()) == 100 and
               {sku for sku, _ in inventory(job)} == {'R100'}]
    assert hundred and draft_version in hundred
    assert len(runs) == 1, 'An invalid draft attempt must leave no solve record.'
    run_id, version, result = runs[0]
    assert version in hundred and result['ok']
    bundle = result['bundle']
    assert bundle['job'] == inputs[version] and result['units'] == 100
    assert bundle['run']['run_id'] == run_id
    assert len(bundle['plan']['placements']) == 100
    assert {item['uid'] for item in bundle['job']['cargo_units']} == {
        item['uid'] for item in bundle['plan']['placements']
    }
    assert Decimal(result['mass_kg']) == Decimal(100)
    return {'lot': observed['lot'], 'lot_id': identity, 'edited_partial_version': edited[-1],
            'keyboard_paste_and_edit_inventory': {'000211 required': 4, '000212 optional': 3},
            'total_stored_runs': len(runs), 'hundred_unit_version': version, 'hundred_unit_run_id': run_id,
            'hundred_unit_job_hash': inputs[version]['job_hash']}


def exercise(executable, folder):
    def rpc(action, **args):
        root = executable.parent
        result = subprocess.run(
            [str(root / 'runtime/python/python.exe'), '-E', '-s', '-B',
             str(root / 'desktop/d2/cargo_editor.py'), '--rpc', str(data)],
            input=json.dumps({'action': action, 'args': args}).encode(),
            capture_output=True, check=True, timeout=65, cwd=root,
        )
        return json.loads(result.stdout)

    def good(action, **args):
        result = rpc(action, **args)
        assert result['ok'], result
        return result

    data = folder / 'library'
    paste = fixtures(folder)
    name = 'D3 independent packaged RPC'
    lot = good('create', name=name)['lot']
    initial = good('cargo_open', id=lot['id'])
    assert sum(row['quantity'] for row in initial['rows']) == 5
    assert initial['lot']['preset'] == '20DC'

    good_csv = good('cargo_preview', path=str(folder / 'valid-5.csv'))['rows']
    good_xlsx = good('cargo_preview', path=str(folder / 'valid-5.xlsx'))['rows']
    assert good_csv == good_xlsx and [row['sku'] for row in good_csv] == ['000101', '000102']
    rows = good('cargo_preview', paste=paste)['rows']
    assert [row['required'] for row in rows] == [True, False]
    rows[0].update(quantity=4, dimension_mode='CONSERVATIVE',
                   physical_bulge_faces_mm=[1, 2, 3, 4, 5, 6],
                   uncertainty_reserve_faces_mm=[1, 0, 1, 0, 0, 0])
    options = {'id': lot['id'], 'expected_revision': lot['revision'], 'name': name,
               'preset': '20DC', 'payload': '1000', 'goal_mode': 'BEST_FEASIBLE_PARTIAL'}
    saved = good('cargo_save', rows=rows, **options)
    reopened = good('cargo_open', id=lot['id'])
    assert reopened == saved
    assert reopened['rows'][0]['quantity'] == 4
    assert [row['required'] for row in reopened['rows']] == [True, False]
    assert reopened['rows'][0]['physical_bulge_faces_mm'] == [1, 2, 3, 4, 5, 6]
    assert reopened['rows'][0]['uncertainty_reserve_faces_mm'] == [1, 0, 1, 0, 0, 0]
    options['expected_revision'] = reopened['lot']['revision']

    before = read_library(data)
    failures = {}
    for suffix in ('csv', 'xlsx'):
        filename = f'invalid-middle.{suffix}'
        error = rpc('cargo_preview', path=str(folder / filename))
        assert not error['ok'] and (error['row'], error['column'], error['field']) == (3, 'C', 'quantity')
        assert 'Dòng 3' in error['error'] and 'cột C' in error['error']
        failures[filename] = error['error']
    invalid = deepcopy(reopened['rows'])
    invalid[1]['quantity'] = 0
    error = rpc('cargo_save', rows=invalid, **options)
    assert not error['ok'] and (error['row'], error['field']) == (2, 'quantity')
    assert good('cargo_open', id=lot['id']) == reopened
    assert read_library(data) == before
    failures['invalid_inline_save'] = error['error']

    final_rows = good('cargo_preview', path=str(folder / 'valid-100.xlsx'))['rows']
    options['goal_mode'] = 'CAN_ALL_FIT'
    final = good('cargo_save', rows=final_rows, **options)
    solved = good('solve', id=lot['id'], expected_revision=final['lot']['revision'],
                  request_id=uuid.uuid4().hex)
    assert solved['run']['ok'] and solved['run']['units'] == 100
    detail = good('run', id=lot['id'], run_id=solved['run']['id'])['run']
    job, bundle = detail['job'], detail['result']['bundle']
    assert bundle['job'] == job
    assert bundle['plan']['source']['job_hash'] == job['job_hash']
    assert {item['uid'] for item in job['cargo_units']} == {item['uid'] for item in bundle['plan']['placements']}
    assert Counter(item['sku'] for item in job['cargo_types']) == {'R100': 1}
    assert Decimal(detail['result']['mass_kg']) == Decimal(100)
    return {
        'initial_sample_units': 5,
        'csv_xlsx_import_parity': True,
        'saved_reopened_partial_rows': reopened['rows'],
        'failed_import_and_edit_diagnostics': failures,
        'invalid_inputs_preserved_all_library_rows': True,
        'native_solve': {'units': 100, 'mass_kg': 100, 'run_id': solved['run']['id'],
                         'job_hash': job['job_hash'], 'validation': bundle['plan']['plan_validation']},
    }


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--prepare-fixtures':
        folder = Path(sys.argv[2]).resolve()
        if STAGING.resolve() not in folder.parents:
            raise SystemExit('Create review fixtures in a distinct directory under .cvf/runtime.')
        folder.mkdir(exist_ok=False)
        fixtures(folder)
    else:
        exe, payload, *observations = (Path(arg).resolve(strict=True) for arg in sys.argv[1:])
        report = verify_payload(exe, payload)
        with tempfile.TemporaryDirectory(prefix='d3-independent-rpc-', dir=STAGING) as temporary:
            report['finite_rpc'] = exercise(exe, Path(temporary))
        if observations:
            report['installed_window_readback'] = verify_reviewed_ui(exe, observations[0])
        print(json.dumps(report, ensure_ascii=True, indent=2))
