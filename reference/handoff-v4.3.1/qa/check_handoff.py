#!/usr/bin/env python3
"""Offline QA of handoff examples. Not the application's production validator."""
import argparse
import copy
import csv
import hashlib
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROT = {
    'XYZ': [(0, 1), (1, 1), (2, 1)],
    'YXZ': [(1, 1), (0, -1), (2, 1)],
    'ZYX': [(2, 1), (1, 1), (0, -1)],
    'YZX': [(1, 1), (2, 1), (0, 1)],
    'XZY': [(0, 1), (2, 1), (1, -1)],
    'ZXY': [(2, 1), (0, 1), (1, 1)],
}
CORE_REQUIRED = {'I01', 'I02', 'I03', 'G01', 'G02', 'G03', 'W01', 'R01', 'GOAL01'}
SUPPORTED_CHECKS = CORE_REQUIRED | {'S01', 'S02'}
CHECK_STATUSES = {'PASS', 'FAIL', 'NOT_CHECKED', 'NOT_APPLICABLE', 'ERROR'}


class HarnessScopeError(ValueError):
    """The finite reference evaluator cannot assess this declared capability."""


def required_check_ids(job):
    """Requiredness comes from Job/core policy, never a candidate's row flag."""
    required = CORE_REQUIRED | set(job['policy']['required_checks'])
    if job['policy']['support_policy'] == 'BOX_MODEL_FULL_BASE':
        required.add('S01')
    unsupported = required - SUPPORTED_CHECKS
    if unsupported:
        raise HarnessScopeError('UNSUPPORTED_REQUIRED_CHECK: ' + ','.join(sorted(unsupported)))
    return required


def reduce_plan_validation(job, report):
    """Reduce evaluated check records; unknown/error/missing is not a false FAIL.

    This finite evaluator proves no required-check NOT_APPLICABLE rule. In
    particular, zero applied load does not exempt an unknown S02 strength limit.
    STALE/currentness is still handled separately against the active Job.
    """
    required = required_check_ids(job)
    statuses = {ident: report.get(ident, {}).get('status') for ident in required}
    if any(status == 'FAIL' for status in statuses.values()):
        return 'FAILED'
    if any(status != 'PASS' for status in statuses.values()):
        return 'INCOMPLETE'
    return 'VALIDATED_DECLARED_CHECKS'


def load(path):
    def invalid_constant(value):
        raise ValueError('Nonfinite JSON number: ' + value)
    return json.loads(Path(path).read_text(encoding='utf-8'), parse_constant=invalid_constant)


def normalized(value, key=''):
    if isinstance(value, dict):
        return {k: normalized(v, k) for k, v in sorted(value.items())}
    if isinstance(value, list):
        values = [normalized(v) for v in value]
        order = {'cargo_types': 'cargo_type_id', 'cargo_units': 'uid', 'placements': 'uid', 'unplaced': 'uid', 'checks': 'id'}
        if key in order:
            return sorted(values, key=lambda v: v[order[key]])
        if key in {'target_uids', 'required_checks', 'allowed_rotations'}:
            return sorted(values)
        return values
    if isinstance(value, float):
        raise ValueError('Examples use integer mm and canonical decimal strings, not floats')
    return value


def digest(obj, kind):
    excluded = {'job_hash', 'job_id', 'job_revision', 'created_at', 'updated_at'} if kind == 'Job' else {'plan_hash'}
    value = normalized({k: v for k, v in obj.items() if k not in excluded})
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def kg(value):
    assert isinstance(value, str) and re.fullmatch(r'(0|[1-9][0-9]*)\.[0-9]{3}', value), ('kg format', value)
    return Decimal(value)


def ints(value, length, positive=False):
    return isinstance(value, list) and len(value) == length and all(type(x) is int and (x > 0 if positive else x >= 0) for x in value)


def body_local(t):
    mode = t['dimension_mode']
    if mode == 'MEASURED':
        return list(t['measured_outer_mm'])
    if mode == 'CONSERVATIVE':
        bulge = t['physical_bulge_faces_mm']
        return [t['nominal_mm'][i] + bulge[2*i] + bulge[2*i+1] for i in range(3)]
    assert mode == 'NOMINAL'
    return list(t['nominal_mm'])


