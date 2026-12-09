"""Corte 5: artefatos de §10.4, relatório de §11 e CLI de §14."""
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

from neurovolumes import (COLUMNS, DIAGNOSES, FEATURES, PERMUTATION_SEED_OFFSET, SCENARIOS,
                          load_knowledge, run, synthetic)

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def base(tmp_path):
    path = tmp_path / 'base.csv'
    synthetic(path, seed=42, per_class=20, scenario='weak')
    return path


@pytest.fixture
def small_run(base, tmp_path):
    return run(base, tmp_path / 'out', 'synthetic', seed=42, repetitions=3, permutations=2)


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def test_run_writes_the_six_artifacts(base, tmp_path):
    out = tmp_path / 'out'
    run(base, out, 'synthetic', seed=42, repetitions=3, permutations=2)
    for name in ('report.html', 'metrics.json', 'stability.csv', 'ablation.csv',
                 'confusion_matrix.csv', 'manifest.yaml'):
        assert (out / name).exists(), name


def test_manifest_has_every_required_field(small_run, tmp_path):
    manifest = json.loads((tmp_path / 'out' / 'manifest.yaml').read_text(encoding='utf-8'))
    required = {'spec_version', 'scenario', 'planted_effects', 'data_kind', 'seed_base',
                'repetitions', 'seeds', 'thresholds', 'schema', 'diagnostic_categories',
                'partitions', 'parameters', 'input_sha256', 'python', 'versions', 'timestamp'}
    assert required <= set(manifest)
    assert manifest['scenario'] == 'weak'
    assert manifest['data_kind'] == 'synthetic'
    assert manifest['repetitions'] == 3
    assert manifest['seeds'] == [42, 43, 44]
    assert manifest['thresholds'] == {'selection_frequency': 0.60, 'win_rate': 0.80,
                                      'delta_macro_f1': 0.02}
    assert manifest['schema'] == COLUMNS
    assert manifest['diagnostic_categories'] == DIAGNOSES
    assert len(manifest['input_sha256']) == 64
    assert manifest['planted_effects'], 'a verdade do simulador precisa estar no manifesto'
    assert manifest['timestamp']


def test_stability_csv_has_config_and_verdict(small_run, tmp_path):
    rows = read_csv(tmp_path / 'out' / 'stability.csv')
    assert 'config' in rows[0]
    raw = [r for r in rows if r['config'] == 'raw']
    assert len(raw) == len(FEATURES)
    assert {r['feature'] for r in raw} == set(FEATURES)
    for row in raw:
        assert row['region']
        assert row['mapping_status']
        assert 0.0 <= float(row['selection_frequency']) <= 1.0
        assert row['verdict'] in {'stable', 'partially_stable', 'not_stable', 'unresolved'}
        assert row['enters_thresholds'] == 'True'
    others = {r['config'] for r in rows} - {'raw'}
    assert others == {'icv_norm', 'asymmetry', 'systems'}
    for row in rows:
        if row['config'] != 'raw':
            assert row['enters_thresholds'] == 'False'
            assert row['verdict'] == ''


def test_unresolved_region_never_claims_stability(small_run, tmp_path):
    rows = read_csv(tmp_path / 'out' / 'stability.csv')
    pallidum = [r for r in rows if r['config'] == 'raw' and r['feature'] in {'Lpal', 'Rpal'}]
    assert pallidum
    for row in pallidum:
        assert row['mapping_status'] == 'unresolved'
        assert row['verdict'] == 'unresolved'
        assert row['claim'] == 'False'


def test_ablation_csv_has_config_and_threshold_columns(small_run, tmp_path):
    rows = read_csv(tmp_path / 'out' / 'ablation.csv')
    assert len(rows) == 21
    assert 'config' in rows[0]
    assert {r['kind'] for r in rows} == {'region', 'feature'}
    for row in rows:
        assert row['config'].startswith(('loro:', 'lofo:'))
        assert 0.0 <= float(row['win_rate']) <= 1.0
        if row['kind'] == 'region':
            assert row['threshold_applies'] == 'True'
            assert row['meets_threshold'] in {'True', 'False'}
        else:
            assert row['threshold_applies'] == 'False'
            assert row['meets_threshold'] == ''


