"""Build the deterministic Windows x64 ZIP from the approved local artifacts."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile


ROOT = Path(__file__).resolve().parents[1]
PYTHON = Path('C:/Users/DELL/AppData/Roaming/uv/python/cpython-3.13.12-windows-x86_64-none')
PYTHON_SHA = '54057b04191dfb4a49ad39885adc4deb5963e7df771c011f9f8380ae0fc8484b'
OUTPUT = ROOT / 'release/Container-Lab-MVP-Windows-x64.zip'
PYTHON_ROOT_FILES = ('BUILD', 'LICENSE.txt', 'python.exe', 'python3.dll', 'python313.dll',
                     'vcruntime140.dll', 'vcruntime140_1.dll')
PYTHON_EXCLUDED = {'__pycache__', 'site-packages', 'ensurepip', 'tkinter', 'idlelib', 'test', 'tests'}
PRODUCT_FILES = (
    'app/active_job.py', 'app/cargo_csv.py', 'app/cargo_manifest.py', 'app/cargo_xlsx.py',
    'app/container_app.py', 'app/index.html', 'app/mau-danh-sach-kien.xlsx',
    'app/measurement_profile.py', 'app/plan_xlsx.py', 'app/row_margin.py',
    'app/select_measurements.py', 'app/solve_lifecycle.py', 'preview/viewer.html', 'probes/m1_native_probe.py',
    'reference/handoff-v4.3.1/examples/job_stacked_positive.json',
    'reference/handoff-v4.3.1/qa/check_handoff.py', 'packaging/start_windows_portable.py',
)

sys.path.insert(0, str(ROOT / 'packaging'))
from start_windows_portable import NATIVE_NAME, NATIVE_SHA, WHEEL_NAME, WHEEL_SHA, sha256


def digest(data):
    return hashlib.sha256(data).hexdigest()


def runtime_files():
    for filename in PYTHON_ROOT_FILES:
        yield PYTHON / filename
    for path in (PYTHON / 'DLLs').iterdir():
        if path.is_file() and not path.name.startswith(('tcl', 'tk', '_tkinter', '_test', '_ctypes_test')):
            yield path
    for path in (PYTHON / 'Lib').rglob('*'):
        if path.is_file() and not PYTHON_EXCLUDED.intersection(path.relative_to(PYTHON).parts):
            yield path


def package_files():
    if sha256(PYTHON / 'python.exe') != PYTHON_SHA or (PYTHON / 'BUILD').read_text().strip() != '20260211':
        raise ValueError('Approved CPython runtime identity mismatch')
    wheel_relative = f'.cvf/runtime/m1-native/wheelhouse/{WHEEL_NAME}'
    wheel = ROOT / wheel_relative
    if sha256(wheel) != WHEEL_SHA:
        raise ValueError('Approved wheel identity mismatch')

    files = {name: (ROOT / name).read_bytes() for name in PRODUCT_FILES}
    files.update({f'runtime/python/{path.relative_to(PYTHON).as_posix()}': path.read_bytes()
                  for path in runtime_files()})
    files[wheel_relative] = wheel.read_bytes()
    with zipfile.ZipFile(wheel) as archive:
        if digest(archive.read(f'packingsolver/{NATIVE_NAME}')) != NATIVE_SHA:
            raise ValueError('Approved native binary identity mismatch')
        files['licenses/packingsolver.txt'] = archive.read('packingsolver-0.1.1373.dist-info/licenses/LICENSE')

    license_root = ROOT / 'packaging/licenses'
    notices = json.loads((license_root / 'sources.json').read_text(encoding='utf-8'))
    for entry in notices:
        notice = (license_root / entry['file']).read_bytes()
        if digest(notice) != entry['sha256']:
            raise ValueError(f"License notice identity mismatch: {entry['file']}")
        files[f"licenses/{entry['file']}"] = notice
    files['licenses/sources.json'] = (license_root / 'sources.json').read_bytes()
    files['Mo-ung-dung.cmd'] = (ROOT / 'packaging/Mo-ung-dung.cmd').read_text().replace('\n', '\r\n').encode('ascii')
    files['DOC-TRUOC-KHI-MO.md'] = (ROOT / 'release/DOC-TRUOC-KHI-MO.md').read_bytes()
    return files


def build(output):
    files = package_files()
    manifest = {
        'target': 'Windows x64',
        'cpython': {'version': '3.13.12', 'build': '20260211', 'python_exe_sha256': PYTHON_SHA,
                    'source': 'https://github.com/astral-sh/python-build-standalone/releases/tag/20260211',
                    'provenance': 'Approved local CPython payload. Upstream archive not verified.'},
        'solver': {'version': '0.1.1373', 'wheel_sha256': WHEEL_SHA, 'native_sha256': NATIVE_SHA,
                   'source': 'https://pypi.org/project/packingsolver/0.1.1373/',
                   'publisher_source_commit': 'a0669529ef8f07bd46c69084b484a36e9a7642e0'},
        'source_checkout_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'files': {name: {'bytes': len(data), 'sha256': digest(data)} for name, data in sorted(files.items())},
    }
    files['PACKAGE-MANIFEST.json'] = (json.dumps(manifest, indent=2) + '\n').encode('utf-8')
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix('.zip.tmp')
    try:
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for name, data in sorted(files.items()):
                entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f'{sha256(output)}  {output} ({output.stat().st_size:,} bytes, {len(files):,} files)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default=OUTPUT, type=Path, help='ZIP destination')
    build(parser.parse_args().output)