def oriented(t, token):
    b, u = body_local(t), t['uncertainty_reserve_faces_mm']
    size, faces = [], []
    for axis, sign in ROT[token]:
        size.append(b[axis])
        pair = u[2*axis:2*axis+2]
        faces.extend(pair if sign > 0 else pair[::-1])
    return size, faces


def validate_job(j):
    assert j['kind'] == 'Job' and j['schema_version'] == '0.2.0'
    assert j['hash_contract_version'] == 'v42-canonical-json-1'
    assert type(j['job_revision']) is int and j['job_revision'] > 0
    assert ints(j['container']['interior_mm'], 3, True)
    assert kg(j['container']['payload_kg']) > 0
    types = {t['cargo_type_id']: t for t in j['cargo_types']}
    units = {u['uid']: u for u in j['cargo_units']}
    assert len(types) == len(j['cargo_types']) and len(units) == len(j['cargo_units'])
    for t in types.values():
        assert ints(t['nominal_mm'], 3, True)
        assert ints(t['physical_bulge_faces_mm'], 6) and ints(t['uncertainty_reserve_faces_mm'], 6)
        assert ints(body_local(t), 3, True) and kg(t['gross_mass_kg']) > 0
        assert t['allowed_rotations'] and len(set(t['allowed_rotations'])) == len(t['allowed_rotations'])
        assert type(t['stackability']) is bool
        if t['max_weight_above_kg'] is not None:
            assert kg(t['max_weight_above_kg']) >= 0
        for token in t['allowed_rotations']:
            assert token in ROT
            _, faces = oriented(t, token)
            if j['policy']['support_policy'] == 'BOX_MODEL_FULL_BASE':
                assert faces[4:] == [0, 0], 'UNSUPPORTED_PROFILE: virtual world Z reserve'
    for u in units.values():
        assert u['cargo_type_id'] in types and type(u['required']) is bool
    target = j['goal']['target_uids']
    assert len(target) == len(set(target)) and set(target) <= set(units)
    assert {u['uid'] for u in units.values() if u['required']} <= set(target)
    assert j['goal']['mode'] in {'CAN_ALL_FIT', 'BEST_FEASIBLE_PARTIAL'}
    declared = j['policy']['required_checks']
    assert len(declared) == len(set(declared)), 'Duplicate declared required check'
    assert CORE_REQUIRED <= set(declared), 'Missing core required check in Job policy'
    if j['policy']['support_policy'] == 'BOX_MODEL_FULL_BASE':
        assert 'S01' in declared, 'Missing S01 required by BOX_MODEL_FULL_BASE'
    required_check_ids(j)
    c, g, dims = j['policy']['container_clearance_faces_mm'], j['policy']['inter_item_gap_world_mm'], j['container']['interior_mm']
    assert ints(c, 6) and ints(g, 3) and c[4] == 0 and g[2] == 0
    assert all(dims[i] > c[2*i] + c[2*i+1] for i in range(3))
    a = j['container']['door_aperture_mm']
    assert 0 <= a['y_min_mm'] < a['y_max_mm'] <= dims[1]
    assert 0 <= a['z_min_mm'] < a['z_max_mm'] <= dims[2]
    assert j['job_hash'] == digest(j, 'Job'), 'Job hash mismatch'
    return types, units


def union_area(rectangles):
    if not rectangles:
        return 0
    xs = sorted({r[k] for r in rectangles for k in (0, 2)})
    ys = sorted({r[k] for r in rectangles for k in (1, 3)})
    return sum((x1-x0)*(y1-y0) for x0, x1 in zip(xs, xs[1:]) for y0, y1 in zip(ys, ys[1:])
               if any(r[0] <= x0 and x1 <= r[2] and r[1] <= y0 and y1 <= r[3] for r in rectangles))