def test_confusion_matrix_csv_totals_the_test_predictions(small_run, tmp_path):
    rows = read_csv(tmp_path / 'out' / 'confusion_matrix.csv')
    classes = sorted(DIAGNOSES)
    assert [r['observed'] for r in rows] == classes
    total = sum(int(r[c]) for r in rows for c in classes)
    expected = sum(r['partitions']['test']['n'] for r in small_run['configs']['raw']['results'])
    assert total == expected
    assert all(r['config'] == 'raw' for r in rows)


def test_report_separates_the_four_layers(small_run, tmp_path):
    html = (tmp_path / 'out' / 'report.html').read_text(encoding='utf-8')
    for layer in ('Verdade do simulador', 'Observação computacional',
                  'Contexto da literatura', 'Conclusão permitida'):
        assert layer in html, layer
    assert 'DADOS SINTÉTICOS' in html
    assert 'Não utilizar para decisões clínicas individuais' in html


def test_report_has_a_card_for_every_region(small_run, tmp_path):
    html = (tmp_path / 'out' / 'report.html').read_text(encoding='utf-8')
    for region in load_knowledge()['regions']:
        assert region['canonical_name'] in html
        assert region['mapping_status'] in html
        assert region['functional_system'] in html
    assert 'unresolved' in html


def test_report_shows_metrics_stability_and_ablation(small_run, tmp_path):
    html = (tmp_path / 'out' / 'report.html').read_text(encoding='utf-8')
    for term in ('macro-F1', 'baseline', 'estabilidade', 'ablação', 'leave-one-region-out'):
        assert term.lower() in html.lower(), term


def test_run_refuses_existing_output_and_force_replaces(base, tmp_path):
    out = tmp_path / 'out'
    run(base, out, 'synthetic', seed=42, repetitions=2, permutations=2)
    with pytest.raises(ValueError, match='já existe'):
        run(base, out, 'synthetic', seed=42, repetitions=2, permutations=2)
    run(base, out, 'synthetic', seed=42, repetitions=2, permutations=2, force=True)
    assert (out / 'metrics.json').exists()


def test_run_rejects_unknown_scenario(base, tmp_path):
    with pytest.raises(ValueError, match='(?i)cenário'):
        run(base, tmp_path / 'out', 'synthetic', scenario='inventado', repetitions=2)


def test_run_requires_a_scenario_without_sidecar(base, tmp_path):
    orphan = tmp_path / 'sem_meta.csv'
    orphan.write_bytes(base.read_bytes())
    with pytest.raises(ValueError, match='(?i)cenário'):
        run(orphan, tmp_path / 'out', 'synthetic', repetitions=2)


def test_run_rejects_scenario_mismatch(base, tmp_path):
    with pytest.raises(ValueError, match='diverge'):
        run(base, tmp_path / 'out', 'synthetic', scenario='null', repetitions=2)


def test_run_is_reproducible(base, tmp_path):
    first = run(base, tmp_path / 'a', 'synthetic', seed=42, repetitions=3, permutations=2)
    second = run(base, tmp_path / 'b', 'synthetic', seed=42, repetitions=3, permutations=2)
    assert first == second
    assert (tmp_path / 'a' / 'metrics.json').read_text(encoding='utf-8') == \
        (tmp_path / 'b' / 'metrics.json').read_text(encoding='utf-8')


def test_metrics_json_is_written_and_complete(small_run, tmp_path):
    metrics = json.loads((tmp_path / 'out' / 'metrics.json').read_text(encoding='utf-8'))
    assert metrics['scenario'] == 'weak'
    assert metrics['repetitions'] == 3
    assert set(metrics['configs']) == {'raw', 'icv_norm', 'asymmetry', 'systems'}
    assert len(metrics['ablation']) == 21
    assert set(metrics['region_verdicts']) == {r['id'] for r in load_knowledge()['regions']}
    assert set(metrics['asymmetry']) == set(metrics['bilateral_correlation'])


