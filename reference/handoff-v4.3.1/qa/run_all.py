#!/usr/bin/env python3
"""Run finite handoff QA without network, solver, file mutations or UI claims."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skip-manifest', action='store_true',
                        help='Authoring only; release QA must include the manifest')
    args = parser.parse_args()
    if not __debug__:
        print(json.dumps({'result': 'NOT_RUN', 'error': 'Do not run this QA under python -O'}))
        return 2
    scripts = [
        'check_handoff.py',
        'check_contracts.py',
        'check_v431_strength.py',
        'check_v431_reference_cases.py',
        'check_result_examples.py',
        'check_v43_package.py',
    ]
    env = dict(os.environ)
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    reports = []
    for name in scripts:
        cmd = [sys.executable, '-B', str(ROOT / 'qa' / name)]
        if args.skip_manifest and name == 'check_handoff.py':
            cmd.append('--skip-manifest')
        try:
            result = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True,
                                    text=True, encoding='utf-8', timeout=60)
        except subprocess.TimeoutExpired:
            reports.append({'script': name, 'returncode': 1, 'result': 'FAIL',
                            'error': 'Handoff QA exceeded its 60-second per-script budget'})
            continue
        item = {'script': name, 'returncode': result.returncode}
        try:
            item['report'] = json.loads(result.stdout)
        except json.JSONDecodeError:
            item['stdout'] = result.stdout.strip()
        if result.stderr.strip():
            item['stderr'] = result.stderr.strip()
        reports.append(item)
    codes = [item['returncode'] for item in reports]
    outcome = 'PASS' if all(code == 0 for code in codes) else (
        'INCOMPLETE' if all(code in (0, 2) for code in codes) else 'FAIL')
    report = {
        'result': outcome,
        'package_version': '4.3.1',
        'scope': 'Reference schemas, finite synthetic fixtures, support templates and package integrity only',
        'manifest_included': not args.skip_manifest,
        'scripts': reports,
        'solver_executed': False,
        'windows_tested': False,
        'rendered_ui_tested': False,
        'field_pilot_done': False,
        'production_import_export_tested': False,
        'atomic_writer_tested': False,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return {'PASS': 0, 'INCOMPLETE': 2, 'FAIL': 1}[outcome]


if __name__ == '__main__':
    raise SystemExit(main())
