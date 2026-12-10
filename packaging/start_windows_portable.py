"""Prepare and start the extracted Windows build without pip or network."""

import hashlib
import msvcrt
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import venv
import zipfile


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / '.cvf' / 'runtime' / 'm1-native'
WHEEL_NAME = 'packingsolver-0.1.1373-cp312-abi3-win_amd64.whl'
WHEEL_SHA = '986f4676ec5274039c6e18ffeff6311ebf2c5e426f6d46b82dcf7c45c686c9f3'
NATIVE_NAME = '_packingsolver.pyd'
NATIVE_SHA = '9e3162b29701f5db64cce26d293f3e2b9599d89f9c08f4cff8974ae056f7dc0d'
WHEEL_ROOTS = {'packingsolver', 'packingsolver-0.1.1373.dist-info'}


def sha256(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def install_wheel(wheel, site):
    with zipfile.ZipFile(wheel) as archive:
        names = set()
        for member in archive.infolist():
            path = PurePosixPath(member.filename)
            if (not path.parts or path.parts[0] not in WHEEL_ROOTS
                    or '..' in path.parts or '\\' in member.filename or ':' in member.filename
                    or path in names):
                raise ValueError('Unexpected entry in the pinned PackingSolver wheel')
            names.add(path)
            if not member.is_dir():
                target = site.joinpath(*path.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, target.open('wb') as output:
                    shutil.copyfileobj(source, output)


def prepare():
    wheel = RUNTIME / 'wheelhouse' / WHEEL_NAME
    if sha256(wheel) != WHEEL_SHA:
        raise ValueError('PackingSolver wheel checksum mismatch')
    env_root = RUNTIME / 'venv'
    python = env_root / 'Scripts' / 'python.exe'
    site = env_root / 'Lib' / 'site-packages'
    native = site / 'packingsolver' / NATIVE_NAME
    marker = env_root / 'container-lab-install.txt'
    identity = f'{Path(sys.executable).parent}\n{WHEEL_SHA}\n'
    with (RUNTIME / 'prepare.lock').open('a+b') as lock:
        msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        if not (marker.is_file() and marker.read_text(encoding='utf-8') == identity
                and python.is_file() and native.is_file() and sha256(native) == NATIVE_SHA):
            marker.unlink(missing_ok=True)
            venv.EnvBuilder(with_pip=False, symlinks=False).create(env_root)
            install_wheel(wheel, site)
            if sha256(native) != NATIVE_SHA:
                raise ValueError('PackingSolver native checksum mismatch')
            marker.write_text(identity, encoding='utf-8')
    return python


def main():
    env = {key: value for key, value in os.environ.items()
           if not key.upper().startswith('PYTHON') and key.upper() != 'VIRTUAL_ENV'}
    env['PYTHONNOUSERSITE'] = '1'
    try:
        python = prepare()
        # Let the app finish stopping its own worker before the launcher exits.
        with subprocess.Popen([str(python), '-E', '-s', '-B', str(ROOT / 'app/container_app.py'),
                               *sys.argv[1:]], cwd=ROOT, env=env) as app:
            try:
                return app.wait()
            except KeyboardInterrupt:
                return app.wait()
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f'Khong khoi dong duoc Container Lab: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