def computed_check_report(j, p):
    """Finite reference report with explicit statuses, including S02 per-UID evidence."""
    types, units = validate_job(j)
    placements = p['placements']
    placed = [a['uid'] for a in placements]
    unplaced = [a['uid'] for a in p['unplaced']]
    assert all(uid in units for uid in placed + unplaced), 'Unknown UID'
    ok = {}
    ok['I01'] = all(p['source'][k] == j[k] for k in ('job_id', 'job_revision', 'job_hash'))
    ok['I02'] = len(placed) == len(set(placed)) and len(unplaced) == len(set(unplaced)) and not (set(placed) & set(unplaced)) and set(placed + unplaced) == set(units) and set(placed) <= set(j['goal']['target_uids'])
    ok['I03'] = all(a['body_size_mm'] == oriented(types[units[a['uid']]['cargo_type_id']], a['orientation'])[0] for a in placements)
    ok['R01'] = all(a['orientation'] in types[units[a['uid']]['cargo_type_id']]['allowed_rotations'] for a in placements)
    ok['G01'] = all(ints(a['body_origin_mm'], 3) and ints(a['body_size_mm'], 3, True) for a in placements)
    envelopes = []
    for a in placements:
        t = types[units[a['uid']]['cargo_type_id']]
        b, r = oriented(t, a['orientation'])
        envelopes.append(([a['body_origin_mm'][i]-r[2*i] for i in range(3)], [b[i]+r[2*i]+r[2*i+1] for i in range(3)]))
    c, g, d = j['policy']['container_clearance_faces_mm'], j['policy']['inter_item_gap_world_mm'], j['container']['interior_mm']
    ok['G02'] = all(all(o[i] >= c[2*i] and o[i]+s[i] <= d[i]-c[2*i+1] for i in range(3)) for o, s in envelopes)
    ok['G03'] = all(any(o1[k]+s1[k]+g[k] <= o2[k] or o2[k]+s2[k]+g[k] <= o1[k] for k in range(3))
                    for i, (o1, s1) in enumerate(envelopes) for o2, s2 in envelopes[i+1:])
    ok['W01'] = sum((kg(types[units[uid]['cargo_type_id']]['gross_mass_kg']) for uid in placed), Decimal(0)) <= kg(j['container']['payload_kg'])
    target = set(j['goal']['target_uids'])
    required = {uid for uid, u in units.items() if u['required']}
    ok['GOAL01'] = set(placed) <= target and (target if j['goal']['mode'] == 'CAN_ALL_FIT' else required) <= set(placed)
    graph = {uid: set() for uid in placed}
    support_ok = True
    for top in placements:
        o, s = top['body_origin_mm'], top['body_size_mm']
        if o[2] == 0:
            continue
        contact = []
        for lower in placements:
            q, t = lower['body_origin_mm'], lower['body_size_mm']
            if q[2] + t[2] != o[2]:
                continue
            rect = [max(o[0], q[0]), max(o[1], q[1]), min(o[0]+s[0], q[0]+t[0]), min(o[1]+s[1], q[1]+t[1])]
            if rect[0] < rect[2] and rect[1] < rect[3]:
                contact.append(rect)
                graph[lower['uid']].add(top['uid'])
                support_ok &= types[units[lower['uid']]['cargo_type_id']]['stackability']
        support_ok &= union_area(contact) == s[0]*s[1]
    ok['S01'] = bool(support_ok)
    def descendants(uid):
        found, pending = set(), list(graph[uid])
        while pending:
            current = pending.pop()
            if current == uid:
                raise ValueError('INVALID_SUPPORT_GRAPH_CYCLE')
            if current not in found:
                found.add(current)
                pending.extend(graph[current])
        return found
    strength_rows = []
    for uid in sorted(placed):
        t = types[units[uid]['cargo_type_id']]
        limit = t['max_weight_above_kg']
        row = {'uid': uid, 'max_weight_above_kg': limit}
        try:
            above = descendants(uid)
            load_above = sum((kg(types[units[x]['cargo_type_id']]['gross_mass_kg']) for x in above), Decimal(0))
            row.update(descendant_uids=sorted(above), load_above_kg=format(load_above, '.3f'))
            if limit is None:
                row.update(status='NOT_CHECKED', reason_code='STRENGTH_LIMIT_UNKNOWN')
            elif load_above <= kg(limit):
                row.update(status='PASS', reason_code='LOAD_WITHIN_DECLARED_LIMIT')
            else:
                row.update(status='FAIL', reason_code='LOAD_EXCEEDS_DECLARED_LIMIT')
        except (AssertionError, ValueError, KeyError, TypeError) as exc:
            row.update(status='ERROR', reason_code='STRENGTH_EVALUATION_ERROR', detail=str(exc))
        strength_rows.append(row)
    strength_statuses = {row['status'] for row in strength_rows}
    if 'FAIL' in strength_statuses:
        strength_status = 'FAIL'
    elif 'ERROR' in strength_statuses:
        strength_status = 'ERROR'
    elif 'NOT_CHECKED' in strength_statuses:
        strength_status = 'NOT_CHECKED'
    else:
        strength_status = 'PASS'
    required = required_check_ids(j)
    report = {
        ident: {
            'id': ident, 'status': 'PASS' if value else 'FAIL',
            'required': ident in required, 'method': 'finite-reference-fixture-check',
            'evidence': 'Recomputed from the Job and body placements; no solver or field evidence.'
        }
        for ident, value in ok.items()
    }
    report['S02'] = {
        'id': 'S02', 'status': strength_status, 'required': 'S02' in required,
        'method': 'FULL_UNIQUE_DESCENDANTS_PER_SUPPORT',
        'evidence': 'Declared limits compared with unique descendant loads. Unknown remains NOT_CHECKED even at zero load.',
        'per_uid': strength_rows
    }
    return report


