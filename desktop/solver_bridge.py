"""Run the frozen five-carton sample over redirected local process streams."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'packaging'))
import start_windows_portable as portable


def run_sample():
    sys.path.insert(0, str(ROOT / 'app'))
    import container_app as product

    job = product.FIXTURE
    ticket = product.SolveRegistry().begin(None, tuple(product.job_identity(job).values()))
    result = product.run_job(job, ticket.run_id)
    result['run_state'] = result.get('run_state') or result.get('run', {}).get('run_state') or 'COMPLETED'
    product.validate_published_result(ticket, job, result)
    result['run_id'] = ticket.run_id
    if result['ok']:
        result['units'] = len(result['bundle']['plan']['placements'])
    write_response(result)


def write_response(result):
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False, allow_nan=False).encode('utf-8'))


def prepare_runtime(data):
    runtime = data / 'runtime' / ROOT.name
    wheelhouse = runtime / 'wheelhouse'
    wheelhouse.mkdir(parents=True, exist_ok=True)
    packaged_wheel = portable.RUNTIME / 'wheelhouse' / portable.WHEEL_NAME
    wheel = wheelhouse / portable.WHEEL_NAME
    if portable.sha256(packaged_wheel) != portable.WHEEL_SHA:
        raise ValueError('Bộ giải đi kèm có mã kiểm tra không khớp.')
    if not wheel.is_file() or portable.sha256(wheel) != portable.WHEEL_SHA:
        temporary = wheel.with_name(f'{wheel.name}.{uuid.uuid4().hex}.tmp')
        try:
            shutil.copyfile(packaged_wheel, temporary)
            temporary.replace(wheel)
        finally:
            temporary.unlink(missing_ok=True)
    portable.RUNTIME = runtime
    return portable.prepare()


def solve_in_runtime(data):
    # The parent assigns the process to its Windows Job Object before sending this input.
    if sys.stdin.buffer.read(129) != b'{"action":"sample"}\n':
        raise ValueError('Yêu cầu tính lô mẫu không hợp lệ.')
    scratch = data / 'runtime' / ROOT.name / 'tmp'
    scratch.mkdir(parents=True, exist_ok=True)
    os.environ.update(TEMP=str(scratch), TMP=str(scratch))
    tempfile.tempdir = str(scratch)
    python = prepare_runtime(data)
    try:
        completed = subprocess.run(
            [str(python), '-E', '-s', '-B', str(Path(__file__)), '--solve'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=22,
            creationflags=subprocess.CREATE_NO_WINDOW, check=True,
        )
    except subprocess.TimeoutExpired:
        write_response({'ok': False, 'run_state': 'TIMEOUT', 'reason': 'Bộ giải đã hết thời gian.'})
        return
    sys.stdout.buffer.write(completed.stdout)


if __name__ == '__main__':
    try:
        if sys.argv[1:] == ['--solve']:
            run_sample()
        elif len(sys.argv) == 3 and sys.argv[1] == '--prepare-and-solve':
            solve_in_runtime(Path(sys.argv[2]))
        else:
            raise ValueError('Yêu cầu tính lô mẫu không hợp lệ.')
    except (OSError, ValueError, subprocess.SubprocessError, ImportError, KeyError, TypeError) as exc:
        write_response({'ok': False, 'run_state': 'ERROR', 'error': str(exc)})
