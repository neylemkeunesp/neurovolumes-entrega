import csv
import json
import numpy as np
import pytest
from neurovolumes import (COLUMNS, FEATURES, DIAGNOSES, load_data, make_model, run,
                          split_indices, synthetic)


@pytest.fixture
def dataset(tmp_path):
    path = tmp_path / 'synthetic.csv'
    synthetic(path, per_class=20)
    return path


def rewrite(path, transform):
    with path.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.reader(stream))
    transform(rows)
    with path.open('w', encoding='utf-8', newline='') as stream:
        csv.writer(stream).writerows(rows)


def test_disjoint_stratified_partitions(dataset):
    x, y, ids = load_data(dataset)
    parts = split_indices(y, 42)
    sets = [set(p) for p in parts]
    assert len(set.union(*sets)) == len(ids)
    assert not (sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2])
    assert all(set(y[p]) == set(y) for p in parts)
    assert x.shape == (100, len(FEATURES))


@pytest.mark.parametrize('value', ['-1', '0', 'inf', 'nan', 'texto'])
def test_invalid_volume(dataset, value):
    rewrite(dataset, lambda rows: rows[1].__setitem__(2, value))
    with pytest.raises(ValueError, match='Linha 2'):
        load_data(dataset)


def test_duplicate_subject(dataset):
    rewrite(dataset, lambda rows: rows[2].__setitem__(0, rows[1][0]))
    with pytest.raises(ValueError, match='Participante repetido'):
        load_data(dataset)


def test_extra_column_rejected(dataset):
    rewrite(dataset, lambda rows: [row.append('extra') for row in rows])
    with pytest.raises(ValueError, match='Colunas'):
        load_data(dataset)


def test_missing_imputation_uses_training_only():
    x = np.array([[1., 2.], [3., 4.], [5., 6.], [7., 8.], [9., 10.], [11., 12.]])
    model = make_model(2, 42).fit(x, ['A', 'A', 'A', 'B', 'B', 'B'])
    before = model['imputer'].statistics_.copy()
    model.predict([[float('nan'), 1000000.]])
    assert np.array_equal(before, [6., 7.])
    assert np.array_equal(model['imputer'].statistics_, before)


def test_full_run_reproducible(dataset, tmp_path):
    a = run(dataset, tmp_path / 'a', 'synthetic', repetitions=3)
    b = run(dataset, tmp_path / 'b', 'synthetic', repetitions=3)
    assert a == b
    raw = a['configs']['raw']
    assert len(raw['results']) == 3
    assert sum(map(sum, raw['results'][0]['tree']['confusion_matrix'])) == \
        raw['results'][0]['partitions']['test']['n']
    assert set(a['features']) == set(FEATURES)
    assert not set(a['features']) & {'ID_ESNA', 'Diagnosis_Main', 'Age', 'ICV'}
    assert 0 <= raw['summaries']['tree']['macro_f1']['median'] <= 1
    manifest = json.loads((tmp_path / 'a' / 'manifest.yaml').read_text(encoding='utf-8'))
    assert manifest['data_kind'] == 'synthetic'
    assert len(manifest['input_sha256']) == 64
    assert 'DADOS SINTÉTICOS' in (tmp_path / 'a' / 'report.html').read_text(encoding='utf-8')
    with pytest.raises(ValueError, match='já existe'):
        run(dataset, tmp_path / 'a', 'synthetic', repetitions=3)


def test_empty_feature_rejected(dataset, tmp_path):
    rewrite(dataset, lambda rows: [row.__setitem__(2, '') for row in rows[1:]])
    with pytest.raises(ValueError, match='sem valores observados'):
        run(dataset, tmp_path / 'out', 'synthetic', repetitions=3)


def test_missing_values_allowed(dataset, tmp_path):
    rewrite(dataset, lambda rows: rows[1].__setitem__(2, ''))
    result = run(dataset, tmp_path / 'out', 'synthetic', repetitions=3)
    assert result['missing_values']['Laccumb'] == 1


def test_insufficient_class(tmp_path):
    path = tmp_path / 'small.csv'
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(COLUMNS)
        writer.writerow(['SYN-one'] + [1] * 20 + ['Control'])
    with pytest.raises(ValueError, match='duas classes'):
        load_data(path)


def test_schema_and_categories(dataset):
    with dataset.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == COLUMNS
        assert len(COLUMNS) == 22
        rows = list(reader)
    assert {r['Diagnosis_Main'] for r in rows} == set(DIAGNOSES)
    assert all(r['ID_ESNA'].startswith('SYN-') for r in rows)


def test_reject_real_mode(dataset, tmp_path):
    with pytest.raises(ValueError, match='somente dados sintéticos'):
        run(dataset, tmp_path / 'out', 'real')


def test_reject_non_synthetic_id(dataset):
    rewrite(dataset, lambda rows: rows[1].__setitem__(0, 'REAL-EXAMPLE'))
    with pytest.raises(ValueError, match='IDs sintéticos'):
        load_data(dataset)


def test_generator_deterministic_and_independent(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    synthetic('a.csv', seed=17, per_class=10)
    synthetic('b.csv', seed=17, per_class=10)
    assert (tmp_path / 'a.csv').read_bytes() == (tmp_path / 'b.csv').read_bytes()