def computed_checks(j, p):
    """Status strings for every check; callers must compare explicitly, not use truthiness."""
    return {ident: row['status'] for ident, row in computed_check_report(j, p).items()}


def validate_plan(j, p):
    assert p['kind'] == 'Plan' and p['evidence_kind'] == 'SYNTHETIC_HAND_AUTHORED'
    assert p['validation_policy_version'] == j['policy']['policy_version'], 'Validation policy version mismatch'
    report = computed_check_report(j, p)
    actual = {ident: row['status'] for ident, row in report.items()}
    required = required_check_ids(j)
    rows = {r['id']: r for r in p['checks']}
    assert len(rows) == len(p['checks']), 'Duplicate check row'
    for ident, row in rows.items():
        assert row['status'] in CHECK_STATUSES, 'Unknown check status: ' + ident
        assert row['required'] is (ident in required), 'Required flag mismatch: ' + ident
        if ident in report:
            assert row['status'] == actual[ident], 'Check status mismatch: ' + ident
        elif row['status'] in {'PASS', 'FAIL'}:
            raise HarnessScopeError('UNSUPPORTED_DECLARED_CHECK_RESULT: ' + ident)
    if 'S02' not in required and actual['S02'] != 'PASS':
        assert 'S02' in rows, 'Optional S02 unknown/failure must remain visible in the report'
    # Missing saved coverage cannot become a success merely by recomputation.
    # A violation independently found here still takes precedence: omitting its
    # row must not hide known FAIL behind INCOMPLETE.
    covered = {
        ident: row for ident, row in report.items()
        if ident in rows or (ident in required and row['status'] == 'FAIL')
    }
    expected_validation = reduce_plan_validation(j, covered)
    assert p['plan_validation'] == expected_validation, 'Plan validation state mismatch: expected ' + expected_validation
    if j['goal']['mode'] == 'CAN_ALL_FIT':
        assert p['goal_result'] == ('ALL_TARGET_UNITS_PLACED' if actual['GOAL01'] == 'PASS' else 'TARGET_UNITS_MISSING')
    else:
        assert p['goal_result'] == ('REQUIRED_PLACED_PARTIAL' if actual['GOAL01'] == 'PASS' else 'REQUIRED_UNITS_MISSING')
    assert p['plan_hash'] == digest(p, 'Plan'), 'Plan hash mismatch'
    return actual


