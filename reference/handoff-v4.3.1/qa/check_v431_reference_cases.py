#!/usr/bin/env python3
"""Offline QA of the hand-authored positive stacked witness; never a solver run."""
from __future__ import annotations

import copy
import json
import runpy
import sys
from decimal import Decimal
from importlib.metadata import version
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    if not __debug__:
        print(json.dumps({
            'result': 'NOT_RUN', 'code': 'OPTIMIZED_MODE_UNSUPPORTED',
            'reason': 'Reference helpers use assertions. Run this QA without python -O.',
        }))
        return 2
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        print(json.dumps({
            'result': 'NOT_RUN', 'code': 'DEPENDENCY_MISSING', 'dependency': 'jsonschema',
            'reason': 'Use the existing qa/requirements.txt dependency. This script does not install or download it.',
        }))
        return 2

    helpers = runpy.run_path(str(ROOT / 'qa/check_handoff.py'), run_name='reference_helpers')
    load = helpers['load']
    job, run, plan = [load(ROOT / 'examples' / (kind + '_stacked_positive.json'))
                      for kind in ('job', 'run', 'plan')]
    passed = []

    def checked(label):
        passed.append(label)

    for schema_name, value in [('job', job), ('run', run), ('plan', plan)]:
        schema = load(ROOT / 'schemas' / (schema_name + '.schema.json'))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(value)
    checked('Three new records pass the existing JSON Schemas')

    types, units = helpers['validate_job'](job)
    actual = helpers['validate_plan'](job, plan)
    report = helpers['computed_check_report'](job, plan)
    job_ref = {key: job[key] for key in ('job_id', 'job_revision', 'job_hash')}
    ensure(run['job_ref'] == job_ref, 'Run Job reference mismatch')
    ensure(plan['source'] == dict(job_ref, run_id=run['run_id']), 'Plan source mismatch')
    ensure(job['job_hash'] == helpers['digest'](job, 'Job'), 'Job hash mismatch')
    ensure(plan['plan_hash'] == helpers['digest'](plan, 'Plan'), 'Plan hash mismatch')
    ensure(all(actual[c] == 'PASS' for c in helpers['required_check_ids'](job)), 'Required check not PASS')
    ensure(helpers['reduce_plan_validation'](job, report) == 'VALIDATED_DECLARED_CHECKS', 'Unexpected validation state')
    checked('Refs, canonical hashes and all required checks agree with the reference evaluator')

    ensure(run['run_state'] == 'DRAFT' and run['solver'] is None, 'Fixture must not claim a solver run')
    ensure(run['evidence_kind'] == plan['evidence_kind'] == 'SYNTHETIC_HAND_AUTHORED', 'False runtime provenance')
    ensure(job['container']['source']['kind'] == 'SYNTHETIC' and not job['container']['verified_for_real_unit'], 'Container provenance changed')
    ensure(all(t['measurement_source']['kind'] == 'SYNTHETIC' for t in types.values()), 'Cargo provenance changed')
    saved_checks = {row['id']: row for row in plan['checks']}
    ensure(all(saved_checks[c]['status'] == 'NOT_CHECKED' for c in ('E01', 'D02', 'FLOOR01', 'T01')), 'Unperformed check claimed')
    checked('Synthetic attribution and unperformed native/path/field checks remain explicit')

    ensure(len(types) == 2 and len({t['sku'] for t in types.values()}) == 1, 'Expected two types sharing one SKU')
    ensure(len({t['lot'] for t in types.values()}) == 2, 'Distinct lots must remain distinct')
    for cargo_type in types.values():
        ensure(cargo_type['dimension_mode'] == 'CONSERVATIVE', 'Unexpected mode')
        ensure(helpers['body_local'](cargo_type) == [580, 430, 300], 'Physical bulge/body mismatch')
        body, reserve = helpers['oriented'](cargo_type, 'XYZ')
        ensure(reserve == [5, 5, 5, 5, 0, 0], 'Reserve profile changed')
        ensure([body[i] + reserve[2*i] + reserve[2*i+1] for i in range(3)] == [590, 440, 300], 'Envelope mismatch')
        ensure(cargo_type['max_weight_above_kg'] is not None, 'Positive witness needs known strength limits')
    total_mass = sum((Decimal(types[u['cargo_type_id']]['gross_mass_kg']) for u in units.values()), Decimal(0))
    ensure(total_mass == Decimal('54.000'), 'Expected 3x10 kg + 2x12 kg without grouping by SKU')
    ensure(job['policy']['inter_item_gap_world_mm'] == [2, 2, 0], 'Gap profile changed')
    ensure(actual['G02'] == actual['G03'] == actual['W01'] == 'PASS', 'Containment/gap/payload failed')
    checked('Body versus reserve, envelope gaps, two lots and 54 kg payload are checked')

    ensure(len(units) == 5 and all(u['required'] for u in units.values()), 'All five units must be required')
    ensure(job['goal']['mode'] == 'CAN_ALL_FIT' and set(job['goal']['target_uids']) == set(units), 'Target set changed')
    ensure(all(t['allowed_rotations'] == ['XYZ'] for t in types.values()), 'Floor-area argument requires fixed allowed footprint')
    required_floor_area = sum(helpers['body_local'](types[u['cargo_type_id']])[0] *
                              helpers['body_local'](types[u['cargo_type_id']])[1]
                              for u in units.values())
    container_floor_area = job['container']['interior_mm'][0] * job['container']['interior_mm'][1]
    ensure(required_floor_area == 1247000 and container_floor_area == 1080000, 'Reference dimensions changed')
    ensure(required_floor_area > container_floor_area, 'This fixture no longer forces stacking')
    checked('Required BODY floor area exceeds the full floor under every allowed orientation')

    placed = {row['uid']: row for row in plan['placements']}
    ensure(sum(row['body_origin_mm'][2] == 0 for row in placed.values()) == 4, 'Expected four floor units')
    top, base = placed['STACK-B-002'], placed['STACK-A-001']
    ensure(top['body_origin_mm'][:2] == base['body_origin_mm'][:2], 'Top/base XY mismatch')
    ensure(top['body_size_mm'][:2] == base['body_size_mm'][:2], 'Full BODY footprint mismatch')
    ensure(top['body_origin_mm'][2] == base['body_origin_mm'][2] + base['body_size_mm'][2], 'No exact BODY support contact')
    loads = {row['uid']: row for row in report['S02']['per_uid']}
    ensure(loads['STACK-A-001']['descendant_uids'] == ['STACK-B-002'], 'Support descendant mismatch')
    ensure(loads['STACK-A-001']['load_above_kg'] == '12.000' and loads['STACK-A-001']['max_weight_above_kg'] == '40.000', 'Base load/limit mismatch')
    ensure(all(row['status'] == 'PASS' for row in loads.values()), 'Known strength limit failed')
    ensure(all(row['load_above_kg'] == '0.000' for uid, row in loads.items() if uid != 'STACK-A-001'), 'Unexpected additional support load')
    checked('One exact BODY stack has full-base support and known nonzero load within limit')

    lifted = copy.deepcopy(plan)
    next(row for row in lifted['placements'] if row['uid'] == 'STACK-B-002')['body_origin_mm'][2] += 1
    lifted_report = helpers['computed_check_report'](job, lifted)
    ensure(lifted_report['S01']['status'] == 'FAIL', 'A 1 mm unsupported lift must fail S01')
    ensure(lifted_report['G03']['status'] == lifted_report['GOAL01']['status'] == 'PASS', 'Lift counterexample conflates overlap or missing goal')
    ensure(helpers['reduce_plan_validation'](job, lifted_report) == 'FAILED', 'Unsupported lift must fail validation')
    checked('In-memory counterexample: a 1 mm lift fails BODY support despite fitting geometry')

    weaker_job, weaker_plan = copy.deepcopy(job), copy.deepcopy(plan)
    next(t for t in weaker_job['cargo_types'] if t['cargo_type_id'] == 'TYPE-STACK-A')['max_weight_above_kg'] = '11.999'
    weaker_job['job_revision'] += 1
    weaker_job['job_hash'] = helpers['digest'](weaker_job, 'Job')
    weaker_plan['source'].update({key: weaker_job[key] for key in ('job_id', 'job_revision', 'job_hash')})
    weaker_report = helpers['computed_check_report'](weaker_job, weaker_plan)
    ensure(weaker_report['S02']['status'] == 'FAIL', '12 kg exceeds 11.999 kg')
    ensure(all(weaker_report[c]['status'] == 'PASS' for c in ('I01', 'G02', 'G03', 'S01', 'GOAL01')), 'Strength counterexample conflates unrelated checks')
    ensure(helpers['reduce_plan_validation'](weaker_job, weaker_report) == 'FAILED', 'Over-limit stack must fail validation')
    checked('In-memory counterexample: a known 11.999 kg limit fails the actual 12 kg load')

    missing = copy.deepcopy(plan)
    missing['placements'] = [row for row in missing['placements'] if row['uid'] != 'STACK-B-002']
    missing['unplaced'] = [{'uid': 'STACK-B-002', 'reason_code': 'SYNTHETIC_NEGATIVE_CASE'}]
    missing_report = helpers['computed_check_report'](job, missing)
    ensure(missing_report['I02']['status'] == 'PASS' and missing_report['GOAL01']['status'] == 'FAIL', 'Required UID must stay accounted for while goal fails')
    ensure(all(missing_report[c]['status'] == 'PASS' for c in ('G02', 'G03', 'S01', 'S02')), 'Four floor units should still fit')
    ensure(helpers['reduce_plan_validation'](job, missing_report) == 'FAILED', 'Dropping the required top unit must not pass')
    checked('In-memory counterexample: dropping the required top UID fails goal despite a valid floor layout')

    print(json.dumps({
        'result': 'PASS', 'groups_passed': len(passed), 'groups': passed,
        'schema_dependency': 'jsonschema==' + version('jsonschema'),
        'required_floor_area_mm2': required_floor_area,
        'container_floor_area_mm2': container_floor_area,
        'required_checks': actual,
        'source': 'SYNTHETIC_HAND_AUTHORED', 'solver_executed': False,
        'scope': 'Finite reference fixture only; not production validation, native search, Windows, UI motion or field safety.',
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({'result': 'FAIL', 'error_type': type(exc).__name__, 'error': str(exc)}, ensure_ascii=False))
        raise SystemExit(1)
