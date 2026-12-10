"""Exercise the delivered CMD on clean extracts and collect finite Windows evidence."""

from concurrent.futures import ThreadPoolExecutor
import contextlib
import ctypes
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import queue
import subprocess
import sys
import threading
import time
import uuid
import zipfile


ROOT = Path(__file__).resolve().parents[3]
ZIP = ROOT / 'release/Container-Lab-MVP-Windows-x64.zip'
RUNTIME = ROOT / '.cvf/runtime/windows-packaging'
EVIDENCE = Path(__file__).with_name('portable-results.json')
CMD = Path(os.environ['SystemRoot']) / 'System32/cmd.exe'
ENV = {key: value for key, value in os.environ.items()
       if not key.upper().startswith('PYTHON') and key.upper() not in {'PATH', 'VIRTUAL_ENV'}}
ENV['PATH'] = str(CMD.parent)
SOLVER_PATH = '.cvf/runtime/m1-native/venv/Scripts/python.exe'
AUDIT_LOG = 'loopback-audit.jsonl'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def extract(folder):
    folder.mkdir()
    with zipfile.ZipFile(ZIP) as archive:
        manifest = json.loads(archive.read('PACKAGE-MANIFEST.json'))
        files = manifest['files']
        assert sorted(archive.namelist()) == sorted([*files, 'PACKAGE-MANIFEST.json'])
        archive.extractall(folder)
        for name, entry in files.items():
            data = (folder / name).read_bytes()
            assert len(data) == entry['bytes'] and digest(data) == entry['sha256'], name
    assert not (folder / 'app/local-runs').exists()
    assert not (folder / SOLVER_PATH).exists()
    return manifest


def request(port, path, body=None, headers=None):
    connection = http.client.HTTPConnection('127.0.0.1', port, timeout=23)
    try:
        connection.request('GET' if body is None else 'POST', path, body=body, headers=headers or {})
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def console_ctrl_c(pid):
    kernel = ctypes.windll.kernel32
    kernel.FreeConsole()
    if not kernel.AttachConsole(pid):
        raise ctypes.WinError()
    try:
        if not kernel.SetConsoleCtrlHandler(None, True) or not kernel.GenerateConsoleCtrlEvent(0, 0):
            raise ctypes.WinError()
        time.sleep(0.3)
    finally:
        kernel.FreeConsole()


