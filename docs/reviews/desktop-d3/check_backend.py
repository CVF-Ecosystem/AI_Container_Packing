"""Exercise D3 RPC, unchanged D2 storage, real files and native solve locally."""

from contextlib import closing
from copy import deepcopy
import csv
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import uuid
from xml.etree import ElementTree as ET
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EDITOR = ROOT / 'desktop/d3/cargo_editor.py'
D2 = ROOT / 'desktop/d2/storage.py'
XLSX = ROOT / 'app/mau-danh-sach-kien.xlsx'
FIELDS = ('sku', 'lot', 'quantity', 'length_mm', 'width_mm', 'height_mm', 'mass_kg', 'max_above_kg')
ITEMS = [('CARTON', 'LOT', 50, 100, 90, 80, '1.000', '0'),
         ('CARTON', 'LOT', 25, 80, 80, 70, '0.500', '0'),
         ('CARTON', 'LOT-3', 25, 100, 100, 100, '1.500', '0')]


def call(data, action, *, script=EDITOR, **args):
    result = subprocess.run([sys.executable, '-E', '-s', '-B', script, '--rpc', data],
                            input=json.dumps({'action': action, 'args': args}).encode(),
                            capture_output=True, cwd=ROOT, check=True, timeout=70)
    return json.loads(result.stdout)


def ok(data, action, **args):
    result = call(data, action, **args)
    assert result['ok'], result
    return result


def open_cargo(data, lot):
    return ok(data, 'cargo_open', id=lot['id'])


def args_for(view, **changes):
    lot = view['lot']
    return {'id': lot['id'], 'expected_revision': lot['revision'], 'name': lot['name'],
            'preset': lot['preset'], 'payload': lot['payload'], 'rows': view['rows'],
            'goal_mode': view['goal_mode'], **changes}


def workbook(path, invalid=False):
    sheet_name = 'xl/worksheets/sheet1.xml'
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    with ZipFile(XLSX) as source, ZipFile(path, 'w') as target:
        for name in source.namelist():
            content = source.read(name)
            if name == sheet_name:
                sheet = ET.fromstring(content)
                table = sheet.find(ns + 'sheetData')
                sample = deepcopy(table[1])
                table.remove(table[1])
                for number, values in enumerate(ITEMS, start=2):
                    row = deepcopy(sample)
                    row.set('r', str(number))
                    for entry, value in zip(row, values, strict=True):
                        column = entry.get('r')[0]
                        entry.set('r', column + str(number))
                        entry.find(ns + 'v').text = str(value)
                        if invalid and number == 3 and column == 'E':
                            ET.SubElement(entry, ns + 'f').text = '1+1'
                    table.append(row)
                content = ET.tostring(sheet)
            target.writestr(name, content)


def csv_file(path, *, bad_width=False):
    with path.open('w', newline='', encoding='utf-8-sig') as target:
        writer = csv.writer(target)
        writer.writerow(FIELDS)
        for index, values in enumerate(ITEMS):
            writer.writerow((*values[:4], 0, *values[5:]) if bad_width and index == 1 else values)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def fresh_run(data, view):
    lot = view['lot']
    run = ok(data, 'solve', id=lot['id'], expected_revision=lot['revision'], request_id=uuid.uuid4().hex)['run']
    assert run['ok'], run
    return ok(data, 'run', id=lot['id'], run_id=run['id'])['run']


def check_inherited(data, scratch):
    d1 = scratch / 'd1'
    d1.mkdir()
    source_id = uuid.uuid4().hex
    record = d1 / (source_id + '.json')
    record.write_text(json.dumps({'id': source_id, 'name': 'D1', 'result': None,
                                  'created_utc': '2026-12-11T01:00:00Z'}), encoding='utf-8')
    assert ok(data, 'import_d1', script=D2, path=str(d1))['report']['imported'] == 1
    frozen = open_cargo(data, {'id': source_id})
    assert ok(data, 'cargo_save', **args_for(frozen)) == frozen
    altered = deepcopy(frozen['rows'])
    altered[0]['quantity'] = 4
    refused = call(data, 'cargo_save', **args_for(frozen, rows=altered))
    assert refused['field'] == 'preset' and open_cargo(data, {'id': source_id}) == frozen, refused
    converted = ok(data, 'cargo_save', **args_for(frozen, rows=altered, preset='20DC'))
    assert sum(row['quantity'] for row in converted['rows']) == 6
    assert converted['rows'][0]['physical_bulge_faces_mm'] == [5] * 6

    legacy = scratch / 'legacy'
    legacy.mkdir()
    path = ROOT / 'docs/reviews/measurement-atomic-cargo/datamock-profile-job.json'
    (legacy / 'observed.json').write_bytes(path.read_bytes())
    assert ok(data, 'import_legacy', script=D2, path=str(legacy))['report']['imported'] == 1
    lot = ok(data, 'list', script=D2, query='observed')['lots'][0]
    observed = open_cargo(data, lot)
    assert observed['rows'][0]['measurement_locked']
    assert ok(data, 'cargo_save', **args_for(observed)) == observed
    altered = deepcopy(observed['rows'])
    altered[0]['width_mm'] += 1
    refused = call(data, 'cargo_save', **args_for(observed, rows=altered))
    assert refused['field'] == 'width_mm' and open_cargo(data, lot) == observed, refused
    altered = deepcopy(observed['rows'])
    altered[0]['mass_kg'] = '2.500'
    saved = ok(data, 'cargo_save', **args_for(observed, rows=altered))
    assert saved['rows'][0]['measurement_locked'] and saved['rows'][0]['mass_kg'] == '2.500'
    with closing(sqlite3.connect(data / 'library.sqlite3')) as db:
        row = db.execute('SELECT job FROM input_versions WHERE lot_id=? AND version=?',
                         (lot['id'], saved['lot']['draft_revision'])).fetchone()
    prior, current = json.loads(path.read_bytes())['cargo_types'][0], json.loads(row[0])['cargo_types'][0]
    assert current['profile_revision'] == prior['profile_revision']
    assert current['measurement_source'] == prior['measurement_source']