def verify_replay(job, plan, replay):
    assert replay['source'] == dict(plan['source'], plan_hash=plan['plan_hash'])
    assert replay['sequence_kind'] == 'PRESENTATION_ORDER'
    assert replay['scene_transform_id'] == 'door_front_y_up_v1'
    assert replay['path_check']['status'] == 'NOT_CHECKED'
    assert replay['path_check']['method'] == 'none'
    lookup = {p['uid']: p for p in plan['placements']}
    assert {s['uid'] for s in replay['steps']} == set(lookup) and len(replay['steps']) == len(lookup)
    for index, step in enumerate(replay['steps'], 1):
        item = lookup[step['uid']]
        assert step['step'] == index and step['to_mm'] == item['body_origin_mm'] and step['orientation'] == item['orientation']
        assert step['from_mm'][0] < 0 and step['path_status'] == 'NOT_CHECKED'
        assert step['motion_kind'] == 'AXIS_ALIGNED_TRANSLATIONS'
        previous, duration = step['from_mm'], 0
        for seg in step['segments']:
            assert seg['from_mm'] == previous
            assert sum(a != b for a, b in zip(seg['from_mm'], seg['to_mm'])) == 1
            assert type(seg['duration_ms']) is int and seg['duration_ms'] > 0
            previous = seg['to_mm']
            duration += seg['duration_ms']
        assert previous == item['body_origin_mm'] and duration == step['duration_ms']
    return len(replay['steps'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--skip-manifest', action='store_true', help='Authoring only; final delivery must check manifest')
    args = parser.parse_args()
    catalog = load(ROOT/'examples/catalog.json')
    checks = []
    jobs = {}
    for entry in catalog['cases']:
        j, run, p = [load(ROOT/'examples'/entry[name]) for name in ('job', 'run', 'plan')]
        validate_job(j)
        assert run['kind'] == 'RunRecord' and run['run_state'] == 'DRAFT' and run['solver'] is None
        assert run['evidence_kind'] == 'SYNTHETIC_HAND_AUTHORED'
        assert run['job_ref'] == {key: j[key] for key in ('job_id', 'job_revision', 'job_hash')}
        assert p['source']['run_id'] == run['run_id']
        actual = validate_plan(j, p)
        assert (actual['GOAL01'] == 'PASS') == entry['expected_goal_pass']
        jobs[entry['case_id']] = (j, p)
        checks.append(entry['case_id'] + ': expected outcome and hashes')
    j, p = jobs['measured_all_fit']
    bad = jobs['required_missing'][1]
    assert computed_checks(j, bad)['I02'] == 'PASS' and computed_checks(j, bad)['GOAL01'] == 'FAIL'
    assert j['job_hash'] != jobs['conservative_compare'][0]['job_hash']
    assert len({t['sku'] for t in j['cargo_types']}) == 1 and len(j['cargo_types']) == 2
    checks.extend(['required missing despite complete inventory', 'comparison hashes differ', 'same SKU distinct lots/types'])
    sample = j['cargo_types'][0]
    assert body_local(sample) == [470, 310, 260]
    assert body_local(dict(sample, dimension_mode='CONSERVATIVE')) == [470, 310, 260]
    assert body_local(dict(sample, dimension_mode='NOMINAL')) == [450, 300, 250]
    checks.append('measured no double bulge')
    oriented_size, faces = oriented(dict(sample, nominal_mm=[200,300,400], dimension_mode='NOMINAL', uncertainty_reserve_faces_mm=[1,2,3,4,0,0]), 'YXZ')
    assert oriented_size == [300,200,400] and faces == [3,4,2,1,0,0]
    assert union_area([[0,0,6,10], [4,0,8,10]]) == 80
    checks.extend(['signed asymmetric reserve transform', 'support rectangle union not summed'])
    stacked = copy.deepcopy(p)
    lower = next(a for a in stacked['placements'] if a['uid'] == 'A-001')
    upper = next(a for a in stacked['placements'] if a['uid'] == 'A-002')
    upper['body_origin_mm'] = [lower['body_origin_mm'][0], lower['body_origin_mm'][1], lower['body_origin_mm'][2]+lower['body_size_mm'][2]]
    assert computed_checks(j, stacked)['S01'] == 'PASS'
    no_stack = copy.deepcopy(j)
    no_stack['cargo_types'][0]['stackability'] = False
    no_stack['job_hash'] = digest(no_stack, 'Job')
    assert computed_checks(no_stack, stacked)['S01'] == 'FAIL'
    checks.append('no-stack enforced independently of strength check')
    upper['body_origin_mm'][2] += 20
    assert computed_checks(j, stacked)['S01'] == 'FAIL'
    checks.append('body support contact vs virtual gap')
    invalid = copy.deepcopy(j)
    invalid['cargo_types'][0]['uncertainty_reserve_faces_mm'][4] = 10
    invalid['job_hash'] = digest(invalid, 'Job')
    try:
        validate_job(invalid)
    except AssertionError as exc:
        assert 'UNSUPPORTED_PROFILE' in str(exc)
    else:
        raise AssertionError('Unsupported vertical reserve accepted')
    checks.append('unsupported vertical reserve rejected')
    verify_replay(j, p, load(ROOT/'examples/replay_measured.json'))
    checks.append('replay UID poses and motion segments')
    with (ROOT/'examples/export_measured.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert {r['UID'] for r in rows} == {a['uid'] for a in p['placements']}
    for row in rows:
        item = next(a for a in p['placements'] if a['uid'] == row['UID'])
        assert [int(row[k]) for k in ('X_mm','Y_mm','Z_mm')] == item['body_origin_mm']
        assert [int(row[k]) for k in ('L_mm','W_mm','H_mm')] == item['body_size_mm']
        assert row['Rotation'] == item['orientation'] and row['PlanHash'] == p['plan_hash'] and row['JobHash'] == j['job_hash']
    checks.append('CSV per-UID final pose/hash parity')
    reordered = copy.deepcopy(j)
    reordered['cargo_types'].reverse()
    reordered['cargo_units'].reverse()
    assert digest(reordered, 'Job') == j['job_hash']
    reordered['job_revision'] += 1
    assert digest(reordered, 'Job') == j['job_hash'] and p['source']['job_revision'] != reordered['job_revision']
    missing_row = copy.deepcopy(p)
    missing_row['checks'] = [r for r in missing_row['checks'] if r['id'] != 'G03']
    missing_row['plan_hash'] = digest(missing_row, 'Plan')
    try:
        validate_plan(j, missing_row)
    except AssertionError as exc:
        assert 'Plan validation state mismatch: expected INCOMPLETE' in str(exc)
    else:
        raise AssertionError('Omitted required check accepted')
    missing_row['plan_validation'] = 'INCOMPLETE'
    missing_row['plan_hash'] = digest(missing_row, 'Plan')
    validate_plan(j, missing_row)
    checks.extend(['canonical ordering and revision attribution', 'omitted required check cannot retain success; INCOMPLETE retained'])
    for path in ROOT.rglob('*.md'):
        if 'archive' in path.relative_to(ROOT).parts:
            continue
        text = path.read_text(encoding='utf-8')
        assert text.count('```') % 2 == 0, ('unbalanced fence', path.name)
        assert '/workspace/' not in text and 'turn349740096' not in text
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', text):
            if re.match(r'^[a-zA-Z]+:', target) or target.startswith('#'):
                continue
            local = (path.parent/target.split('#')[0]).resolve()
            assert local.is_relative_to(ROOT.resolve()) and local.exists(), ('broken link', path.name, target)
    checks.append('current Markdown links and fences')
    archive = load(ROOT/'archive/v4_1/PACKAGE_MANIFEST.json')
    for name, item in archive['files'].items():
        data = (ROOT/'archive/v4_1'/name).read_bytes()
        assert len(data) == item['bytes'] and hashlib.sha256(data).hexdigest() == item['sha256']
    checks.append('original v4.1 manifest content preserved')
    manifest_count = None
    if not args.skip_manifest:
        manifest = load(ROOT/'PACKAGE_MANIFEST.json')
        actual = {f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*') if f.is_file() and f != ROOT/'PACKAGE_MANIFEST.json'}
        assert set(manifest['files']) == actual, 'Manifest file inventory mismatch'
        for name, item in manifest['files'].items():
            data = (ROOT/name).read_bytes()
            assert len(data) == item['bytes'] and hashlib.sha256(data).hexdigest() == item['sha256'], name
        manifest_count = len(manifest['files'])
        checks.append('complete package manifest')
    print(json.dumps({'result':'PASS','scope':'handoff examples, invariants, source archive and package integrity only','checks':checks,'check_groups':len(checks),'manifest_files_verified':manifest_count,'solver_executed':False,'windows_tested':False,'rendered_ui_tested':False,'field_pilot_done':False}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if not __debug__:
        print(json.dumps({'result':'NOT_RUN','error':'Do not use python -O: this inherited fixture harness requires assertions'}), file=sys.stderr)
        raise SystemExit(2)
    try:
        main()
    except (AssertionError, ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({'result':'FAIL','error':str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