@contextlib.contextmanager
def launch(folder, result):
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startupinfo.wShowWindow = subprocess.SW_HIDE
    started = time.monotonic()
    with (folder / f'server-stderr-{uuid.uuid4().hex[:8]}.log').open('wb') as stderr:
        process = subprocess.Popen([CMD, '/d', '/c', r'.\Mo-ung-dung.cmd', '--no-browser'],
                                   cwd=folder, env=ENV, stdout=subprocess.PIPE, stderr=stderr,
                                   stdin=subprocess.PIPE, startupinfo=startupinfo,
                                   creationflags=subprocess.CREATE_NEW_CONSOLE)
        line = queue.Queue()
        threading.Thread(target=lambda: line.put(process.stdout.readline()), daemon=True).start()
        try:
            url = line.get(timeout=15).decode('ascii').strip()
            assert url.startswith('http://127.0.0.1:') and url.endswith('/'), url
            result['startup_s'] = round(time.monotonic() - started, 3)
            result['url'] = url
            result['launcher_pid'] = process.pid
            yield int(url.split(':')[-1].rstrip('/'))
        finally:
            if process.poll() is None:
                try:
                    subprocess.run([sys.executable, '-B', __file__, '--ctrl-c', str(process.pid)],
                                   timeout=5, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
                    # CMD may wait for its standard termination confirmation.
                    with contextlib.suppress(OSError):
                        process.stdin.write(b'Y\r\n')
                        process.stdin.flush()
                    process.wait(timeout=8)
                    result['stopped_by_ctrl_c'] = True
                finally:
                    if process.poll() is None:
                        subprocess.run([CMD.parent / 'taskkill.exe', '/T', '/F', '/PID', str(process.pid)],
                                       env=ENV, check=False, capture_output=True, timeout=5)
                        process.wait(timeout=5)
            result['launcher_exit'] = process.returncode
            if 'url' in result:
                port = int(result['url'].split(':')[-1].rstrip('/'))
                try:
                    request(port, '/')
                except OSError:
                    result['port_closed_after_stop'] = True
                else:
                    raise AssertionError('Listener still open after stopping launcher')


GUARD = f'''
import json, os, sys
from pathlib import Path

def write(*fields):
    with Path({AUDIT_LOG!r}).open('a', encoding='utf-8') as log:
        log.write(json.dumps([os.getpid(), *fields]) + '\\n')

def no_egress(event, args):
    if event not in ('socket.getaddrinfo', 'socket.connect', 'socket.bind', 'socket.sendto'):
        return
    address = args[0] if event == 'socket.getaddrinfo' else args[1]
    host = address[0] if isinstance(address, tuple) else address
    allowed = host in ('127.0.0.1', '::1')
    write(event, host, allowed)
    if not allowed:
        raise PermissionError('Offline QA: non-loopback denied')

write('python', sys.executable)
sys.addaudithook(no_egress)
'''


def packaged_successor(folder, port):
    fixtures = ROOT / 'docs/reviews/measurement-atomic-cargo'
    destination = folder / 'Hồ sơ carton mẫu'
    destination.mkdir()
    paths = [fixtures / f'datamock-{name}.json' for name in ('observations', 'selection-request', 'base-job')]
    command = [str(folder / 'runtime/python/python.exe'), '-X', 'utf8', '-E', '-s', '-B',
               str(folder / 'app/select_measurements.py'), *map(str, paths), 'CT-001', str(destination)]
    selection_file, profile_file = map(Path, subprocess.check_output(command, cwd=folder, env=ENV,
                                                                     encoding='utf-8', timeout=8).splitlines())
    selection = json.loads(selection_file.read_bytes())
    profile_job = json.loads(profile_file.read_bytes())
    cargo = profile_job['cargo_types'][0]
    assert selection['evidence_kind'] == 'SYNTHETIC'
    assert selection['selected_observation_ids'] == ['1', '2', '3']
    assert cargo['measured_outer_mm'] == [472, 310, 262] and cargo['measurement_source']['sample_count'] == 1

    def post(target_port, path, body):
        status, response = request(target_port, path, json.dumps(body).encode(),
                                   {'Content-Type': 'application/json', 'Origin': f'http://127.0.0.1:{target_port}'})
        return status, json.loads(response)

    status, base = request(port, '/job/active')
    assert status == 200
    expected = json.loads(base)['expected']
    gate = threading.Barrier(2, timeout=5)
    sibling = {}

    def commit(target_port, candidate):
        gate.wait()
        return post(target_port, '/job/commit', {'expected': expected, 'candidate': candidate})

    with launch(folder, sibling) as second:
        with ThreadPoolExecutor(2) as pool:
            requests = [pool.submit(commit, port, {'preset': '20DC', 'payload': '150.000'}),
                        pool.submit(commit, second, {'preset': '40DC', 'payload': '160.000'})]
            results = [operation.result(timeout=12) for operation in requests]
        assert sorted(code for code, _ in results) == [200, 409], results
        assert next(result for code, result in results if code == 409)['code'] == 'STALE_PROPOSAL'
        winner = next(result for code, result in results if code == 200)
        assert winner['expected']['job_revision'] == expected['job_revision'] + 1
        assert request(port, '/job/active') == request(second, '/job/active')

    saved = folder / 'app/local-runs/inputs'
    previous_state = (saved / 'active.json').read_bytes()
    frozen = {path: path.read_bytes() for path in saved.glob('*.json') if path.name != 'active.json'}
    assert len(frozen) == 1
    edited = dict(profile_job, job_id=winner['job']['job_id'], job_revision=winner['job']['job_revision'])
    code, conflict = post(port, '/job/commit', {'expected': winner['expected'], 'candidate': {'job': edited}})
    assert code == 409 and conflict['code'] == 'IMPORT_REVISION_CONFLICT', conflict
    assert (saved / 'active.json').read_bytes() == previous_state
    code, saved_profile = post(port, '/job/commit', {'expected': winner['expected'], 'candidate': {'job': profile_job}})
    assert code == 200 and saved_profile['job']['cargo_types'][0] == cargo
    code, result = post(port, '/solve', {'job': saved_profile['job']})
    assert code == 200 and result['ok'], result
    path = result['view'].replace('/view/', '/snapshot/')
    code, frozen_plan = request(port, path)
    saved_plan = json.loads(frozen_plan)
    assert code == 200 and saved_plan['job'] == saved_profile['job']
    assert 'SYNTHETIC_OBSERVATION_PROFILE' in saved_plan['plan']['disclosure']
    assert all(path.read_bytes() == value for path, value in frozen.items())
    evidence = {'companion_selection_sha256': digest(selection_file.read_bytes()),
                'companion_job_sha256': digest(profile_file.read_bytes()),
                'body_mm': cargo['measured_outer_mm'], 'cross_server_statuses': [code for code, _ in results],
                'additional_server': sibling, 'managed_conflict_status': conflict['code'],
                'saved_active': saved_profile['expected'], 'validated_run': result['run_state'],
                'prior_frozen_job_unchanged': True}
    return evidence, saved_profile


def run():
    RUNTIME.mkdir(parents=True, exist_ok=True)
    work = RUNTIME / f'Kiểm tra sạch {uuid.uuid4().hex[:6]}'
    work.mkdir()
    pristine, guarded = work / 'Giải nén mới', work / 'Giới hạn mạng'
    manifest = extract(pristine)
    extract(guarded)
    evidence = {'windows': platform.platform(), 'architecture': platform.machine(), 'path': ENV['PATH'],
                'zip_sha256': digest(ZIP.read_bytes()), 'manifest_files': len(manifest['files']),
                'extract': str(work.relative_to(ROOT)), 'pristine': {}, 'guarded': {}, 'restarted': {}}
    with launch(pristine, evidence['pristine']) as port:
        assert request(port, '/presets')[0] == 200
        assert request(port, '/', headers={'Host': f'localhost:{port}'})[0] == 403
        assert request(port, '/solve', b'{}', {'Origin': 'https://example.invalid'})[0] == 403
        identity = subprocess.check_output([str(pristine / SOLVER_PATH), '-I', '-B', '-c',
            'import json,platform,sys,packingsolver; print(json.dumps([sys.executable, sys.base_prefix, '
            'platform.python_version(), packingsolver.__file__]))'], cwd=pristine, env=ENV,
            text=True, timeout=8)
        executable, base, version, solver = map(Path, json.loads(identity))
        assert executable.is_relative_to(pristine) and base.is_relative_to(pristine) and solver.is_relative_to(pristine)
        evidence['pristine'].update(python_version=str(version), executable=str(executable.relative_to(pristine)),
                                   base=str(base.relative_to(pristine)), solver=str(solver.relative_to(pristine)),
                                   invalid_host_status=403, invalid_origin_status=403)

    (guarded / 'runtime/python/Lib/sitecustomize.py').write_text(GUARD, encoding='utf-8')
    with launch(guarded, evidence['guarded']) as port:
        canary = subprocess.run([str(guarded / SOLVER_PATH), '-I', '-B', '-c',
            "import socket; socket.create_connection(('203.0.113.1', 443), timeout=1)"],
            cwd=guarded, env=ENV, capture_output=True, timeout=5)
        assert canary.returncode and b'Offline QA: non-loopback denied' in canary.stderr
        job_status, job = request(port, '/job')
        assert job_status == 200
        started = time.monotonic()
        solve_status, body = request(port, '/solve', b'{"job":' + job + b'}',
                                     {'Content-Type': 'application/json', 'Origin': f'http://127.0.0.1:{port}'})
        solve = json.loads(body)
        assert solve_status == 200 and solve['ok'], solve
        snapshot = solve['view'].replace('/view/', '/snapshot/')
        snapshot_status, original = request(port, snapshot)
        assert snapshot_status == 200
        evidence['guarded'].update(solve_s=round(time.monotonic() - started, 3),
                                   snapshot_sha256=digest(original), run_state=solve['run_state'])
        evidence['successor'], active = packaged_successor(guarded, port)
    with launch(guarded, evidence['restarted']) as port:
        assert request(port, snapshot) == (200, original)
        evidence['restarted']['persisted_snapshot'] = True
        status, persisted = request(port, '/job/active')
        assert status == 200 and json.loads(persisted) == active
        evidence['successor']['active_survives_restart'] = True

    audited = [json.loads(line) for line in (guarded / AUDIT_LOG).read_text().splitlines()]
    blocked = [row for row in audited if row[-1] is False]
    assert len(blocked) == 1 and blocked[0][2] == '203.0.113.1', blocked
    assert len({row[0] for row in audited if row[1] == 'python'}) >= 5
    evidence['guarded']['socket_audit'] = audited

    tampered = work / 'Sai mã băm'
    extract(tampered)
    wheel, = (tampered / '.cvf/runtime/m1-native/wheelhouse').glob('*.whl')
    with wheel.open('ab') as stream:
        stream.write(b'test-only')
    rejection = subprocess.run([CMD, '/d', '/c', r'.\Mo-ung-dung.cmd', '--no-browser'], cwd=tampered,
                               env=ENV, capture_output=True, timeout=8)
    assert rejection.returncode != 0 and b'wheel checksum mismatch' in rejection.stderr
    assert not (tampered / SOLVER_PATH).exists() and b'http://' not in rejection.stdout
    evidence['tampered_wheel'] = {'exit_code': rejection.returncode, 'never_started': True}
    evidence['scope'] = ('Same Windows host; isolated fresh extraction, minimal PATH, Python socket audit only. '
                         'No VM, NIC or firewall changes; native Winsock is outside the audit.')
    report = json.dumps(evidence, ensure_ascii=False, indent=2) + '\n'
    (work / EVIDENCE.name).write_text(report, encoding='utf-8')
    EVIDENCE.write_text(report, encoding='utf-8')
    print(json.dumps(evidence, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--ctrl-c':
        console_ctrl_c(int(sys.argv[2]))
    else:
        run()
