#!/usr/bin/env python3
"""Check preserved source bytes and empty companion templates for the v4.3.1 handoff."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
V42_NAME = 'AI_Container_Packing_Local_Handoff_v4_2_2026-11-18'
V42_SHA256 = 'fc4ed8da58a06f74c9c6e7b3e6df1e30a3483dd2927df380fe6e85b093df8abf'
V43_NAME = 'AI_Container_Packing_Local_Handoff_v4_3_2026-11-18'
V43_SHA256 = 'e7a5f6ac7fed43d2cdf119425e7e909cd17e182b071b88de4c247dade48c5b5a'
AUDIT_NAME = 'CVF_AI_Container_Packing_v4_3_INDEPENDENT_AUDIT_2026-11-19.md'
AUDIT_SHA256 = '151fd7bb2183948f08759bc56462940fb4088f0c2d912c60898b670842bfaa84'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError('Nonfinite JSON number: ' + value)


def read_json(data):
    return json.loads(data, object_pairs_hook=unique_object, parse_constant=reject_constant)


def main():
    groups = []
    path = ROOT / 'archive' / 'v4_2' / (V42_NAME + '.zip')
    require(hashlib.sha256(path.read_bytes()).hexdigest() == V42_SHA256,
            'Original v4.2 ZIP has changed')
    groups.append('byte-identical delivered v4.2 ZIP preserved')
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, 'Archived v4.2 ZIP CRC failure')
        names = archive.namelist()
        require(len(names) == len(set(names)), 'Duplicate archive member')
        for name in names:
            member = PurePosixPath(name)
            require(not member.is_absolute() and '..' not in member.parts,
                    'Unsafe archive member path')
        prefix = V42_NAME + '/'
        manifest = read_json(archive.read(prefix + 'PACKAGE_MANIFEST.json'))
        expected = {prefix + name for name in manifest['files']} | {prefix + 'PACKAGE_MANIFEST.json'}
        require(set(names) == expected, 'Archived v4.2 manifest inventory mismatch')
        for name, record in manifest['files'].items():
            data = archive.read(prefix + name)
            require(len(data) == record['bytes'], 'Archived size mismatch: ' + name)
            require(hashlib.sha256(data).hexdigest() == record['sha256'],
                    'Archived hash mismatch: ' + name)
        groups.append('archived v4.2 CRC and complete internal manifest verified')
        fixture_paths = [name for name in manifest['files']
                         if name.startswith('examples/') and Path(name).suffix in {'.json', '.csv'}]
        require(len(fixture_paths) == 13, 'Unexpected original fixture inventory')
        for name in fixture_paths:
            require((ROOT / name).read_bytes() == archive.read(prefix + name),
                    'Core fixture changed: ' + name)
        groups.append('all 13 original core JSON/catalog/CSV files preserved byte for byte')
        original_paths = [name for name in manifest['files'] if name.startswith('archive/v4_1/')]
        require(len(original_paths) == 19, 'Unexpected v4.1 inventory')
        for name in original_paths:
            require((ROOT / name).read_bytes() == archive.read(prefix + name),
                    'Original v4.1 source changed: ' + name)
        groups.append('all 19 original v4.1 source files preserved byte for byte')

    path43 = ROOT / 'archive' / 'v4_3' / (V43_NAME + '.zip')
    require(hashlib.sha256(path43.read_bytes()).hexdigest() == V43_SHA256,
            'Original audited v4.3 ZIP has changed')
    groups.append('byte-identical audited v4.3 ZIP preserved')
    with zipfile.ZipFile(path43) as archive:
        require(archive.testzip() is None, 'Archived v4.3 ZIP CRC failure')
        names = archive.namelist()
        require(len(names) == len(set(names)), 'Duplicate v4.3 archive member')
        for name in names:
            member = PurePosixPath(name)
            require(not member.is_absolute() and '..' not in member.parts,
                    'Unsafe v4.3 archive member path')
        prefix = V43_NAME + '/'
        manifest = read_json(archive.read(prefix + 'PACKAGE_MANIFEST.json'))
        expected = {prefix + name for name in manifest['files']} | {prefix + 'PACKAGE_MANIFEST.json'}
        require(set(names) == expected, 'Archived v4.3 manifest inventory mismatch')
        for name, record in manifest['files'].items():
            data = archive.read(prefix + name)
            require(len(data) == record['bytes'], 'Archived v4.3 size mismatch: ' + name)
            require(hashlib.sha256(data).hexdigest() == record['sha256'],
                    'Archived v4.3 hash mismatch: ' + name)
        groups.append('archived v4.3 CRC and complete internal manifest verified')
        for name in ('job', 'run', 'plan', 'replay'):
            relative = 'schemas/' + name + '.schema.json'
            require((ROOT / relative).read_bytes() == archive.read(prefix + relative),
                    'Core schema unexpectedly changed: ' + relative)
        groups.append('all four reference schema JSON files unchanged from v4.3')
    audit = ROOT / 'archive' / 'audit' / AUDIT_NAME
    require(hashlib.sha256(audit.read_bytes()).hexdigest() == AUDIT_SHA256,
            'External v4.3 audit source has changed')
    groups.append('original external audit preserved byte for byte')

    templates = {
        'raw_measurement_observations.json': ('RAW_MEASUREMENT_OBSERVATIONS', ['observations']),
        'measurement_profile_selection.json': ('MEASUREMENT_PROFILE_SELECTION', ['selected_observation_ids', 'raw_sources']),
        'pilot_case_record.json': ('PILOT_CASE_RECORD', ['predeclared_metrics', 'field_observations', 'tool_observations', 'criterion_results']),
    }
    for name, (kind, empty_arrays) in templates.items():
        data = read_json((ROOT / 'templates' / name).read_text(encoding='utf-8'))
        require(data['artifact_kind'] == kind and data['record_status'] == 'EMPTY_TEMPLATE',
                'Companion template lacks empty status: ' + name)
        require('kind' not in data and 'job_hash' not in data and 'plan_hash' not in data,
                'Companion template masquerades as canonical Job/Plan: ' + name)
        for key in empty_arrays:
            require(data[key] == [], 'Template contains fabricated observations/results: ' + name + ':' + key)
    raw = read_json((ROOT / 'templates/raw_measurement_observations.json').read_text(encoding='utf-8'))
    selected = read_json((ROOT / 'templates/measurement_profile_selection.json').read_text(encoding='utf-8'))
    pilot = read_json((ROOT / 'templates/pilot_case_record.json').read_text(encoding='utf-8'))
    require(raw['evidence_kind'] is None and raw['record_id'] is None, 'Raw template pretends to be real evidence')
    require(selected['selected_outer_mm'] is None and selected['sample_count'] is None,
            'Blank selection template contains measured dimensions or sample counts')
    require(all(value is None for value in selected['canonical_mapping_preview']['measurement_source'].values()),
            'Blank mapping preview claims a measured source')
    require(pilot['case_role'] is None and pilot['conclusion_and_limits'] is None,
            'Blank pilot template claims a role/result')
    groups.append('three companion templates remain blank and separate from canonical Job')

    json_count = 0
    for file in ROOT.rglob('*.json'):
        if 'archive' in file.relative_to(ROOT).parts:
            continue
        read_json(file.read_text(encoding='utf-8'))
        json_count += 1
    groups.append('all current JSON parses with duplicate-key and nonfinite-number rejection')
    unwanted = [file.relative_to(ROOT).as_posix() for file in ROOT.rglob('*')
                if file.is_file() and ('__pycache__' in file.parts or file.suffix in {'.pyc', '.tmp'})]
    require(not unwanted, 'Temporary/compiler artifacts in handoff: ' + repr(unwanted))
    groups.append('no Python bytecode or temporary files in the deliverable')
    print(json.dumps({
        'result': 'PASS', 'check_groups': len(groups), 'checks': groups,
        'current_json_files_read': json_count,
        'solver_executed': False, 'field_observations_created': False,
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        print(json.dumps({'result': 'FAIL', 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