def main():
    with tempfile.TemporaryDirectory(dir=HERE, prefix='.backend-check-') as directory:
        scratch = Path(directory)
        data = scratch / 'data'
        original_lot = ok(data, 'create', script=D2, name='Lô đã có từ D2')['lot']
        original = open_cargo(data, original_lot)
        first_run = fresh_run(data, original)
        assert first_run['units'] == 5
        original = open_cargo(data, original_lot)
        assert ok(data, 'cargo_save', **args_for(original)) == original

        paths = [scratch / f'{case}.{extension}' for extension in ('csv', 'xlsx') for case in ('good', 'bad')]
        csv_file(paths[0])
        csv_file(paths[1], bad_width=True)
        workbook(paths[2])
        workbook(paths[3], invalid=True)
        before = {p.name: digest(p) for p in paths}
        imported = ok(data, 'cargo_preview', path=str(paths[2]))['rows']
        assert imported == ok(data, 'cargo_preview', path=str(paths[0]))['rows']
        assert sum(row['quantity'] for row in imported) == 100
        failures = [call(data, 'cargo_preview', path=str(path)) for path in paths[1::2]]
        for failure in failures:
            assert (failure['ok'], failure['source'], failure['row'], failure['column'], failure['field']) == (
                False, 'file', 3, 'E', 'width_mm'), failure
            assert failure['reason']
        assert {p.name: digest(p) for p in paths} == before
        assert open_cargo(data, original_lot) == original

        tokens = ['\t'.join(map(str, (*values, index == 1))) for index, values in enumerate(ITEMS)]
        paste = '\r\n'.join(tokens)
        preview = ok(data, 'cargo_preview', paste=paste)['rows']
        assert [row['required'] for row in preview] == [False, True, False]
        bad_paste = call(data, 'cargo_preview', paste=paste.replace('\t80\t80\t70\t', '\t80\tbad\t70\t'))
        assert (bad_paste['row'], bad_paste['column'], bad_paste['field']) == (2, 'E', 'width_mm'), bad_paste
        invalid_rows = deepcopy(preview)
        invalid_rows[1]['mass_kg'] = '0'
        rejected = call(data, 'cargo_save', **args_for(original, rows=invalid_rows))
        assert (rejected['source'], rejected['row'], rejected['field']) == ('grid', 2, 'mass_kg'), rejected
        invalid_rows = deepcopy(preview)
        invalid_rows[-1]['quantity'] = 26
        rejected_limit = call(data, 'cargo_save', **args_for(original, rows=invalid_rows))
        assert (rejected_limit['row'], rejected_limit['field']) == (3, 'quantity'), rejected_limit
        assert open_cargo(data, original_lot) == original

        saved = ok(data, 'cargo_save', **args_for(original, rows=imported, preset='40DC', payload='400'))
        assert saved == open_cargo(data, original_lot)
        assert not call(data, 'cargo_save', **args_for(original, rows=preview))['ok']
        hundred = fresh_run(data, saved)
        assert (hundred['target_units'], hundred['units'], hundred['mass_kg']) == (100, 100, '100.000'), hundred
        assert hundred['job']['container']['container_id'] == '40DC'
        assert hundred['job']['container']['payload_kg'] == '400.000'
        assert ok(data, 'run', script=D2, id=original_lot['id'], run_id=first_run['id'])['run'] == first_run

        edited = deepcopy(preview)
        edited[0].update(dimension_mode='CONSERVATIVE', physical_bulge_faces_mm=[1] * 6)
        edited[1].update(uncertainty_reserve_faces_mm=[3, 4, 5, 6, 0, 0])
        changed = ok(data, 'cargo_save', **args_for(saved, rows=edited, goal_mode='BEST_FEASIBLE_PARTIAL'))
        survivor = {k: v for k, v in changed['rows'][1].items() if k in (*FIELDS, 'required', 'row_key')}
        survivor['mass_kg'] = '0,750'
        edited = ok(data, 'cargo_save', **args_for(changed, rows=[survivor]))
        only = edited['rows'][0]
        assert (only['mass_kg'], only['required'], only['uncertainty_reserve_faces_mm']) == (
            '0.750', True, [3, 4, 5, 6, 0, 0]), only
        assert only['physical_bulge_faces_mm'] == [0] * 6
        check_inherited(data, scratch)
        with closing(sqlite3.connect(data / 'library.sqlite3')) as db:
            assert db.execute('PRAGMA user_version').fetchone() == (1,)
            assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
            assert db.execute('PRAGMA foreign_key_check').fetchall() == []
        print(json.dumps({'original_run': first_run['id'], 'original_units': first_run['units'],
                          'custom_run': hundred['id'], 'custom_units': hundred['units'],
                          'custom_mass_kg': hundred['mass_kg'], 'custom_job_hash': hundred['job']['job_hash'],
                          'backend_sha256': digest(EDITOR), 'd2_storage_sha256': digest(D2),
                          'python_version': sys.version.split()[0], 'bad_files': failures,
                          'bad_paste': bad_paste, 'bad_inline': rejected, 'over_100': rejected_limit,
                          'sqlite_version': 1, 'duplicate_identity_preserved': True,
                          'frozen_d1_preserved_until_iso_selected': True,
                          'imported_observation_metadata_preserved': True},
                         ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
