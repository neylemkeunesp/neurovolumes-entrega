"""Corte 2: 30 repetições, frequência de seleção e resumos de distribuição."""
import numpy as np
import pytest
from sklearn.tree import DecisionTreeClassifier

from neurovolumes import (DEPTHS, FEATURES, THRESHOLDS, load_table, make_baseline, make_model,
                          metric_summaries, rank_distribution, repetition, run_repetitions,
                          selection_frequency, split_features, split_indices, summarize, synthetic,
                          win_rate)


@pytest.fixture
def table(tmp_path):
    path = tmp_path / 'base.csv'
    synthetic(path, seed=42, per_class=20, scenario='weak')
    return load_table(path)


def test_repetition_reports_the_spec_keys(table):
    result = repetition(table['x'], table['y'], 42)
    assert result['seed'] == 42
    assert result['selected_max_depth'] in DEPTHS
    assert result['final_fit_n'] == result['partitions']['train']['n'] + \
        result['partitions']['validation']['n']
    assert sum(p['n'] for p in result['partitions'].values()) == table['n_rows']
    assert abs(result['delta_macro_f1'] -
               (result['tree']['macro_f1'] - result['baseline']['macro_f1'])) < 1e-12
    assert set(result['selected_features']) <= set(FEATURES)
    ranks = result['importance_rank']
    assert set(ranks) == set(FEATURES)
    assert all(1 <= value <= len(FEATURES) for value in ranks.values())
    strongest = max(result['feature_importance'],
                    key=lambda name: result['feature_importance'][name])
    assert ranks[strongest] == 1.0


def test_model_hyperparameters_match_the_spec():
    tree = make_model(3, 42)['tree']
    params = tree.get_params()
    assert params['min_samples_leaf'] == 3
    assert params['class_weight'] == 'balanced'
    assert params['criterion'] == 'gini'
    assert params['max_depth'] == 3


def test_baseline_ignores_the_features():
    """§9.2: o baseline é um preditor de chance — não usa os volumes."""
    x = np.array([[1., 2.], [3., 4.], [5., 6.], [7., 8.]])
    y = ['A', 'A', 'B', 'B']
    baseline = make_baseline(42).fit(x, y)
    assert list(baseline.predict(x)) == list(baseline.predict(np.zeros_like(x)))


def test_baseline_predicts_more_than_one_class():
    """O classificador majoritário responderia uma única classe."""
    x = np.zeros((30, 2))
    y = ['A'] * 10 + ['B'] * 10 + ['C'] * 10
    assert len(set(make_baseline(42).fit(x, y).predict(x))) > 1


def test_baseline_is_a_chance_level_predictor(table):
    result = repetition(table['x'], table['y'], 42)
    matrix = np.array(result['baseline']['confusion_matrix'])
    assert int((matrix.sum(axis=0) > 0).sum()) > 1


def test_baseline_uses_the_repetition_seed(table):
    first = repetition(table['x'], table['y'], 42)['baseline']
    second = repetition(table['x'], table['y'], 42)['baseline']
    assert first == second


def test_split_features_lists_only_split_nodes():
    x = np.array([[0., 5.], [1., 5.], [2., 5.], [10., 5.], [11., 5.], [12., 5.]])
    y = ['A', 'A', 'A', 'B', 'B', 'B']
    tree = DecisionTreeClassifier(max_depth=2, random_state=0).fit(x, y)
    assert split_features(tree, ['primeira', 'segunda']) == ['primeira']
    pure = DecisionTreeClassifier(random_state=0).fit(x, ['A'] * 6)
    assert split_features(pure, ['primeira', 'segunda']) == []


def test_selected_features_come_from_the_final_tree(table):
    result = repetition(table['x'], table['y'], 42)
    train, validation, _ = split_indices(table['y'], 42)
    final = np.concatenate([train, validation])
    model = make_model(result['selected_max_depth'], 42).fit(table['x'][final], table['y'][final])
    assert result['selected_features'] == split_features(model['tree'], FEATURES)


def test_repetitions_use_seed_base_plus_r(table):
    results = run_repetitions(table['x'], table['y'], seed_base=100, repetitions=5)
    assert [r['seed'] for r in results] == [100, 101, 102, 103, 104]


def test_thirty_repetitions_by_default(table):
    results = run_repetitions(table['x'], table['y'])
    assert len(results) == 30
    assert [r['seed'] for r in results] == list(range(42, 72))


