"""Run finite same-Job native regression checks and record solver evidence."""

from copy import deepcopy
import hashlib
import json
from math import prod
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'app'))
import container_app as app


def read(name):
    return json.loads((HERE / name).read_bytes())


def row(sku, dimensions, kg, *, count=1, required=False):
    return {'sku': sku, 'lot': 'TEST', 'quantity': count, 'length_mm': dimensions[0],
            'width_mm': dimensions[1], 'height_mm': dimensions[2], 'mass_kg': str(kg),
            'max_above_kg': '0', 'required': required}


def partial(rows, payload='2.000', preset='20DC'):
    return app.preset_job(preset, payload, rows, 'BEST_FEASIBLE_PARTIAL')


def solve(job, placed):
    result = app.run_job(job)
    assert result['ok'], result
    bundle = result['bundle']
    plan = bundle['plan']
    assert bundle['job'] == job and plan['plan_hash'] == app.checks.digest(plan, 'Plan')
    assert bundle['run']['job_ref'] == {key: job[key] for key in ('job_id', 'job_revision', 'job_hash')}
    assert plan['source']['run_id'] == bundle['run']['run_id']
    app.validate_result_snapshot(job, bundle['run'], plan, bundle['run']['run_id'])
    assert all(check['status'] == 'PASS' for check in plan['checks'] if check['required'])
    assert [placement['uid'] for placement in plan['placements']] == placed
    return bundle, result['mass_kg']


def summarize(bundle, mass):
    plan = bundle['plan']
    return {'job_ref': bundle['run']['job_ref'], 'run': bundle['run'], 'plan_hash': plan['plan_hash'],
            'validation': plan['plan_validation'], 'placed': plan['placements'], 'unplaced': plan['unplaced'],
            'checks': plan['checks'], 'mass_kg': mass, 'solver_options': bundle['solver_options'],
            'native_certificate': bundle['native_certificate']}


def failed(job, expected):
    result = app.run_job(job)
    assert not result['ok'] and result['status'] == expected and 'bundle' not in result
    return result['status']


def main():
    frozen = read('original-failure.json')
    before = frozen['outcome']['search_attempts'][0]
    assert len(frozen['outcome']['search_attempts']) == 1
    assert before['native_result']['Solution']['NumberOfItems'] == 0
    assert next(c for c in before['observed_candidates'][0]['checks'] if c['id'] == 'GOAL01')['status'] == 'FAIL'

    target = ['CT-001-001', 'CT-002-001', 'CT-002-002']
    changed, mass = solve(frozen['job'], target)
    assert mass == '34.000' and len(changed['search_attempts']) == 1 and changed['selected_search_attempt'] == 1
    prior_options = deepcopy(before['options'])
    new_options = deepcopy(changed['solver_options'])
    base_score = prior_options['priority']['max_offered_score']
    bonus = new_options['priority'].pop('required_bonus')
    assert bonus == base_score + 1
    assert new_options['items'][0]['profit'] == prior_options['items'][0]['profit'] + bonus
    assert new_options['priority']['max_offered_score'] == base_score + bonus
    new_options['items'][0]['profit'] -= bonus
    new_options['priority']['max_offered_score'] -= bonus
    assert new_options == prior_options
    assert len([check for check in changed['plan']['checks'] if check['required']]) == 11

    base, base_mass = solve(read('original-width300.json')['job'], target)
    mandatory = row('Required', (100, 100, 100), 1, required=True)
    small = row('Optional small', (120, 110, 130), 1)
    large = row('Optional large', (600, 500, 400), 2)
    rivalry = solve(partial([mandatory, large]), ['CT-001-001'])
    optional_only = solve(partial([{**mandatory, 'required': False}, large]), ['CT-002-001'])
    assert 'required_bonus' not in optional_only[0]['solver_options']['priority']
    volume_tie = solve(partial([mandatory, small, {**large, 'mass_kg': '1'}]), ['CT-001-001', 'CT-003-001'])
    required_only = solve(partial([mandatory]), ['CT-001-001'])
    assert 'required_bonus' not in required_only[0]['solver_options']['priority']
    legacy = solve(app.FIXTURE, sorted(unit['uid'] for unit in app.FIXTURE['cargo_units']))
    failures = {
        'required_outside': failed(partial([{**mandatory, 'length_mm': 6000}, small]), 'REQUIRED_CARGO_INFEASIBLE'),
        'no_fit': failed(partial([{**small, 'length_mm': 6000}]), 'NO_VALIDATED_PLAN'),
    }

    dimensions = app.PRESETS['45HC']['interior_mm']
    upper = partial([row('Max required', dimensions, 1, count=99, required=True),
                     row('Max optional', dimensions, 1)], '100.000', '45HC')
    options = app.cargo_manifest.solver_input(upper, 15)
    limit = options['priority']['max_offered_score']
    assert limit == 10000 * (3 * prod(dimensions) + 1) + 99 < 2**53
    assert int(float(limit)) == limit
    invalid = deepcopy(upper)
    invalid['container']['interior_mm'] = [100000] * 3
    try:
        app.cargo_manifest.solver_input(invalid, 15)
    except ValueError as exc:
        assert 'chính xác' in str(exc)
    else:
        raise AssertionError('Overflow was not rejected before native search')

    result = {
        'original_failure_sha256': hashlib.sha256((HERE / 'original-failure.json').read_bytes()).hexdigest(),
        'original': before,
        'exact310': {**summarize(changed, mass), 'attempts': changed['search_attempts']},
        'original300': summarize(base, base_mass),
        'required_rivalry': summarize(*rivalry), 'all_optional': summarize(*optional_only),
        'optional_volume_tie': summarize(*volume_tie), 'required_only': summarize(*required_only),
        'legacy_all_fit': summarize(*legacy), 'failures': failures,
        'largest_45HC_100_units_offer_exact_score': limit, 'unsupported_overflow_rejected': True,
    }
    (HERE / 'direct-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('PASS: unchanged 310 mm Job, legacy 300 mm, mixed/default goals, failures and exact native score bounds.')


if __name__ == '__main__':
    main()
