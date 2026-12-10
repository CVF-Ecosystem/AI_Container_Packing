"""Verify the narrow retry against the preserved failure and both ranking counterexamples."""

from copy import deepcopy
import json
from math import prod
from unittest.mock import patch

from check_repair import HERE, app, failed, partial, read, row, solve, summarize


def check_shared_deadline(job, frozen_attempt):
    options = app.cargo_manifest.solver_input(job, 15)
    attempt = frozen_attempt['observed_candidates'][0]
    raw_result = {
        'native_result': frozen_attempt['native_result'], 'built_items': [], 'built_bin': {},
        'certificate_csv': attempt['certificate'], 'solution_pool': [],
        'native_time_s': 15, 'proven_optimal': False,
        'started_at': frozen_attempt['started_at'], 'ended_at': frozen_attempt['ended_at'],
    }

    def completed_at_deadline(_options, _identity, output):
        output.update(raw_result)

    with patch.object(app.time, 'monotonic', side_effect=[0, 15]) as clock, \
            patch.object(app.native, 'run_native', side_effect=completed_at_deadline) as native:
        selected, attempts, state = app.search_partial(job, options, {'version': '0.1.1373'}, 'TEST-DEADLINE')
    assert selected is None and len(attempts) == native.call_count == 1 and state == 'TIMEOUT'
    assert clock.call_count == 2


def main():
    frozen = read('original-failure.json')
    witness = frozen['job']
    prior, = frozen['outcome']['search_attempts']
    target = ['CT-001-001', 'CT-002-001', 'CT-002-002']
    recovered, mass = solve(witness, target)
    first, second = recovered['search_attempts']
    assert first['options'] == prior['options']
    assert first['native_result']['Solution']['NumberOfItems'] == 0
    assert first['observed_candidates'][0]['certificate'] == prior['observed_candidates'][0]['certificate']
    assert recovered['selected_search_attempt'] == 2 and mass == '34.000'
    assert second['options']['objective'] == 'Knapsack' and 0 < second['options']['time_limit_s'] < 15
    options = deepcopy(second['options'])
    bonus = options['priority'].pop('required_bonus')
    assert bonus == first['options']['priority']['max_offered_score'] + 1
    assert len([check for check in recovered['plan']['checks'] if check['required']]) == 11
    options['time_limit_s'] = 15
    options['items'][0]['profit'] -= bonus
    options['priority']['max_offered_score'] -= bonus
    assert options == first['options']
    check_shared_deadline(witness, prior)

    original, original_mass = solve(read('original-width300.json')['job'], target)
    assert len(original['search_attempts']) == 1 and 'required_bonus' not in original['solver_options']['priority']
    regression = read('optional-count-regression.json')
    required = {**row('REQ', (100, 100, 100), 1, required=True), 'lot': 'DATAMOCK-QA'}
    large = {**row('LARGE', (650, 350, 260), 2), 'lot': 'DATAMOCK-QA'}
    small = {**row('SMALL', (120, 110, 100), 1, count=2), 'lot': 'DATAMOCK-QA'}
    retained = {}
    for label, items in (('order1', [required, large, small]), ('order2', [required, small, large])):
        baseline = regression[label]['old']
        job = partial(items, '3.000')
        assert job['job_hash'] == baseline['source_job_hash']
        won, picked_mass = solve(job, baseline['placed'])
        assert won['selected_search_attempt'] == 1 and len(won['search_attempts']) == 1
        assert won['solver_options'] == baseline['native_options']
        retained[label] = summarize(won, picked_mass)

    alternate = solve(partial([row('Two optional', (100, 100, 100), 1, count=2)]),
                      ['CT-001-001', 'CT-001-002'])
    assert [entry['options']['objective'] for entry in alternate[0]['search_attempts']] == ['Knapsack', 'OpenDimensionZ']
    assert alternate[0]['selected_search_attempt'] == 2
    goal_tie = solve(partial([{**small, 'quantity': 1}, {**large, 'mass_kg': '1.000'}], '1.000'),
                     ['CT-002-001'])
    assert goal_tie[0]['solver_options']['items'][1]['profit'] > goal_tie[0]['solver_options']['items'][0]['profit']
    legacy = solve(app.FIXTURE, sorted(unit['uid'] for unit in app.FIXTURE['cargo_units']))
    failures = {
        'required_outside': failed(partial([{**required, 'length_mm': 6000}, small]), 'REQUIRED_CARGO_INFEASIBLE'),
        'no_fit': failed(partial([{**small, 'length_mm': 6000}]), 'NO_VALIDATED_PLAN'),
    }

    dimensions = app.PRESETS['45HC']['interior_mm']
    upper = partial([row('Max required', dimensions, 1, count=99, required=True),
                     row('Max optional', dimensions, 1)], '100.000', '45HC')
    baseline = app.cargo_manifest.solver_input(upper, 15)
    retry = app.cargo_manifest.required_retry_options(baseline, 14)
    limit = retry['priority']['max_offered_score']
    assert limit == 10000 * (3 * prod(dimensions) + 1) + 99 < 2**53
    assert int(float(limit)) == limit and 'required_bonus' not in baseline['priority']
    overflow = deepcopy(upper)
    overflow['container']['interior_mm'] = [25000] * 3
    initial = app.cargo_manifest.solver_input(overflow, 15)
    try:
        app.cargo_manifest.required_retry_options(initial, 14)
    except ValueError as exc:
        assert 'chính xác' in str(exc)
    else:
        raise AssertionError('Retry score overflow was not rejected')

    evidence = {
        'same_witness': {**summarize(recovered, mass), 'attempts': recovered['search_attempts']},
        'width300': summarize(original, original_mass), 'unchanged_count_rivals': retained,
        'all_offered_alternate': {**summarize(*alternate), 'attempts': alternate[0]['search_attempts']},
        'nominal_volume_tie': summarize(*goal_tie), 'legacy_all_fit': summarize(*legacy),
        'failures': failures, 'deadline_guard_at_retry_boundary': 'PASS (isolated clock)',
        'largest_45HC_100_units_offer_exact_score': limit, 'unsupported_retry_overflow_rejected': True,
    }
    (HERE / 'convergence-direct-results.json').write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('PASS: same 310 mm Job, both original 3/4 count cases, legacy alternate, deadline and precision.')


if __name__ == '__main__':
    main()
