from decimal import Decimal
from itertools import product
from random import Random

import pytest

from app.engine import infer, match
from app.examples import EXAMPLES
from app.knowledge import load_rules
from app.presentation import build_result
from app.validation import validate_form

RULES = load_rules()


@pytest.mark.parametrize('example, expected', [
    ('ready', 'include'), ('defer', 'defer'), ('blocked', 'reject'),
    ('review', 'review'), ('unknown', 'collect_data'), ('weak', 'reject'),
])
def test_demonstration_cases(example, expected):
    facts, errors = validate_form(EXAMPLES[example]['values'])
    assert not errors
    assert infer(facts, RULES)['facts']['decision'] == expected


@pytest.mark.parametrize('occupancy, expected', [
    (0, 'low'), (39, 'low'), (40, 'moderate'), (69, 'moderate'),
    (70, 'high'), (100, 'high'), (None, 'unknown'),
])
def test_demand_boundaries(facts, occupancy, expected):
    facts['expected_occupancy'] = occupancy
    assert infer(facts, RULES)['facts']['demand_level'] == expected


def test_exact_budget_and_days_are_sufficient(facts):
    facts.update(budget_available=Decimal('10.20'), budget_required=Decimal('10.20'),
                 rehearsal_required=0, rehearsal_available=0)
    assert infer(facts, RULES)['facts']['decision'] == 'include'
    facts['budget_available'] = Decimal('10.19')
    assert infer(facts, RULES)['facts']['decision'] == 'defer'


def test_blocks_cannot_be_compensated_by_demand(facts):
    facts.update(expected_occupancy=100, rights='denied')
    result = infer(facts, RULES)
    assert result['facts']['decision'] == 'reject'
    assert [step['rule']['id'] for step in result['trace'] if 'decision' in step['rule']['then']] == ['R35']


def test_rejection_of_weak_concept_precedes_resource_deferral(facts):
    facts.update(artistic_score=2, budget_available=Decimal('0'))
    assert infer(facts, RULES)['facts']['decision'] == 'reject'


def test_independent_runs_do_not_share_facts(facts):
    original = facts.copy()
    first = infer({**facts, 'rights': 'denied'}, RULES)
    second = infer(facts, RULES)
    assert first['facts']['decision'] == 'reject'
    assert second['facts']['decision'] == 'include'
    assert facts == original


def test_rule_order_does_not_change_result(facts):
    shuffled = RULES.copy()
    Random(17).shuffle(shuffled)
    normal = infer(facts, RULES)
    for order in [list(reversed(RULES)), shuffled]:
        reordered = infer(facts, order)
        assert reordered['facts'] == normal['facts']
        assert {s['rule']['id'] for s in reordered['trace']} == {s['rule']['id'] for s in normal['trace']}


def test_explanation_is_a_complete_causal_chain(facts):
    result = build_result(infer(facts, RULES))
    by_id = {step['rule']['id']: step for step in result['chain']}
    assert result['final']['rule']['id'] == 'R40'
    assert {'R26', 'R34'} <= set(by_id)
    for step in result['chain']:
        for parent in step['parents']:
            assert parent in by_id
            assert by_id[parent]['round'] < step['round']
        earlier = facts.copy()
        for source in result['trace']:
            if source['round'] < step['round']:
                earlier.update(source['rule']['then'])
        ok, evidence = match(step['rule']['when'], earlier)
        assert ok
        assert evidence == step['evidence']


def test_unknown_facts_are_not_negative_facts():
    assert match({'fact': 'missing', 'op': 'ne', 'value': 'blocked'}, {}) == (False, [])
    assert infer({}, RULES) == {'facts': {}, 'trace': []}


def test_engine_detects_contradictory_assertions():
    rule = {'id': 'A', 'when': {'fact': 'x', 'op': 'eq', 'value': 1}, 'then': {'y': 2}}
    other = {**rule, 'id': 'B', 'then': {'y': 3}}
    with pytest.raises(ValueError, match='Противоречие'):
        infer({'x': 1}, [rule, other])


def test_all_logical_states_are_covered_without_conflicts(facts):
    """7776 состояний: все категории ресурсов, спроса, концепции и репертуара."""
    covered = set()
    count = 0
    for rights, funded, stage, cast, enough_time, demand, art, strategy, genre in product(
        ['confirmed', 'pending', 'denied'], [True, False],
        ['ready', 'adaptable', 'incompatible'], ['ready', 'partial', 'unavailable'],
        [True, False], [20, 55, 85, None], [2, 3, 5], ['yes', 'no'],
        ['deficit', 'balanced', 'excess'],
    ):
        case = {**facts, 'rights': rights, 'budget_required': Decimal('10'),
                'budget_available': Decimal('10') if funded else Decimal('9'),
                'stage': stage, 'cast': cast, 'rehearsal_required': 10,
                'rehearsal_available': 10 if enough_time else 9,
                'expected_occupancy': demand, 'artistic_score': art,
                'strategy': strategy, 'genre_balance': genre}
        # Независимая проверка по таблице принятия решений из описания модели.
        if rights == 'denied' or stage == 'incompatible' or cast == 'unavailable' or art <= 2:
            expected = 'reject'
        elif rights == 'pending' or not funded or stage == 'adaptable' or cast == 'partial' or not enough_time:
            expected = 'defer'
        elif strategy == 'no':
            expected = 'review'
        elif demand is None:
            expected = 'collect_data'
        elif demand < 40 or genre == 'excess':
            expected = 'review'
        else:
            expected = 'include'
        result = infer(case, RULES)
        assert result['facts']['decision'] == expected, case
        final_rules = [s for s in result['trace'] if 'decision' in s['rule']['then']]
        assert len(final_rules) == 1, case
        for key in ['resource_status', 'content_status']:
            assert sum(key in s['rule']['then'] for s in result['trace']) == 1, case
        ids = [s['rule']['id'] for s in result['trace']]
        assert len(ids) == len(set(ids))
        covered.update(ids)
        count += 1
    assert count == 7776
    assert len(RULES) == 40
    assert covered == {rule['id'] for rule in RULES}
