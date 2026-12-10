"""Verify the repaired ZIP's local startup, native witness, cancellation and deadline."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'measurement-atomic-cargo'))
from check_portable import AUDIT_LOG, ENV, GUARD, RUNTIME, SOLVER_PATH, ZIP, digest, extract, launch, request


def post(port, path, body, **headers):
    status, data = request(port, path, json.dumps(body).encode(), {
        'Origin': f'http://127.0.0.1:{port}', 'Content-Type': 'application/json', **headers})
    return status, json.loads(data)


def solve(port, job, solve_id):
    start = time.monotonic()
    code, result = post(port, '/solve', {'job': job}, **{'X-Solve-ID': solve_id})
    assert code == 200, result
    return result, round(time.monotonic() - start, 3)


def observed_snapshot(port, result):
    code, body = request(port, result['view'].replace('/view/', '/snapshot/'))
    assert code == 200
    bundle = json.loads(body)
    plan = bundle['plan']
    assert plan['plan_validation'] == 'VALIDATED_DECLARED_CHECKS'
    assert all(row['status'] == 'PASS' for row in plan['checks'] if row['required'])
    assert plan['source']['run_id'] == bundle['run']['run_id']
    return bundle, digest(body)


def main():
    expect = sys.argv[1]
    assert digest(ZIP.read_bytes()) == expect
    folder = RUNTIME / f'Kiểm tra sửa kiện bắt buộc {uuid.uuid4().hex[:8]}'
    pristine, guarded = folder / 'Bản sạch', folder / 'Mạng nội bộ'
    folder.mkdir()
    manifest = extract(pristine)
    extract(guarded)
    old_failure = json.loads((HERE / 'original-failure.json').read_bytes())
    heavy = json.loads((HERE.parent / 'cancel-timeout/native-timeout-plan.json').read_bytes())['job']
    evidence = {'archive_sha256': expect, 'entries': len(manifest['files']) + 1, 'pristine': {}, 'guarded': {}}

    with launch(pristine, evidence['pristine']) as port:
        assert request(port, '/presets')[0] == 200
        python_identity = subprocess.check_output([str(pristine / SOLVER_PATH), '-I', '-B', '-c',
            'import json,sys,packingsolver; print(json.dumps([sys.executable, sys.base_prefix, packingsolver.__file__]))'],
            cwd=pristine, env=ENV, encoding='ascii', timeout=8)
        paths = [Path(path) for path in json.loads(python_identity)]
        assert all(path.is_relative_to(pristine) for path in paths)
        evidence['pristine']['runtime'] = [str(path.relative_to(pristine)) for path in paths]

    (guarded / 'runtime/python/Lib/sitecustomize.py').write_text(GUARD, encoding='utf-8')
    with launch(guarded, evidence['guarded']) as port:
        canary = subprocess.run([str(guarded / SOLVER_PATH), '-I', '-B', '-c',
            "import socket; socket.create_connection(('203.0.113.1', 443), timeout=1)"],
            cwd=guarded, env=ENV, capture_output=True, timeout=5)
        assert canary.returncode and b'Offline QA: non-loopback denied' in canary.stderr
        cancel_id = uuid.uuid4().hex
        with ThreadPoolExecutor(1) as executor:
            pending = executor.submit(solve, port, heavy, cancel_id)
            time.sleep(0.5)
            assert not pending.done(), 'Deadline Job returned before cancel'
            code, cancellation = post(port, '/cancel', {'request_id': cancel_id})
            canceled, cancel_s = pending.result(timeout=8)
        assert code == 200 and cancellation['run_state'] == canceled['run_state'] == 'CANCELED'
        assert cancellation['worker_stopped'] and 'view' not in canceled
        evidence.update(cancel={'response': cancellation, 'solve_wall_s': cancel_s})

        timeout, timeout_s = solve(port, heavy, uuid.uuid4().hex)
        assert timeout['run_state'] == 'TIMEOUT', timeout
        evidence['timeout'] = {'wall_s': timeout_s, 'accepted': timeout['ok']}
        if timeout['ok']:
            bundle, snapshot = observed_snapshot(port, timeout)
            assert bundle['job'] == heavy and bundle['run']['run_state'] == 'TIMEOUT'
            evidence['timeout'].update(snapshot_sha256=snapshot, run_id=bundle['run']['run_id'])
        else:
            assert 'view' not in timeout

        witness, seconds = solve(port, old_failure['job'], uuid.uuid4().hex)
        assert witness['ok'] and witness['units'] == 3 and witness['mass_kg'] == '34.000', witness
        bundle, snapshot = observed_snapshot(port, witness)
        assert bundle['job'] == old_failure['job'] and len(bundle['search_attempts']) == 1
        evidence['witness'] = {'solve_wall_s': seconds, 'job_hash': bundle['job']['job_hash'],
                               'plan_hash': bundle['plan']['plan_hash'], 'snapshot_sha256': snapshot}

    audited = [json.loads(line) for line in (guarded / AUDIT_LOG).read_text().splitlines()]
    blocked = [row for row in audited if row[-1] is False]
    assert len(blocked) == 1 and blocked[0][2] == '203.0.113.1'
    evidence['network'] = {'python_canary_denied': True, 'observed_socket_calls': [
        row for row in audited if row[1].startswith('socket.')]}
    evidence['scope'] = 'Fresh extraction on current Windows host. Python socket audit, no system-level offline claim.'
    (HERE / 'package-results.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"PASS {expect}, native witness, cancel {cancel_s}s, timeout {timeout_s}s")


if __name__ == '__main__':
    main()
