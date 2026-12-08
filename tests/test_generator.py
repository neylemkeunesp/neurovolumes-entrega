"""Corte 1: contrato de dados — gerar um cenário e carregá-lo com ICV e demografia."""
import csv
import json
import re

import numpy as np
import pytest

from neurovolumes import (COLUMNS, DEMOGRAPHICS, DIAGNOSES, FEATURES, SCENARIOS,
                          load_data, load_table, synthetic)

VOLUME_BASES = {'Laccumb': 600, 'Lamyg': 1500, 'Lcaud': 3500, 'Lhippo': 4000,
                'Lpal': 1800, 'Lput': 5000, 'Lthal': 7000, 'Ramyg': 1500,
                'Raccumb': 600, 'Rcaud': 3500, 'Rhippo': 4000, 'Rpal': 1800,
                'Rput': 5000, 'Rthal': 7000}


def read_rows(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def sidecar(path):
    return json.loads(path.with_name(path.name + '.meta.json').read_text(encoding='utf-8'))


def test_ids_are_opaque_and_rows_are_shuffled(tmp_path):
    path = tmp_path / 'weak.csv'
    synthetic(path, seed=7, per_class=20, scenario='weak')
    rows = read_rows(path)
    ids = [r['ID_ESNA'] for r in rows]
    labels = [r['Diagnosis_Main'] for r in rows]
    assert len(ids) == 100
    assert len(set(ids)) == 100
    assert all(re.fullmatch(r'SYN-[0-9a-f]{8}', i) for i in ids)
    # os IDs não são atribuídos na ordem de geração
    assert ids != sorted(ids)
    # a ordem das linhas não pode codificar a classe: as primeiras 20 linhas não são uma classe só
    assert len(set(labels[:20])) > 1
    for label in DIAGNOSES:
        positions = [i for i, y in enumerate(labels) if y == label]
        assert positions != list(range(positions[0], positions[0] + len(positions)))
    # ordenar por ID também não pode separar as classes em blocos
    ordered = [label for _, label in sorted(zip(ids, labels))]
    for label in DIAGNOSES:
        positions = [i for i, y in enumerate(ordered) if y == label]
        assert positions != list(range(positions[0], positions[0] + len(positions)))
    # o valor numérico do token não carrega a classe
    values = {label: np.mean([int(i[4:], 16) for i, y in zip(ids, labels) if y == label])
              for label in DIAGNOSES}
    assert (max(values.values()) - min(values.values())) / 2 ** 32 < 0.25


def test_null_scenario_plants_nothing(tmp_path):
    path = tmp_path / 'null.csv'
    synthetic(path, seed=3, per_class=20, scenario='null')
    meta = sidecar(path)
    assert meta['scenario'] == 'null'
    assert meta['planted_effects'] == []
    assert 'não são achados clínicos' in meta['disclaimer']


def test_weak_scenario_effects_are_recorded_and_present_in_data(tmp_path):
    path = tmp_path / 'weak.csv'
    synthetic(path, seed=11, per_class=400, scenario='weak')
    meta = sidecar(path)
    assert meta['scenario'] == 'weak'
    assert meta['planted_effects'], 'o cenário fraco precisa registrar efeitos plantados'
    for effect in meta['planted_effects']:
        assert {'region', 'columns', 'class', 'relative_effect', 'mechanism'} <= set(effect)
        assert set(effect['columns']) <= set(FEATURES)
        assert effect['class'] in DIAGNOSES
        assert abs(effect['relative_effect']) <= 0.15
    rows = read_rows(path)
    # o efeito registrado aparece nos dados: a classe plantada difere do controle na direção certa
    planted = [e for e in meta['planted_effects'] if e['columns'] == ['Lhippo', 'Rhippo']]
    assert planted, 'esperado efeito plantado no hipocampo'
    for effect in planted:
        target = np.mean([float(r[effect['columns'][0]]) for r in rows
                          if r['Diagnosis_Main'] == effect['class']])
        control = np.mean([float(r[effect['columns'][0]]) for r in rows
                           if r['Diagnosis_Main'] == 'Control'])
        observed = (target - control) / control
        assert abs(observed - effect['relative_effect']) < 0.03


def test_confounded_scenario_confounds_age_and_icv(tmp_path):
    path = tmp_path / 'conf.csv'
    synthetic(path, seed=5, per_class=60, scenario='confounded')
    meta = sidecar(path)
    mechanisms = {e['mechanism'] for e in meta['planted_effects']}
    assert 'age' in mechanisms
    assert 'icv' in mechanisms
    rows = read_rows(path)
    ages = {label: np.mean([float(r['Age']) for r in rows if r['Diagnosis_Main'] == label])
            for label in DIAGNOSES}
    icvs = {label: np.mean([float(r['ICV']) for r in rows if r['Diagnosis_Main'] == label])
            for label in DIAGNOSES}
    assert max(ages.values()) - min(ages.values()) > 3, 'idade precisa diferir entre classes'
    assert max(icvs.values()) - min(icvs.values()) > 1000, 'ICV precisa diferir entre classes'


def test_missingness_rates_and_mcar(tmp_path):
    path = tmp_path / 'missing.csv'
    synthetic(path, seed=13, per_class=20, scenario='weak', missing_vol=0.05, missing_demo=0.03)
    rows = read_rows(path)
    vol_cells = [r[c] for r in rows for c in FEATURES]
    demo_cells = [r[c] for r in rows for c in DEMOGRAPHICS]
    vol_missing = sum(v == '' for v in vol_cells)
    demo_missing = sum(v == '' for v in demo_cells)
    assert 0.02 <= vol_missing / len(vol_cells) <= 0.09
    assert 0.0 <= demo_missing / len(demo_cells) <= 0.08
    # MCAR: a ausência não pode se concentrar em uma classe
    for label in DIAGNOSES:
        cells = [r[c] for r in rows if r['Diagnosis_Main'] == label for c in FEATURES]
        assert sum(v == '' for v in cells) / len(cells) <= 0.12
    # ID, diagnóstico e ICV nunca ficam ausentes
    assert all(r['ID_ESNA'] and r['Diagnosis_Main'] and r['ICV'] for r in rows)
    meta = sidecar(path)
    assert meta['missing_vol'] == 0.05
    assert meta['missing_demo'] == 0.03


def test_no_missingness_when_disabled(tmp_path):
    path = tmp_path / 'clean.csv'
    synthetic(path, seed=13, per_class=20, scenario='weak', missing_vol=0, missing_demo=0)
    rows = read_rows(path)
    assert all(r[c] != '' for r in rows for c in FEATURES + DEMOGRAPHICS)


def test_generate_refuses_existing_file_and_force_overwrites(tmp_path):
    path = tmp_path / 'twice.csv'
    synthetic(path, seed=2, per_class=20, scenario='weak')
    first = path.read_bytes()
    with pytest.raises(ValueError, match='já existe'):
        synthetic(path, seed=2, per_class=20, scenario='weak')
    synthetic(path, seed=2, per_class=20, scenario='weak', force=True)
    assert path.read_bytes() == first


def test_generator_is_deterministic_per_scenario(tmp_path):
    for scenario in SCENARIOS:
        a, b = tmp_path / f'{scenario}-a.csv', tmp_path / f'{scenario}-b.csv'
        synthetic(a, seed=17, per_class=20, scenario=scenario, missing_vol=0.05, missing_demo=0.03)
        synthetic(b, seed=17, per_class=20, scenario=scenario, missing_vol=0.05, missing_demo=0.03)
        assert a.read_bytes() == b.read_bytes()


def test_unknown_scenario_rejected(tmp_path):
    with pytest.raises(ValueError, match='(?i)cenário'):
        synthetic(tmp_path / 'x.csv', scenario='inventado')


def test_load_table_exposes_icv_demographics_and_missing(tmp_path):
    path = tmp_path / 'table.csv'
    synthetic(path, seed=21, per_class=20, scenario='weak', missing_vol=0.05, missing_demo=0.03)
    table = load_table(path)
    assert table['x'].shape == (100, len(FEATURES))
    assert table['icv'].shape == (100,)
    assert set(table['demographics']) == set(DEMOGRAPHICS)
    assert all(table['demographics'][c].shape == (100,) for c in DEMOGRAPHICS)
    assert len(table['ids']) == 100
    assert set(table['y']) == set(DIAGNOSES)
    assert table['missing']['Laccumb'] == int(np.isnan(table['x'][:, 0]).sum())
    assert sum(table['missing'].values()) == sum(int(np.isnan(table['x']).sum()) for _ in [0]) + \
        sum(int(np.isnan(table['demographics'][c]).sum()) for c in DEMOGRAPHICS)


def test_load_data_stays_backward_compatible(tmp_path):
    path = tmp_path / 'compat.csv'
    synthetic(path, seed=21, per_class=20, scenario='weak')
    x, y, ids = load_data(path)
    table = load_table(path)
    assert x.shape == (100, len(FEATURES))
    assert list(y) == list(table['y'])
    assert ids == table['ids']


@pytest.mark.parametrize('value', ['0', '-1', 'inf', 'texto'])
def test_invalid_icv_rejected(tmp_path, value):
    path = tmp_path / 'icv.csv'
    synthetic(path, seed=21, per_class=20, scenario='weak')
    rows = list(csv.reader(path.open(encoding='utf-8', newline='')))
    rows[1][COLUMNS.index('ICV')] = value
    with path.open('w', encoding='utf-8', newline='') as stream:
        csv.writer(stream).writerows(rows)
    with pytest.raises(ValueError, match='ICV'):
        load_table(path)


def test_empty_demographic_cell_is_accepted(tmp_path):
    path = tmp_path / 'demo.csv'
    synthetic(path, seed=21, per_class=20, scenario='weak')
    rows = list(csv.reader(path.open(encoding='utf-8', newline='')))
    rows[1][COLUMNS.index('Age')] = ''
    with path.open('w', encoding='utf-8', newline='') as stream:
        csv.writer(stream).writerows(rows)
    table = load_table(path)
    assert np.isnan(table['demographics']['Age'][0])
    assert table['missing']['Age'] == 1


def test_hemisphere_bases_are_mirrored(tmp_path):
    path = tmp_path / 'mirror.csv'
    synthetic(path, seed=4, per_class=200, scenario='null')
    rows = read_rows(path)
    for left, right in [('Laccumb', 'Raccumb'), ('Lamyg', 'Ramyg'), ('Lcaud', 'Rcaud'),
                        ('Lhippo', 'Rhippo'), ('Lpal', 'Rpal'), ('Lput', 'Rput'),
                        ('Lthal', 'Rthal')]:
        left_mean = np.mean([float(r[left]) for r in rows])
        right_mean = np.mean([float(r[right]) for r in rows])
        assert abs(left_mean - right_mean) / left_mean < 0.05
        assert abs(left_mean - VOLUME_BASES[left]) / VOLUME_BASES[left] < 0.15
