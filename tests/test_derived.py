"""Corte 4: variáveis derivadas de §6, como configurações secundárias."""
import numpy as np
import pytest

from neurovolumes import (FEATURES, asymmetry_record, asymmetry_transform, bilateral_correlation,
                          derived_configs, icv_transform, load_knowledge, load_table,
                          repetition, run_configs, synthetic, systems_transform)


@pytest.fixture
def table(tmp_path):
    path = tmp_path / 'base.csv'
    synthetic(path, seed=42, per_class=20, scenario='weak')
    return load_table(path)


@pytest.fixture
def knowledge():
    return load_knowledge()


def parts(train, validation, test, rows=(0, 1, 2)):
    return {'train': (np.asarray(train, float), np.array([rows[0]])),
            'validation': (np.asarray(validation, float), np.array([rows[1]])),
            'test': (np.asarray(test, float), np.array([rows[2]]))}


def test_icv_transform_scales_by_the_row_icv():
    icv = np.array([1000., 2000., 4000.])
    out = icv_transform(icv)(parts([[100., 200.]], [[100., 200.]], [[100., 200.]]))
    assert np.allclose(out['train'][0], [[100., 200.]])
    assert np.allclose(out['validation'][0], [[50., 100.]])
    assert np.allclose(out['test'][0], [[25., 50.]])
    assert np.array_equal(out['test'][1], [2])


def test_asymmetry_transform_matches_the_formula():
    transform = asymmetry_transform([(0, 1, 'regiao')])
    out = transform(parts([[10., 20.]], [[10., 20.]], [[10., 20.]]))
    assert np.allclose(out['train'][0], [[(20 - 10) / 15]])
    assert np.allclose(out['validation'][0], [[(20 - 10) / 15]])


def test_asymmetry_transform_propagates_missing_values():
    transform = asymmetry_transform([(0, 1, 'regiao')])
    out = transform(parts([[np.nan, 20.]], [[10., 20.]], [[10., 20.]]))
    assert np.isnan(out['train'][0][0, 0])


def test_systems_use_train_statistics_only():
    transform = systems_transform([('sistema', [0, 1])])
    train = [[0., 0.], [2., 2.]]          # média 1, desvio populacional 1
    out = transform({'train': (np.array(train), np.array([0, 1])),
                     'validation': (np.array(train), np.array([0, 1])),
                     'test': (np.array([[5., 5.]]), np.array([2]))})
    # colunas idênticas no treino: z = -1 e +1, e a média do sistema é o próprio z
    assert np.allclose(out['train'][0], [[-1.], [1.]])
    # (5 - 1) / 1 = 4: só vale se as estatísticas vierem do treino
    assert np.allclose(out['test'][0], [[4.]])


def test_systems_average_the_region_zscores():
    transform = systems_transform([('sistema', [0, 1])])
    train = [[0., 4.], [2., 2.], [4., 0.]]   # média 2, desvio 1.633 em cada coluna
    out = transform({'train': (np.array(train), np.array([0, 1, 2])),
                     'validation': (np.array(train), np.array([0, 1, 2])),
                     'test': (np.array(train), np.array([0, 1, 2]))})
    assert np.allclose(out['train'][0], [[0.], [0.], [0.]])


def test_derived_configs_are_the_spec_set(table, knowledge):
    configs = derived_configs(table, knowledge)
    assert [c['name'] for c in configs] == ['raw', 'icv_norm', 'asymmetry', 'systems']
    by_name = {c['name']: c for c in configs}
    assert by_name['raw']['names'] == list(FEATURES)
    assert by_name['raw']['transform'] is None
    assert by_name['raw']['enters_thresholds'] is True
    assert by_name['icv_norm']['names'] == list(FEATURES)
    assert by_name['icv_norm']['enters_thresholds'] is False
    assert by_name['asymmetry']['names'] == [f'asym_{r["id"]}' for r in knowledge['regions']]
    assert by_name['systems']['names'] == ['limbic', 'basal_ganglia', 'thalamic']
    assert all(c['enters_thresholds'] is False for c in configs if c['name'] != 'raw')


def test_systems_exclude_unresolved_regions(table, knowledge):
    configs = {c['name']: c for c in derived_configs(table, knowledge)}
    columns = configs['systems']['system_columns']
    assert 'Lpal' not in columns['basal_ganglia']
    assert 'Rpal' not in columns['basal_ganglia']
    assert columns['basal_ganglia'] == ['Laccumb', 'Raccumb', 'Lcaud', 'Rcaud', 'Lput', 'Rput']
    assert columns['limbic'] == ['Lamyg', 'Ramyg', 'Lhippo', 'Rhippo']
    assert columns['thalamic'] == ['Lthal', 'Rthal']


def test_run_configs_runs_every_configuration(table, knowledge):
    results = run_configs(table, knowledge, seed_base=42, repetitions=3)
    assert set(results) == {'raw', 'icv_norm', 'asymmetry', 'systems'}
    for name, entry in results.items():
        assert len(entry['results']) == 3
        assert entry['enters_thresholds'] is (name == 'raw')
        assert set(entry['frequency']) == set(entry['names'])


def test_secondary_config_never_enters_the_thresholds(table, knowledge):
    results = run_configs(table, knowledge, seed_base=42, repetitions=3)
    assert results['icv_norm']['enters_thresholds'] is False
    assert results['raw']['enters_thresholds'] is True


def test_repetition_applies_the_transform(table, knowledge):
    calls = []

    def transform(parts_):
        calls.append(sorted(parts_))
        return parts_

    repetition(table['x'], table['y'], 42, FEATURES, transform)
    assert calls == [['test', 'train', 'validation']]


def test_asymmetry_record_keeps_sign_and_absolute_value(table, knowledge):
    record = asymmetry_record(table, knowledge, seed_base=42, repetitions=3)
    assert set(record) == {r['id'] for r in knowledge['regions']}
    for entry in record.values():
        assert set(entry) == {'signed', 'absolute'}
        assert set(entry['signed']) == {'median', 'q1', 'q3', 'min', 'max', 'std'}
        assert entry['absolute']['min'] >= 0
        assert entry['absolute']['median'] >= 0


def test_bilateral_correlation_is_a_descriptive_indicator(table, knowledge):
    record = bilateral_correlation(table, knowledge, seed_base=42, repetitions=3)
    assert set(record) == {r['id'] for r in knowledge['regions']}
    for values in record.values():
        assert -1.0 <= values['median'] <= 1.0
        assert set(values) == {'median', 'q1', 'q3', 'min', 'max', 'std'}
    # não é preditor: nenhuma configuração usa correlação como variável
    names = [n for config in derived_configs(table, knowledge) for n in config['names']]
    assert not any('corr' in name for name in names)
