"""Corte 3: ablação leave-one-region-out e veredito de estabilidade (§9.3)."""
import pytest

from neurovolumes import (FEATURES, THRESHOLDS, ablation, load_knowledge, load_table,
                          region_verdicts, run_repetitions, synthetic, win_rate)


@pytest.fixture
def table(tmp_path):
    path = tmp_path / 'base.csv'
    synthetic(path, seed=42, per_class=20, scenario='weak')
    return load_table(path)


@pytest.fixture
def knowledge():
    return load_knowledge()


def test_knowledge_covers_the_fourteen_columns(knowledge):
    regions = knowledge['regions']
    assert len(regions) == 7
    columns = {c for region in regions for c in region['source_columns']}
    assert columns == set(FEATURES)
    assert all(len(region['source_columns']) == 2 for region in regions)
    pallidum = next(r for r in regions if r['id'] == 'pallidum')
    assert pallidum['mapping_status'] == 'unresolved'
    assert all(r['mapping_status'] != 'unresolved' for r in regions if r['id'] != 'pallidum')


def test_knowledge_exposes_systems_and_policy(knowledge):
    assert knowledge['schema_version'] == 2
    assert {'limbic', 'basal_ganglia', 'thalamic'} <= set(knowledge['functional_systems'])
    assert knowledge['literature_policy']


def test_leave_one_region_out_removes_both_columns(table, knowledge):
    rows = ablation(table['x'], table['y'], seed_base=42, repetitions=3, knowledge=knowledge)
    region_rows = [r for r in rows if r['kind'] == 'region']
    assert len(region_rows) == 7
    for row in region_rows:
        region = next(r for r in knowledge['regions'] if r['id'] == row['removed'])
        assert row['removed_columns'] == region['source_columns']
        assert row['features'] == len(FEATURES) - 2
        assert set(row['remaining']) == set(FEATURES) - set(region['source_columns'])
        assert row['threshold_applies'] is True


def test_leave_one_feature_out_removes_one_column(table, knowledge):
    rows = ablation(table['x'], table['y'], seed_base=42, repetitions=3, knowledge=knowledge)
    feature_rows = [r for r in rows if r['kind'] == 'feature']
    assert len(feature_rows) == 14
    assert {r['removed'] for r in feature_rows} == set(FEATURES)
    for row in feature_rows:
        assert row['removed_columns'] == [row['removed']]
        assert row['features'] == len(FEATURES) - 1
        assert row['threshold_applies'] is False
        assert row['meets_threshold'] is None


def test_ablation_rows_carry_config_and_summaries(table, knowledge):
    rows = ablation(table['x'], table['y'], seed_base=42, repetitions=3, knowledge=knowledge)
    assert len(rows) == 21
    for row in rows:
        assert row['config'] in (f"loro:{row['removed']}", f"lofo:{row['removed']}")
        assert row['repetitions'] == 3
        assert set(row['delta_summary']) == {'median', 'q1', 'q3', 'min', 'max', 'std'}
        assert set(row['macro_f1_summary']) == {'median', 'q1', 'q3', 'min', 'max', 'std'}
        assert 0.0 <= row['win_rate'] <= 1.0
        assert set(row['selection_frequency']) == set(row['remaining'])


def test_ablation_effect_is_descriptive(table, knowledge):
    full = run_repetitions(table['x'], table['y'], seed_base=42, repetitions=3)
    rows = ablation(table['x'], table['y'], seed_base=42, repetitions=3, knowledge=knowledge)
    full_median = sorted(r['tree']['macro_f1'] for r in full)[1]
    for row in rows:
        assert abs(row['effect_vs_full'] - (row['macro_f1_summary']['median'] - full_median)) < 1e-12


def test_ablation_is_reproducible(table, knowledge):
    first = ablation(table['x'], table['y'], seed_base=9, repetitions=2, knowledge=knowledge)
    second = ablation(table['x'], table['y'], seed_base=9, repetitions=2, knowledge=knowledge)
    assert first == second


def make_knowledge(status='verified'):
    return {'regions': [{'id': 'regiao_teste', 'source_columns': ['Lhippo', 'Rhippo'],
                         'mapping_status': status, 'canonical_name': 'Teste',
                         'functional_system': 'limbic'}]}


def full_results(deltas):
    return [{'delta_macro_f1': d} for d in deltas]


def region_rows(win_rates):
    return [{'kind': 'region', 'removed': 'outra', 'win_rate': w} for w in win_rates]


def test_region_is_stable_only_with_the_four_criteria():
    verdict = region_verdicts({'Lhippo': 0.9, 'Rhippo': 0.7},
                              full_results([0.05] * 10),
                              region_rows([0.9, 0.85]),
                              make_knowledge('verified'))['regiao_teste']
    assert verdict['status'] == 'stable'
    assert verdict['claim'] is True
    assert verdict['reasons'] == []


def test_region_with_one_column_is_partially_stable():
    verdict = region_verdicts({'Lhippo': 0.9, 'Rhippo': 0.4},
                              full_results([0.05] * 10),
                              region_rows([0.9]),
                              make_knowledge('verified'))['regiao_teste']
    assert verdict['status'] == 'partially_stable'
    assert verdict['claim'] is False
    assert any('apenas uma coluna' in reason for reason in verdict['reasons'])


def test_region_fails_when_baseline_win_rate_is_low():
    verdict = region_verdicts({'Lhippo': 0.9, 'Rhippo': 0.9},
                              full_results([0.05] * 4 + [0.0] * 6),
                              region_rows([0.9]),
                              make_knowledge('verified'))['regiao_teste']
    assert verdict['status'] == 'not_stable'
    assert verdict['criteria']['baseline_win_rate'] is False
    assert any('baseline' in reason for reason in verdict['reasons'])


def test_region_fails_when_an_ablation_breaks_the_signal():
    verdict = region_verdicts({'Lhippo': 0.9, 'Rhippo': 0.9},
                              full_results([0.05] * 10),
                              region_rows([0.9, 0.5]),
                              make_knowledge('verified'))['regiao_teste']
    assert verdict['status'] == 'not_stable'
    assert verdict['criteria']['leave_one_region_out'] is False


def test_unresolved_region_never_receives_a_claim():
    verdict = region_verdicts({'Lpal': 1.0, 'Rpal': 1.0},
                              full_results([0.05] * 10),
                              region_rows([1.0]),
                              make_knowledge('unresolved'))['regiao_teste']
    assert verdict['status'] == 'unresolved'
    assert verdict['claim'] is False
    assert any('unresolved' in reason for reason in verdict['reasons'])


def test_region_without_any_selected_column_is_not_stable():
    verdict = region_verdicts({'Lhippo': 0.2, 'Rhippo': 0.1},
                              full_results([0.05] * 10),
                              region_rows([0.9]),
                              make_knowledge('verified'))['regiao_teste']
    assert verdict['status'] == 'not_stable'
    assert verdict['criteria']['selection_frequency'] is False


def test_thresholds_are_the_spec_values():
    assert THRESHOLDS == {'selection_frequency': 0.60, 'win_rate': 0.80, 'delta_macro_f1': 0.02}
    assert win_rate(full_results([0.02] * 8 + [0.0] * 2)) == 0.8
