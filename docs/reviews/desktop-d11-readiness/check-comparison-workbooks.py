"""Check both D10 UI workbooks against two independently archived runs."""

from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
FIXTURE = HERE.parent / 'desktop-d5/receiver/example.cllot'
sys.path.insert(0, str(FIXTURE.parent))
from verify_received import records, workbook_facts


def inspect(path, run, expected, lot_id):
    raw = path.read_bytes()
    source = run['result']['bundle']
    summary = {row.get('A'): row.get('B') for row in records(raw, 1)}
    expected_summary = {
        'Mã lô trong thư viện Desktop': lot_id,
        'Phiên bản đầu vào trong thư viện': str(run['input_version']),
        'Mã Job': source['job']['job_id'],
        'Phiên bản Job': str(source['job']['job_revision']),
        'Job SHA-256': source['job']['job_hash'],
        'Mã lần chạy': source['run']['run_id'],
        'Plan SHA-256': source['plan']['plan_hash'],
    }
    for key, value in expected_summary.items():
        assert summary[key] == value, (path, key, summary[key], value)
    assert workbook_facts(raw) == expected, (path, run['id'])
    placements = {item['uid']: item for item in source['plan']['placements']}
    rows = list(records(raw, 2))[3:]
    assert len(rows) == len(placements) and set(row['A'] for row in rows) == placements.keys()
    for row in rows:
        source_place = placements[row['A']]
        assert row['F'] == 'Đã xếp'
        assert row['Q'] == source_place['orientation']
        assert [int(row[col]) for col in 'NOP'] == source_place['body_origin_mm']
        assert [int(row[col]) for col in 'KLM'] == source_place['body_size_mm']
    return {'file': path.name, 'sha256': sha256(raw).hexdigest(), 'run': run['id'], 'version': run['input_version'],
            'verified_rows': len(rows), 'metadata': expected_summary}


def main(directory=HERE):
    build = json.loads((directory / 'build.json').read_bytes())
    proof = json.loads((directory / 'independent-window.json').read_bytes())
    assert proof['app_sha256'] == build['app_sha256']
    fixture = FIXTURE.read_bytes()
    baseline = json.loads(FIXTURE.with_name('expected.json').read_bytes())
    assert sha256(fixture).hexdigest() == baseline['file_sha256']
    runs = {item['id']: item for item in json.loads(fixture)['lots'][0]['runs']}
    expected = {item['run']: item for item in baseline['workbooks']}
    workbooks = {}
    for side, item in proof['exports'].items():
        run_id, filename = item['run'], item['file']
        workbooks[side] = inspect(directory / filename, runs[run_id], expected[run_id], baseline['id'])
    assert len({item['run'] for item in workbooks.values()}) == 2
    assert proof['first_export_sha256_after'] == workbooks['A']['sha256']
    output = {'app_sha256': build['app_sha256'], 'fixture_sha256': baseline['file_sha256'], 'workbooks': workbooks}
    (directory / 'independent-readback.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