def test_partitions_are_disjoint_in_every_repetition(table):
    for result in run_repetitions(table['x'], table['y'], seed_base=42, repetitions=6):
        train, validation, test = split_indices(table['y'], result['seed'])
        sets = [set(train), set(validation), set(test)]
        assert len(set.union(*sets)) == table['n_rows']
        assert not (sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2])
        assert [result['partitions'][k]['n'] for k in ('train', 'validation', 'test')] == \
            [len(train), len(validation), len(test)]


def test_repetitions_are_reproducible(table):
    a = run_repetitions(table['x'], table['y'], seed_base=7, repetitions=4)
    b = run_repetitions(table['x'], table['y'], seed_base=7, repetitions=4)
    assert a == b


def test_different_seeds_use_different_partitions(table):
    first, second = split_indices(table['y'], 42), split_indices(table['y'], 43)
    assert [set(p) for p in first] != [set(p) for p in second]


def test_selection_frequency_counts_final_tree_splits():
    results = [{'selected_features': ['Lhippo']},
               {'selected_features': ['Lhippo', 'Lcaud']},
               {'selected_features': []}]
    frequency, counts = selection_frequency(results, ['Lhippo', 'Lcaud', 'Lput'])
    assert frequency == {'Lhippo': 2 / 3, 'Lcaud': 1 / 3, 'Lput': 0.0}
    assert counts == {'Lhippo': 2, 'Lcaud': 1, 'Lput': 0}


def test_summarize_reports_the_distribution():
    stats = summarize([1, 2, 3, 4, 5])
    assert stats['median'] == 3
    assert stats['q1'] == 2
    assert stats['q3'] == 4
    assert stats['min'] == 1
    assert stats['max'] == 5
    assert abs(stats['std'] - 1.5811388300841898) < 1e-12


def test_win_rate_applies_the_delta_threshold():
    results = [{'delta_macro_f1': d} for d in (0.02, 0.019, 0.05, 0.0, -0.3)]
    assert win_rate(results) == 2 / 5
    assert THRESHOLDS['delta_macro_f1'] == 0.02
    assert THRESHOLDS['win_rate'] == 0.80
    assert THRESHOLDS['selection_frequency'] == 0.60


def test_rank_distribution_reports_variability_not_the_mean():
    results = [{'importance_rank': {'a': 1.0, 'b': 2.0, 'c': 3.0}},
               {'importance_rank': {'a': 3.0, 'b': 2.0, 'c': 1.0}}]
    ranks = rank_distribution(results, ['a', 'b', 'c'])
    assert set(ranks['a']) == {'median', 'q1', 'q3', 'min', 'max', 'std'}
    assert 'mean' not in ranks['a']
    assert ranks['a']['min'] == 1.0 and ranks['a']['max'] == 3.0


def test_metric_summaries_cover_model_baseline_and_delta(table):
    results = run_repetitions(table['x'], table['y'], seed_base=42, repetitions=5)
    summaries = metric_summaries(results)
    assert set(summaries) == {'tree', 'baseline', 'delta_macro_f1'}
    assert set(summaries['tree']) == {'macro_f1', 'balanced_accuracy', 'accuracy'}
    assert summaries['tree']['macro_f1']['min'] <= summaries['tree']['macro_f1']['median'] <= \
        summaries['tree']['macro_f1']['max']


def test_imputer_learns_train_statistics_only():
    x = np.array([[1., 10.], [3., 30.], [5., 50.], [7., 70.], [9., 90.], [11., 110.]])
    x[4, 0] = np.nan
    x[5, 1] = np.nan
    y = ['A', 'A', 'A', 'B', 'B', 'B']
    model = make_model(2, 42).fit(x[:4], y[:4])
    assert np.array_equal(model['imputer'].statistics_, [4., 40.])
    model.predict(x[4:])
    assert np.array_equal(model['imputer'].statistics_, [4., 40.])


def test_repetition_rejects_column_without_train_observations(tmp_path):
    path = tmp_path / 'vazio.csv'
    synthetic(path, seed=42, per_class=20, scenario='weak')
    table = load_table(path)
    table['x'][:, 0] = np.nan
    with pytest.raises(ValueError, match='sem valores observados'):
        repetition(table['x'], table['y'], 42)