def test_metrics_record_the_permutation_null(small_run, tmp_path):
    metrics = json.loads((tmp_path / 'out' / 'metrics.json').read_text(encoding='utf-8'))
    null = metrics['permutation_null']
    assert null['permutations'] == 2
    assert null['seed'] == 42 + PERMUTATION_SEED_OFFSET
    assert set(null['features']) == set(FEATURES)
    for name, entry in null['features'].items():
        assert entry['observed'] == metrics['configs']['raw']['frequency'][name]
        assert entry['exceeds_null'] == (entry['observed'] > entry['null_max'])
        assert len(entry['null_values']) == 2


def test_stability_csv_reports_the_null_only_for_raw(small_run, tmp_path):
    rows = read_csv(tmp_path / 'out' / 'stability.csv')
    raw = {row['feature']: row for row in rows if row['config'] == 'raw'}
    for feature in FEATURES:
        assert raw[feature]['null_max'] != ''
        assert raw[feature]['exceeds_null'] in {'True', 'False'}
    for row in rows:
        if row['config'] != 'raw':
            assert row['null_max'] == ''
            assert row['exceeds_null'] == ''


def test_manifest_records_the_permutation_parameters(small_run, tmp_path):
    manifest = json.loads((tmp_path / 'out' / 'manifest.yaml').read_text(encoding='utf-8'))
    parameters = manifest['parameters']
    assert parameters['permutations'] == 2
    assert parameters['permutation_seed'] == 42 + PERMUTATION_SEED_OFFSET
    assert 'permutação' in parameters['permutation_rule']


def test_report_shows_the_null_comparison(small_run, tmp_path):
    html = (tmp_path / 'out' / 'report.html').read_text(encoding='utf-8')
    assert 'Nulo (máx)' in html
    assert 'Acima do nulo' in html
    for feature in FEATURES:
        assert feature in html


def test_run_without_permutations_has_no_null(base, tmp_path):
    result = run(base, tmp_path / 'out', 'synthetic', seed=42, repetitions=2, permutations=0)
    assert result['permutation_null'] is None


def test_cli_accepts_the_spec_flags():
    generate = subprocess.run([sys.executable, str(REPO / 'neurovolumes.py'), 'generate', '--help'],
                              capture_output=True, text=True, check=True).stdout
    for flag in ('--scenario', '--missing-vol', '--missing-demo', '--force'):
        assert flag in generate, flag
    runner = subprocess.run([sys.executable, str(REPO / 'neurovolumes.py'), 'run', '--help'],
                            capture_output=True, text=True, check=True).stdout
    for flag in ('--scenario', '--repetitions', '--permutations', '--force'):
        assert flag in runner, flag


def test_cli_runs_the_three_scenarios(tmp_path):
    for scenario in SCENARIOS:
        data = tmp_path / f'{scenario}.csv'
        subprocess.run([sys.executable, str(REPO / 'neurovolumes.py'), 'generate',
                        '--output', str(data), '--scenario', scenario, '--per-class', '20',
                        '--seed', '7', '--missing-vol', '0.05', '--missing-demo', '0.03'],
                       check=True, capture_output=True, text=True)
        out = tmp_path / f'out-{scenario}'
        done = subprocess.run([sys.executable, str(REPO / 'neurovolumes.py'), 'run',
                               '--input', str(data), '--output', str(out),
                               '--scenario', scenario, '--repetitions', '3',
                               '--permutations', '2'],
                              check=True, capture_output=True, text=True)
        assert 'macro_f1' in done.stdout
        manifest = json.loads((out / 'manifest.yaml').read_text(encoding='utf-8'))
        assert manifest['scenario'] == scenario
        if scenario == 'null':
            assert manifest['planted_effects'] == []
