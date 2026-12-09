"""Pipeline local de pesquisa. Execute --help para conhecer os comandos."""
import argparse
import csv
import hashlib
import html
import importlib.metadata
import json
import math
import datetime
import platform
import random
import shutil
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                             classification_report, confusion_matrix, f1_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
import yaml
from scipy.stats import rankdata
from sklearn.tree import DecisionTreeClassifier

FEATURES = ['Laccumb', 'Lamyg', 'Lcaud', 'Lhippo', 'Lpal', 'Lput', 'Lthal',
            'Ramyg', 'Raccumb', 'Rcaud', 'Rhippo', 'Rpal', 'Rput', 'Rthal']
DEMOGRAPHICS = ['Age', 'Gender (1-Male)', 'Handedness (1-Right)',
                'PBM_Comorbid_Control', 'Years_Education']
COLUMNS = ['ID_ESNA', 'ICV'] + FEATURES + DEMOGRAPHICS + ['Diagnosis_Main']
DIAGNOSES = ['ADHD_Pure', 'BD', 'Control', 'NA_Psychosis', 'Psychotic_Depression']
DEPTHS = [2, 3, 5]
SCENARIOS = ('null', 'weak', 'confounded')

VOLUME_BASES = {'Laccumb': 600, 'Lamyg': 1500, 'Lcaud': 3500, 'Lhippo': 4000,
                'Lpal': 1800, 'Lput': 5000, 'Lthal': 7000, 'Ramyg': 1500,
                'Raccumb': 600, 'Rcaud': 3500, 'Rhippo': 4000, 'Rpal': 1800,
                'Rput': 5000, 'Rthal': 7000}
REGION_COLUMNS = {'accumbens': ('Laccumb', 'Raccumb'), 'amygdala': ('Lamyg', 'Ramyg'),
                  'caudate': ('Lcaud', 'Rcaud'), 'hippocampus': ('Lhippo', 'Rhippo'),
                  'pallidum': ('Lpal', 'Rpal'), 'putamen': ('Lput', 'Rput'),
                  'thalamus': ('Lthal', 'Rthal')}
REGION_OF = {column: region for region, pair in REGION_COLUMNS.items() for column in pair}

# Efeitos plantados didáticos. Não são estimativas clínicas nem achados.
WEAK_EFFECTS = [('hippocampus', 'NA_Psychosis', -0.08), ('hippocampus', 'Psychotic_Depression', -0.05),
                ('hippocampus', 'BD', -0.04), ('hippocampus', 'ADHD_Pure', -0.03),
                ('amygdala', 'NA_Psychosis', -0.05), ('amygdala', 'BD', -0.04),
                ('caudate', 'ADHD_Pure', -0.06), ('caudate', 'NA_Psychosis', 0.02),
                ('putamen', 'NA_Psychosis', 0.03), ('putamen', 'ADHD_Pure', -0.03)]
CONFOUNDED = {
    'age_mean': {'Control': 40, 'ADHD_Pure': 34, 'BD': 43, 'NA_Psychosis': 37,
                 'Psychotic_Depression': 50},
    'age_sd': 8,
    'age_slope': -0.004,
    'size_mean': {'Control': 1.0, 'ADHD_Pure': 1.02, 'BD': 0.99, 'NA_Psychosis': 0.96,
                  'Psychotic_Depression': 0.98},
    'direct': [('hippocampus', 'NA_Psychosis', -0.03), ('caudate', 'ADHD_Pure', -0.03)],
    'laterality': ('hippocampus', 'NA_Psychosis', -0.03)}
_WEAK = {(region, label): effect for region, label, effect in WEAK_EFFECTS}
_DIRECT = {(region, label): effect for region, label, effect in CONFOUNDED['direct']}
DISCLAIMER = 'Efeitos plantados didáticos; não são achados clínicos.'


def planted_effects(scenario):
    """Registros verificáveis dos efeitos plantados pelo cenário."""
    if scenario not in SCENARIOS:
        raise ValueError(f'Cenário desconhecido: {scenario}. Use um de {", ".join(SCENARIOS)}.')
    if scenario == 'null':
        return []
    if scenario == 'weak':
        return [{'region': region, 'columns': list(REGION_COLUMNS[region]), 'class': label,
                 'relative_effect': effect, 'mechanism': 'direct'}
                for region, label, effect in WEAK_EFFECTS]
    effects = []
    for label in DIAGNOSES:
        effects.append({'region': 'all', 'columns': list(FEATURES), 'class': label,
                        'relative_effect': round(CONFOUNDED['age_slope'] *
                                                 (CONFOUNDED['age_mean'][label] - 40), 4),
                        'mechanism': 'age'})
        effects.append({'region': 'all', 'columns': list(FEATURES), 'class': label,
                        'relative_effect': round(CONFOUNDED['size_mean'][label] - 1, 4),
                        'mechanism': 'icv'})
    for region, label, effect in CONFOUNDED['direct']:
        effects.append({'region': region, 'columns': list(REGION_COLUMNS[region]), 'class': label,
                        'relative_effect': effect, 'mechanism': 'direct'})
    region, label, effect = CONFOUNDED['laterality']
    effects.append({'region': region, 'columns': list(REGION_COLUMNS[region]), 'class': label,
                    'relative_effect': effect, 'mechanism': 'laterality'})
    return effects


def _opaque_ids(rng, total):
    ids, seen = [], set()
    while len(ids) < total:
        token = 'SYN-' + ''.join(rng.choice('0123456789abcdef') for _ in range(8))
        if token not in seen:
            seen.add(token)
            ids.append(token)
    rng.shuffle(ids)
    return ids


def _participant(rng, label, scenario):
    if scenario == 'confounded':
        size = rng.gauss(CONFOUNDED['size_mean'][label], .08)
        age = int(min(80, max(18, round(rng.gauss(CONFOUNDED['age_mean'][label],
                                                  CONFOUNDED['age_sd'])))))
    else:
        size = rng.gauss(1, .08)
        age = rng.randint(18, 70)
    volumes = {}
    for column in FEATURES:
        region = REGION_OF[column]
        factor = 1.0
        if scenario == 'weak':
            factor += _WEAK.get((region, label), 0.0)
        elif scenario == 'confounded':
            factor += _DIRECT.get((region, label), 0.0)
            factor *= 1 + CONFOUNDED['age_slope'] * (age - 40)
            lateral = CONFOUNDED['laterality']
            if lateral[0] == region and lateral[1] == label:
                factor *= 1 + (lateral[2] if column.startswith('L') else -lateral[2])
        volumes[column] = round(max(1., VOLUME_BASES[column] * size * factor *
                                    (1 + .12 * rng.gauss(0, 1))), 2)
    return {'ICV': round(1400000 * size, 2), 'volumes': volumes, 'Age': age,
            'Gender (1-Male)': rng.choice([1, 2]), 'Handedness (1-Right)': rng.choice([1, 2]),
            'PBM_Comorbid_Control': rng.choice([0, 1]), 'Years_Education': rng.randint(5, 22),
            'Diagnosis_Main': label}


def synthetic(path, seed=42, per_class=60, scenario='weak', missing_vol=0.0,
              missing_demo=0.0, force=False):
    """Base sintética de um cenário. Não lê nem ajusta nenhuma base real."""
    if scenario not in SCENARIOS:
        raise ValueError(f'Cenário desconhecido: {scenario}. Use um de {", ".join(SCENARIOS)}.')
    if per_class < 10:
        raise ValueError('Use pelo menos 10 participantes por classe.')
    if not 0 <= missing_vol < 1 or not 0 <= missing_demo < 1:
        raise ValueError('As taxas de ausência devem estar em [0, 1).')
    rng = random.Random(seed)
    path = Path(path)
    if path.exists():
        if not force:
            raise ValueError(f'Arquivo {path} já existe; escolha outro caminho ou use --force.')
        path.unlink()
    records = [_participant(rng, label, scenario) for label in DIAGNOSES for _ in range(per_class)]
    rng.shuffle(records)
    ids = _opaque_ids(rng, len(records))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(COLUMNS)
        for identifier, record in zip(ids, records):
            row = [identifier, record['ICV']]
            for column in FEATURES:
                row.append('' if rng.random() < missing_vol else record['volumes'][column])
            for column in DEMOGRAPHICS:
                row.append('' if rng.random() < missing_demo else record[column])
            row.append(record['Diagnosis_Main'])
            writer.writerow(row)
    meta = {'generator': 'neurovolumes.synthetic', 'data_kind': 'synthetic',
            'scenario': scenario, 'seed': seed, 'per_class': per_class,
            'n_participants': len(records), 'missing_vol': missing_vol,
            'missing_demo': missing_demo, 'planted_effects': planted_effects(scenario),
            'disclaimer': DISCLAIMER}
    path.with_name(path.name + '.meta.json').write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    return meta


def _number(raw, line, name, positive):
    raw = raw.strip()
    if not raw:
        return float('nan')
    try:
        number = float(raw)
    except ValueError as exc:
        raise ValueError(f'Linha {line}: {name} não é numérico.') from exc
    if not math.isfinite(number):
        raise ValueError(f'Linha {line}: {name} deve ser positivo e finito.')
    if positive and number <= 0:
        raise ValueError(f'Linha {line}: {name} deve ser positivo e finito.')
    return number


def load_table(path):
    """Carrega e valida a tabela inteira: volumes, ICV, demografia e rótulos."""
    rows, labels, ids = [], [], []
    icv, demographics, missing = [], {c: [] for c in DEMOGRAPHICS}, {}
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(reader.fieldnames) != len(COLUMNS) or set(reader.fieldnames) != set(COLUMNS):
            raise ValueError('Colunas devem ser exatamente: ' + ', '.join(COLUMNS))
        for line, row in enumerate(reader, 2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'Linha {line}: número de campos incorreto.')
            subject, diagnosis = row['ID_ESNA'].strip(), row['Diagnosis_Main'].strip()
            if not subject or not diagnosis:
                raise ValueError(f'Linha {line}: ID e diagnóstico são obrigatórios.')
            if not subject.startswith('SYN-'):
                raise ValueError(f'Linha {line}: use somente IDs sintéticos com prefixo SYN-.')
            if diagnosis not in DIAGNOSES:
                raise ValueError(f'Linha {line}: categoria de diagnóstico desconhecida.')
            ids.append(subject)
            labels.append(diagnosis)
            rows.append([_number(row[c], line, c, True) for c in FEATURES])
            icv.append(_number(row['ICV'], line, 'ICV', True))
            for column in DEMOGRAPHICS:
                demographics[column].append(_number(row[column], line, column, False))
    if len(ids) != len(set(ids)):
        raise ValueError('Participante repetido: ID_ESNA deve ser único.')
    counts = Counter(labels)
    if len(counts) < 2 or min(counts.values()) < 10:
        raise ValueError('Exigidas pelo menos duas classes e 10 participantes por classe.')
    x = np.array(rows)
    table = {'x': x, 'y': np.array(labels), 'ids': ids, 'icv': np.array(icv),
             'demographics': {c: np.array(v) for c, v in demographics.items()},
             'n_rows': len(ids)}
    table['missing'] = {name: int(np.isnan(x[:, j]).sum()) for j, name in enumerate(FEATURES)}
    table['missing']['ICV'] = int(np.isnan(table['icv']).sum())
    for column in DEMOGRAPHICS:
        table['missing'][column] = int(np.isnan(table['demographics'][column]).sum())
    return table


def load_data(path):
    """Compatibilidade: volumes, rótulos e identificadores."""
    table = load_table(path)
    return table['x'], table['y'], table['ids']


def split_indices(labels, seed):
    train, remainder = train_test_split(np.arange(len(labels)), test_size=.4,
                                       stratify=labels, random_state=seed)
    validation, test = train_test_split(remainder, test_size=.5,
                                       stratify=labels[remainder], random_state=seed)
    return train, validation, test


def make_model(depth, seed):
    return Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('tree', DecisionTreeClassifier(max_depth=depth, min_samples_leaf=3,
                                        class_weight='balanced', random_state=seed))])


def make_baseline(seed):
    """Baseline de §9.2: preditor de chance, sem uso dos volumes."""
    return DummyClassifier(strategy='uniform', random_state=seed)


def evaluate(y, prediction, classes):
    return {
        'accuracy': float(accuracy_score(y, prediction)),
        'balanced_accuracy': float(balanced_accuracy_score(y, prediction)),
        'macro_f1': float(f1_score(y, prediction, average='macro', zero_division=0)),
        'confusion_matrix': confusion_matrix(y, prediction, labels=classes).tolist(),
        'per_class': classification_report(y, prediction, labels=classes,
                                            output_dict=True, zero_division=0)}


THRESHOLDS = {'selection_frequency': 0.60, 'win_rate': 0.80, 'delta_macro_f1': 0.02}


def split_features(estimator, names):
    """Variáveis que aparecem como nó de divisão na árvore ajustada."""
    return sorted({names[i] for i in estimator.tree_.feature if i >= 0})


def repetition(x, y, seed=42, names=None, transform=None):
    """Uma repetição: partição, seleção de profundidade, reajuste e teste reservado."""
    names = list(names or FEATURES)
    train, validation, test = split_indices(y, seed)
    slices = {'train': (x[train], train), 'validation': (x[validation], validation),
              'test': (x[test], test)}
    if transform is not None:
        slices = transform(slices)
    x_train, x_validation, x_test = (slices[key][0] for key in ('train', 'validation', 'test'))
    if np.isnan(x_train).all(axis=0).any():
        raise ValueError('Há coluna sem valores observados no treino.')
    scores = []
    for depth in DEPTHS:
        candidate = make_model(depth, seed).fit(x_train, y[train])
        score = f1_score(y[validation], candidate.predict(x_validation),
                         average='macro', zero_division=0)
        scores.append({'max_depth': depth, 'validation_macro_f1': float(score)})
    best = max(scores, key=lambda item: item['validation_macro_f1'])
    final_train = np.concatenate([train, validation])
    x_final = np.concatenate([x_train, x_validation])
    model = make_model(best['max_depth'], seed).fit(x_final, y[final_train])
    baseline = make_baseline(seed).fit(x_final, y[final_train])
    classes = sorted(set(y.tolist()))
    tree_metrics = evaluate(y[test], model.predict(x_test), classes)
    baseline_metrics = evaluate(y[test], baseline.predict(x_test), classes)
    importance = dict(zip(names, model['tree'].feature_importances_.tolist()))
    ranks = rankdata([-importance[name] for name in names], method='average')
    everything = np.concatenate([x_train, x_validation, x_test])
    return {
        'seed': seed,
        'classes': classes,
        'features': names,
        'missing_values': {name: int(np.isnan(everything[:, j]).sum())
                           for j, name in enumerate(names)},
        'partitions': {name: {'n': len(indices), 'classes': dict(Counter(y[indices].tolist()))}
                       for name, indices in [('train', train), ('validation', validation),
                                             ('test', test)]},
        'selection': scores,
        'selected_max_depth': best['max_depth'],
        'final_fit_n': len(final_train),
        'tree': tree_metrics,
        'baseline': baseline_metrics,
        'delta_macro_f1': float(tree_metrics['macro_f1'] - baseline_metrics['macro_f1']),
        'feature_importance': importance,
        'importance_rank': dict(zip(names, [float(rank) for rank in ranks])),
        'selected_features': split_features(model['tree'], names)}




def run_repetitions(x, y, seed_base=42, repetitions=30, names=None, transform=None):
    """Todas as repetições, com seed_r = seed_base + r."""
    return [repetition(x, y, seed_base + r, names, transform) for r in range(repetitions)]


def permutation_null(x, y, seed_base=42, repetitions=30, permutations=20, names=None):
    """Distribuição nula da frequência de seleção sob rótulos permutados (§16.3).

    Preserva as variáveis e as marginais de classe e destrói apenas a relação entre rótulo
    e volumes, que é o que o critério de frequência precisa medir. Para cada permutação,
    repete o mesmo procedimento das repetições observadas.
    """
    if permutations < 1:
        raise ValueError('Use pelo menos uma permutação.')
    names = list(names or FEATURES)
    rng = np.random.default_rng(seed_base + PERMUTATION_SEED_OFFSET)
    values = {name: [] for name in names}
    for _ in range(permutations):
        permuted = rng.permutation(np.asarray(y))
        frequency, _ = selection_frequency(
            run_repetitions(x, permuted, seed_base, repetitions, names), names)
        for name in names:
            values[name].append(frequency[name])
    return {name: {'null_values': values[name], 'null_max': max(values[name]),
                   'null_mean': sum(values[name]) / len(values[name])} for name in names}


def summarize(values):
    """Distribuição: mediana, quartis, extremos e desvio padrão."""
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return {key: float('nan') for key in ('median', 'q1', 'q3', 'min', 'max', 'std')}
    return {'median': float(np.median(v)), 'q1': float(np.percentile(v, 25)),
            'q3': float(np.percentile(v, 75)), 'min': float(v.min()), 'max': float(v.max()),
            'std': float(v.std(ddof=1)) if v.size > 1 else 0.0}


def selection_frequency(results, names):
    """Frequência de seleção: a variável é nó de divisão na árvore final da repetição."""
    total = len(results)
    counts = {name: sum(name in r['selected_features'] for r in results) for name in names}
    return {name: counts[name] / total for name in names}, counts


def win_rate(results):
    """Fração de repetições em que o modelo vence o baseline por Δ ≥ 0,02."""
    return sum(r['delta_macro_f1'] >= THRESHOLDS['delta_macro_f1']
               for r in results) / len(results)


def rank_distribution(results, names):
    """Variabilidade dos ranks de importância; não se reporta o rank médio."""
    return {name: summarize([r['importance_rank'][name] for r in results]) for name in names}


def metric_summaries(results):
    """Distribuição das métricas do modelo, do baseline e do Δ."""
    keys = ('macro_f1', 'balanced_accuracy', 'accuracy')
    return {'tree': {k: summarize([r['tree'][k] for r in results]) for k in keys},
            'baseline': {k: summarize([r['baseline'][k] for r in results]) for k in keys},
            'delta_macro_f1': summarize([r['delta_macro_f1'] for r in results])}


KNOWLEDGE_PATH = Path(__file__).with_name('knowledge') / 'regions.yaml'


def load_knowledge(path=None):
    """Base de conhecimento neuroanatômico: regiões, sistemas e política de literatura."""
    path = Path(path or KNOWLEDGE_PATH)
    if not path.exists():
        raise ValueError(f'Base de conhecimento ausente: {path}.')
    data = yaml.safe_load(path.read_text(encoding='utf-8'))
    return {'schema_version': data['schema_version'], 'project': data['project'],
            'scope': data['scope'], 'regions': data['regions'],
            'functional_systems': {entry['id']: entry
                                   for entry in data.get('functional_systems', [])},
            'literature_policy': data.get('literature_policy', [])}


def ablation(x, y, seed_base=42, repetitions=30, knowledge=None, names=None, full=None):
    """Leave-one-region-out e leave-one-feature-out, resumidos por configuração."""
    knowledge = knowledge or load_knowledge()
    names = list(names or FEATURES)
    full = full if full is not None else run_repetitions(x, y, seed_base, repetitions, names)
    full_median = summarize([r['tree']['macro_f1'] for r in full])['median']
    index = {name: position for position, name in enumerate(names)}
    units = [('region', region['id'], list(region['source_columns']))
             for region in knowledge['regions']]
    units += [('feature', name, [name]) for name in names]
    rows = []
    for kind, removed, columns in units:
        remaining = [name for name in names if name not in columns]
        results = run_repetitions(x[:, [index[name] for name in remaining]], y,
                                  seed_base, repetitions, remaining)
        frequency, _ = selection_frequency(results, remaining)
        rate = win_rate(results)
        macro = summarize([r['tree']['macro_f1'] for r in results])
        rows.append({
            'config': f"{'loro' if kind == 'region' else 'lofo'}:{removed}",
            'kind': kind, 'removed': removed, 'removed_columns': columns,
            'remaining': remaining, 'features': len(remaining), 'repetitions': repetitions,
            'delta_summary': summarize([r['delta_macro_f1'] for r in results]),
            'macro_f1_summary': macro, 'win_rate': rate,
            'threshold_applies': kind == 'region',
            'meets_threshold': rate >= THRESHOLDS['win_rate'] if kind == 'region' else None,
            'effect_vs_full': macro['median'] - full_median,
            'selection_frequency': frequency})
    return rows


def region_verdicts(frequency, full_results, ablation_rows, knowledge):
    """Aplica simultaneamente os quatro critérios de §9.3 a cada região."""
    baseline_ok = win_rate(full_results) >= THRESHOLDS['win_rate']
    loro_ok = all(row['win_rate'] >= THRESHOLDS['win_rate']
                  for row in ablation_rows if row['kind'] == 'region')
    limit = THRESHOLDS['selection_frequency']
    verdicts = {}
    for region in knowledge['regions']:
        left, right = region['source_columns']
        f_left, f_right = frequency.get(left, 0.0), frequency.get(right, 0.0)
        both = f_left >= limit and f_right >= limit
        one = f_left >= limit or f_right >= limit
        mapping_ok = region['mapping_status'] != 'unresolved'
        reasons = []
        if not both:
            reasons.append('apenas uma coluna atinge o limiar de seleção' if one
                           else 'nenhuma coluna atinge o limiar de seleção')
        if not baseline_ok:
            reasons.append('o modelo não vence o baseline em 80% das repetições')
        if not loro_ok:
            reasons.append('a ablação leave-one-region-out quebra o sinal em alguma região')
        if not mapping_ok:
            reasons.append('mapping_status unresolved: fora de qualquer claim de estabilidade')
        if not mapping_ok:
            status = 'unresolved'
        elif both and baseline_ok and loro_ok:
            status = 'stable'
        elif one and not both:
            status = 'partially_stable'
        else:
            status = 'not_stable'
        verdicts[region['id']] = {
            'status': status, 'claim': status == 'stable', 'reasons': reasons,
            'frequency': {left: f_left, right: f_right},
            'criteria': {'selection_frequency': both, 'baseline_win_rate': baseline_ok,
                         'leave_one_region_out': loro_ok, 'mapping_verified': mapping_ok}}
    return verdicts


def _column_stats(matrix):
    """Média e desvio populacional por coluna, ignorando ausentes."""
    observed = np.isfinite(matrix)
    counts = observed.sum(axis=0)
    safe = np.maximum(counts, 1)
    totals = np.where(observed, matrix, 0.0).sum(axis=0)
    mean = np.where(counts > 0, totals / safe, np.nan)
    centered = np.where(observed, matrix - mean, 0.0)
    variance = np.where(counts > 0, (centered ** 2).sum(axis=0) / safe, np.nan)
    return mean, np.sqrt(variance)


def _row_mean(matrix):
    """Média por linha ignorando ausentes, sem aviso de fatia vazia."""
    observed = np.isfinite(matrix)
    counts = observed.sum(axis=1)
    totals = np.where(observed, matrix, 0.0).sum(axis=1)
    return np.where(counts > 0, totals / np.maximum(counts, 1), np.nan)


def icv_transform(icv):
    """V_norm = V / ICV * 1000, calculado por linha."""
    def transform(slices):
        return {key: (values / icv[rows][:, None] * 1000, rows)
                for key, (values, rows) in slices.items()}
    return transform


def asymmetry_transform(pairs):
    """(R - L) / mean(R, L) para cada par bilateral."""
    def transform(slices):
        out = {}
        for key, (values, rows) in slices.items():
            columns = []
            for left, right, _ in pairs:
                l, r = values[:, left], values[:, right]
                columns.append((r - l) / ((r + l) / 2))
            out[key] = (np.column_stack(columns), rows)
        return out
    return transform


def systems_transform(systems):
    """Média dos z-scores das regiões do sistema, com estatísticas do treino."""
    def transform(slices):
        mean, sd = _column_stats(slices['train'][0])
        sd = np.where(~np.isfinite(sd) | (sd == 0), 1.0, sd)
        out = {}
        for key, (values, rows) in slices.items():
            z = (values - mean) / sd
            out[key] = (np.column_stack([_row_mean(z[:, indexes])
                                         for _, indexes in systems]), rows)
        return out
    return transform


def derived_configs(table, knowledge):
    """Configurações de §6: a principal (raw) e as secundárias, identificadas por config."""
    index = {name: position for position, name in enumerate(FEATURES)}
    regions = knowledge['regions']
    pairs = [(index[region['source_columns'][0]], index[region['source_columns'][1]],
              region['id']) for region in regions]
    systems, system_columns = [], {}
    for system_id, entry in knowledge['functional_systems'].items():
        columns = [column for region in regions
                   if region['id'] in entry.get('region_ids', [])
                   and region['mapping_status'] != 'unresolved'
                   for column in region['source_columns']]
        if not columns:
            continue
        systems.append((system_id, [index[column] for column in columns]))
        system_columns[system_id] = columns
    return [
        {'name': 'raw', 'names': list(FEATURES), 'transform': None,
         'enters_thresholds': True},
        {'name': 'icv_norm', 'names': list(FEATURES),
         'transform': icv_transform(table['icv']), 'enters_thresholds': False},
        {'name': 'asymmetry', 'names': [f'asym_{region["id"]}' for region in regions],
         'transform': asymmetry_transform(pairs), 'enters_thresholds': False},
        {'name': 'systems', 'names': [name for name, _ in systems],
         'transform': systems_transform(systems), 'enters_thresholds': False,
         'system_columns': system_columns}]


def run_configs(table, knowledge, seed_base=42, repetitions=30):
    """Resultados por configuração; só a principal entra nos limiares de §9.3."""
    out = {}
    for config in derived_configs(table, knowledge):
        results = run_repetitions(table['x'], table['y'], seed_base, repetitions,
                                  config['names'], config['transform'])
        frequency, counts = selection_frequency(results, config['names'])
        entry = {'config': config['name'], 'names': config['names'],
                 'enters_thresholds': config['enters_thresholds'],
                 'results': results, 'frequency': frequency, 'counts': counts,
                 'summaries': metric_summaries(results),
                 'ranks': rank_distribution(results, config['names']),
                 'win_rate': win_rate(results)}
        if 'system_columns' in config:
            entry['system_columns'] = config['system_columns']
        out[config['name']] = entry
    return out


def asymmetry_record(table, knowledge, seed_base=42, repetitions=30):
    """Sinal e valor absoluto da assimetria no treino de cada repetição (§6.2)."""
    index = {name: position for position, name in enumerate(FEATURES)}
    signed = {region['id']: [] for region in knowledge['regions']}
    absolute = {region['id']: [] for region in knowledge['regions']}
    for r in range(repetitions):
        train, _, _ = split_indices(table['y'], seed_base + r)
        values = table['x'][train]
        for region in knowledge['regions']:
            left = values[:, index[region['source_columns'][0]]]
            right = values[:, index[region['source_columns'][1]]]
            asymmetry = (right - left) / ((right + left) / 2)
            finite = asymmetry[np.isfinite(asymmetry)]
            signed[region['id']].append(float(finite.mean()) if finite.size else float('nan'))
            absolute[region['id']].append(float(np.abs(finite).mean())
                                          if finite.size else float('nan'))
    return {region_id: {'signed': summarize(signed[region_id]),
                        'absolute': summarize(absolute[region_id])}
            for region_id in signed}


def bilateral_correlation(table, knowledge, seed_base=42, repetitions=30):
    """Correlação de Pearson entre L e R no treino da repetição (§6.4): indicador descritivo."""
    index = {name: position for position, name in enumerate(FEATURES)}
    series = {region['id']: [] for region in knowledge['regions']}
    for r in range(repetitions):
        train, _, _ = split_indices(table['y'], seed_base + r)
        values = table['x'][train]
        for region in knowledge['regions']:
            left = values[:, index[region['source_columns'][0]]]
            right = values[:, index[region['source_columns'][1]]]
            mask = np.isfinite(left) & np.isfinite(right)
            if mask.sum() < 3 or left[mask].std() == 0 or right[mask].std() == 0:
                series[region['id']].append(float('nan'))
            else:
                series[region['id']].append(float(np.corrcoef(left[mask], right[mask])[0, 1]))
    return {region_id: summarize(values) for region_id, values in series.items()}


SPEC_VERSION = '1.0'
PERMUTATION_SEED_OFFSET = 1_000_000
PERMUTATION_RULE = ('a frequência observada deve exceder o máximo do nulo: teste unilateral '
                    'de permutação, nível 1/(P+1)')


def read_sidecar(input_path):
    """Metadados do gerador, quando a base foi produzida por este projeto."""
    path = Path(str(input_path) + '.meta.json')
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding='utf-8'))


def resolve_scenario(scenario, meta):
    """Cenário efetivo: o informado, o registrado na base, e a divergência entre os dois."""
    if scenario is not None and scenario not in SCENARIOS:
        raise ValueError(f'Cenário desconhecido: {scenario}. Use um de {", ".join(SCENARIOS)}.')
    recorded = meta.get('scenario') if meta else None
    if scenario and recorded and scenario != recorded:
        raise ValueError(f'Cenário informado ({scenario}) diverge do registrado na base '
                         f'({recorded}).')
    resolved = scenario or recorded
    if resolved is None:
        raise ValueError('Cenário obrigatório: informe --scenario ou gere a base com o gerador.')
    return resolved


def confusion_totals(results, classes):
    """Soma das matrizes de confusão do teste ao longo das repetições."""
    total = np.zeros((len(classes), len(classes)), dtype=int)
    for result in results:
        total += np.array(result['tree']['confusion_matrix'])
    return total.tolist()


def stability_rows(configs, knowledge, verdicts, null=None):
    """Uma linha por configuração e variável, com o veredito apenas na configuração raw."""
    region_of, status_of = {}, {}
    for region in knowledge['regions']:
        for column in region['source_columns']:
            region_of[column] = region['id']
            status_of[column] = region['mapping_status']
    status_by_id = {region['id']: region['mapping_status'] for region in knowledge['regions']}
    rows = []
    for name, entry in configs.items():
        for feature in entry['names']:
            if feature.startswith('asym_'):
                region, status = feature[5:], status_by_id.get(feature[5:], '')
            else:
                region, status = region_of.get(feature, ''), status_of.get(feature, '')
            if name == 'raw' and region in verdicts:
                verdict, claim = verdicts[region]['status'], str(verdicts[region]['claim'])
            else:
                verdict, claim = '', ''
            ranks = entry['ranks'][feature]
            null_entry = (null or {}).get('features', {}).get(feature) if name == 'raw' else None
            rows.append({'config': name, 'feature': feature, 'region': region,
                         'mapping_status': status,
                         'selection_frequency': round(entry['frequency'][feature], 4),
                         'selected_repetitions': entry['counts'][feature],
                         'rank_median': ranks['median'], 'rank_q1': ranks['q1'],
                         'rank_q3': ranks['q3'], 'rank_min': ranks['min'],
                         'rank_max': ranks['max'], 'rank_std': ranks['std'],
                         'null_max': '' if null_entry is None else round(null_entry['null_max'], 4),
                         'null_mean': '' if null_entry is None else round(null_entry['null_mean'], 4),
                         'exceeds_null': '' if null_entry is None else str(null_entry['exceeds_null']),
                         'enters_thresholds': str(entry['enters_thresholds']),
                         'verdict': verdict, 'claim': claim})
    return rows


def ablation_csv_rows(rows):
    """Linhas de ablation.csv, com o limiar aplicado apenas às regiões."""
    out = []
    for row in rows:
        out.append({'config': row['config'], 'kind': row['kind'], 'removed': row['removed'],
                    'removed_columns': ';'.join(row['removed_columns']),
                    'features': row['features'], 'repetitions': row['repetitions'],
                    'win_rate': round(row['win_rate'], 4),
                    'threshold_applies': str(row['threshold_applies']),
                    'meets_threshold': '' if row['meets_threshold'] is None
                    else str(row['meets_threshold']),
                    'delta_median': row['delta_summary']['median'],
                    'delta_q1': row['delta_summary']['q1'], 'delta_q3': row['delta_summary']['q3'],
                    'delta_min': row['delta_summary']['min'], 'delta_max': row['delta_summary']['max'],
                    'delta_std': row['delta_summary']['std'],
                    'macro_f1_median': row['macro_f1_summary']['median'],
                    'effect_vs_full': row['effect_vs_full']})
    return out


def confusion_csv_rows(matrix, classes, config='raw'):
    return [{'config': config, 'observed': observed,
             **{name: value for name, value in zip(classes, row)}}
            for observed, row in zip(classes, matrix)]


def write_csv(path, rows):
    if not rows:
        path.write_text('', encoding='utf-8')
        return
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _json_default(value):
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(f'Valor não serializável: {type(value).__name__}')


def build_manifest(result, input_path, knowledge, meta):
    """Manifesto de §10.4, em JSON compatível com YAML 1.2."""
    return {
        'spec_version': SPEC_VERSION,
        'scenario': result['scenario'],
        'planted_effects': meta['planted_effects'] if meta else [],
        'planted_effects_source': 'metadados do gerador' if meta else 'não registrado',
        'generator_disclaimer': meta['disclaimer'] if meta else DISCLAIMER,
        'data_kind': result['data_kind'],
        'seed_base': result['seed_base'],
        'repetitions': result['repetitions'],
        'seeds': result['seeds'],
        'thresholds': THRESHOLDS,
        'schema': COLUMNS,
        'diagnostic_categories': DIAGNOSES,
        'partitions': result['partitions'],
        'parameters': {'candidate_depths': DEPTHS, 'min_samples_leaf': 3,
                       'class_weight': 'balanced', 'criterion': 'gini',
                       'imputation': 'median', 'selection_metric': 'macro_f1',
                       'split': 'stratified 60/20/20; final fit train+validation',
                       'baseline': 'DummyClassifier(strategy="uniform", random_state=seed_r)',
                       'configs': list(result['configs']),
                       'permutations': (result['permutation_null']['permutations']
                                        if result['permutation_null'] else 0),
                       'permutation_seed': result['seed_base'] + PERMUTATION_SEED_OFFSET,
                       'permutation_rule': PERMUTATION_RULE},
        'input_sha256': hashlib.sha256(Path(input_path).read_bytes()).hexdigest(),
        'python': platform.python_version(),
        'versions': {package: importlib.metadata.version(package)
                     for package in ['scikit-learn', 'numpy', 'scipy', 'PyYAML']},
        'knowledge': {'schema_version': knowledge['schema_version'], 'project': knowledge['project'],
                      'scope': knowledge['scope']},
        'timestamp': datetime.datetime.now(datetime.timezone.utc).isoformat()}


def _table(headers, rows):
    head = ''.join(f'<th>{html.escape(str(h))}</th>' for h in headers)
    body = ''.join('<tr>' + ''.join(f'<td>{html.escape(str(cell))}</td>' for cell in row) + '</tr>'
                   for row in rows)
    return f'<table><tr>{head}</tr>{body}</table>'


def html_report(result, manifest, knowledge):
    """Relatório de §11: quatro camadas separadas e cartões neuroanatômicos."""
    esc = html.escape
    raw = result['configs']['raw']
    summaries = raw['summaries']
    stats = ('median', 'q1', 'q3', 'min', 'max', 'std')
    metric_rows = []
    for label, key in (('Árvore', 'tree'), ('Baseline', 'baseline')):
        for metric in ('macro_f1', 'balanced_accuracy', 'accuracy'):
            metric_rows.append([label, metric] +
                               [f'{summaries[key][metric][stat]:.3f}' for stat in stats])
    metric_rows.append(['Δ', 'macro_f1'] +
                       [f'{summaries["delta_macro_f1"][stat]:.3f}' for stat in stats])
    planted = manifest['planted_effects']
    planted_rows = [[e['region'], ';'.join(e['columns']) if isinstance(e['columns'], list) else e['columns'],
                     e['class'], e['relative_effect'], e['mechanism']] for e in planted]
    verdict_rows = [[region_id, entry['status'], str(entry['claim']),
                     ' / '.join(f'{column}={value:.2f}' for column, value in entry['frequency'].items()),
                     '; '.join(entry['reasons']) or '—']
                    for region_id, entry in result['region_verdicts'].items()]
    ablation_rows = [[row['config'], row['kind'], row['removed'],
                      f"{row['win_rate']:.2f}",
                      '—' if row['meets_threshold'] is None else str(row['meets_threshold']),
                      f"{row['delta_summary']['median']:.3f}",
                      f"{row['effect_vs_full']:+.3f}"]
                     for row in result['ablation']]
    null = result.get('permutation_null')
    if null:
        frequency_headers = ['Variável', 'Frequência', 'Nulo (máx)', 'Nulo (média)', 'Acima do nulo']
        frequency_rows = [[name, f'{raw["frequency"][name]:.2f}',
                           f'{null["features"][name]["null_max"]:.2f}',
                           f'{null["features"][name]["null_mean"]:.2f}',
                           'sim' if null['features'][name]['exceeds_null'] else 'não']
                          for name in raw['names']]
    else:
        frequency_headers = ['Variável', 'Frequência']
        frequency_rows = [[name, f'{raw["frequency"][name]:.2f}'] for name in raw['names']]
    classes = result['confusion_matrix']['classes']
    matrix_rows = [[observed] + list(row) for observed, row in zip(classes, result['confusion_matrix']['matrix'])]
    cards = []
    for region in knowledge['regions']:
        references = ''.join(
            f'<li><a href="{esc(str(ref.get("url", "")))}">{esc(str(ref.get("evidence_type", "")))}</a> '
            f'({esc(ref.get("scope", ""))}, {esc(ref.get("accessed", ""))}): '
            f'{esc(ref.get("claim", ""))}</li>' for ref in region.get('references', []))
        cards.append(
            f'<div class="card"><h3>{esc(region["canonical_name"])}</h3>'
            f'<p><strong>Colunas:</strong> {esc(", ".join(region["source_columns"]))} · '
            f'<strong>Sistema:</strong> {esc(region["functional_system"])} · '
            f'<strong>mapping_status:</strong> {esc(region["mapping_status"])}</p>'
            f'<p><strong>Funções:</strong> {esc("; ".join(region.get("primary_functions", [])))}</p>'
            f'<p><strong>Condições relacionadas:</strong> '
            f'{esc("; ".join(region.get("related_conditions", [])))}</p>'
            f'<ul>{references}</ul></div>')
    config_rows = [[name, len(entry['names']), f"{entry['win_rate']:.2f}",
                    f"{entry['summaries']['tree']['macro_f1']['median']:.3f}",
                    'sim' if entry['enters_thresholds'] else 'não']
                   for name, entry in result['configs'].items()]
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NeuroAtlas Robust - relatório</title>
<style>body{{font:17px/1.6 system-ui,sans-serif;max-width:1100px;margin:40px auto;padding:0 24px;color:#183247}}
h1,h2{{line-height:1.2}}.notice{{padding:18px;background:#fff3cd;border-left:5px solid #ad7300}}
.card{{border:1px solid #ccd9df;padding:16px;margin:16px 0}}
table{{border-collapse:collapse;width:100%;margin:20px 0}}td,th{{padding:9px;text-align:left;border-bottom:1px solid #ccd9df}}
th{{background:#edf4f7}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf4f7;padding:18px;font-size:13px}}
@media print{{body{{margin:12px;font-size:12px}}table,pre{{break-inside:avoid}}}}</style>
<h1>NeuroAtlas Robust</h1>
<p>Auditoria de estabilidade de sinais neuroanatômicos em dados sintéticos.
Cenário: <strong>{esc(result['scenario'])}</strong> · {result['repetitions']} repetições ·
semente base {result['seed_base']}.</p>
<p class="notice">DADOS SINTÉTICOS: resultados demonstrativos, sem validade clínica.
Não utilizar para decisões clínicas individuais.</p>

<h2>1. Verdade do simulador</h2>
<p>{esc(manifest['generator_disclaimer'])} Origem dos efeitos:
{esc(manifest['planted_effects_source'])}.</p>
{_table(['Região', 'Colunas', 'Classe', 'Efeito relativo', 'Mecanismo'], planted_rows) if planted_rows
 else '<p>Nenhum efeito plantado: o desempenho esperado é o do baseline.</p>'}

<h2>2. Observação computacional</h2>
<h3>Desempenho no teste reservado</h3>
<p>Distribuição ao longo das repetições; a melhor partição não é reportada como resultado.</p>
{_table(['Modelo', 'Métrica', 'mediana', 'q1', 'q3', 'mín', 'máx', 'desvio'], metric_rows)}
<p>Vitórias sobre o baseline com Δ macro-F1 ≥ 0,02:
<strong>{raw['win_rate']:.2f}</strong> das repetições (limiar de §9.3: 0,80).</p>
<h3>Estabilidade de seleção</h3>
<p>Frequência de seleção: a variável é nó de divisão na árvore final da repetição.</p>
<p>Nulo por permutação: frequência esperada quando os rótulos são embaralhados, preservando as
variáveis e as marginais de classe. Uma frequência só conta como evidência de sinal quando
excede o máximo do nulo.</p>
{_table(frequency_headers, frequency_rows)}
<h3>Veredito por região (§9.3)</h3>
{_table(['Região', 'Status', 'Claim', 'Frequência', 'Motivos'], verdict_rows)}
<h3>Configurações</h3>
<p>As configurações secundárias de §6 não entram nos limiares de §9.3.</p>
{_table(['config', 'variáveis', 'vitórias', 'macro-F1 mediana', 'entra nos limiares'], config_rows)}
<h3>Ablação leave-one-region-out e leave-one-feature-out</h3>
{_table(['config', 'tipo', 'removido', 'vitórias', 'limiar', 'Δ mediana', 'efeito'], ablation_rows)}
<h3>Matriz de confusão somada (config raw)</h3>
{_table(['Observada / Predita'] + classes, matrix_rows)}

<h2>3. Contexto da literatura</h2>
<p>{esc(knowledge['scope'])}. A literatura motiva hipóteses e interpreta o relatório; ela não
valida resultados sintéticos nem comprova causalidade.</p>
{''.join(cards)}

<h2>4. Conclusão permitida</h2>
<p>Os resultados descrevem o comportamento do método sobre dados sintéticos do cenário
<strong>{esc(result['scenario'])}</strong>. Nenhuma região marcada como estável é biomarcador,
evidência clínica ou relação causal. Regiões com <code>mapping_status: unresolved</code>
permanecem fora de qualquer afirmação de estabilidade. As categorias diagnósticas são mantidas
literalmente e <code>NA_Psychosis</code> não é reinterpretada como esquizofrenia.</p>

<h2>Manifesto</h2>
<pre>{esc(json.dumps(manifest, ensure_ascii=False, indent=2, default=_json_default))}</pre>
</html>"""


def run(input_path, output, data_kind='synthetic', seed=42, scenario=None, repetitions=30,
        permutations=20, force=False):
    """Executa a auditoria completa e escreve os artefatos de §10.4."""
    if data_kind != 'synthetic':
        raise ValueError('Este projeto demonstrativo aceita somente dados sintéticos.')
    if repetitions < 1:
        raise ValueError('Use pelo menos uma repetição.')
    if permutations < 0:
        raise ValueError('O número de permutações não pode ser negativo.')
    output = Path(output)
    if output.exists():
        if not force:
            raise ValueError('Diretório de saída já existe; escolha um novo para preservar resultados.')
        shutil.rmtree(output) if output.is_dir() else output.unlink()
    table = load_table(input_path)
    knowledge = load_knowledge()
    meta = read_sidecar(input_path)
    scenario = resolve_scenario(scenario, meta)
    configs = run_configs(table, knowledge, seed, repetitions)
    raw = configs['raw']
    ablation_rows = ablation(table['x'], table['y'], seed, repetitions, knowledge, full=raw['results'])
    verdicts = region_verdicts(raw['frequency'], raw['results'], ablation_rows, knowledge)
    null = None
    if permutations:
        null_raw = permutation_null(table['x'], table['y'], seed, repetitions, permutations,
                                    raw['names'])
        null = {'permutations': permutations, 'seed': seed + PERMUTATION_SEED_OFFSET,
                'rule': PERMUTATION_RULE,
                'features': {name: {'observed': raw['frequency'][name],
                                    'null_max': entry['null_max'], 'null_mean': entry['null_mean'],
                                    'null_values': entry['null_values'],
                                    'exceeds_null': raw['frequency'][name] > entry['null_max']}
                             for name, entry in null_raw.items()}}
    classes = sorted(set(table['y'].tolist()))
    result = {
        'data_kind': data_kind, 'scenario': scenario, 'seed_base': seed,
        'repetitions': repetitions, 'seeds': [r['seed'] for r in raw['results']],
        'thresholds': THRESHOLDS, 'classes': classes, 'features': list(FEATURES),
        'missing_values': table['missing'],
        'partitions': {'scheme': 'stratified 60/20/20; final fit train+validation',
                       'per_repetition': [
                           {'seed': r['seed'],
                            **{name: r['partitions'][name]['n']
                               for name in ('train', 'validation', 'test')},
                            'classes': {name: r['partitions'][name]['classes']
                                        for name in ('train', 'validation', 'test')}}
                           for r in raw['results']]},
        'configs': configs, 'ablation': ablation_rows, 'region_verdicts': verdicts,
        'permutation_null': null,
        'asymmetry': asymmetry_record(table, knowledge, seed, repetitions),
        'bilateral_correlation': bilateral_correlation(table, knowledge, seed, repetitions),
        'confusion_matrix': {'config': 'raw', 'classes': classes,
                             'matrix': confusion_totals(raw['results'], classes)},
        'knowledge': {'schema_version': knowledge['schema_version'], 'project': knowledge['project'],
                      'scope': knowledge['scope'],
                      'literature_policy': knowledge['literature_policy']}}
    manifest = build_manifest(result, input_path, knowledge, meta)
    output.mkdir(parents=True)
    (output / 'metrics.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2, default=_json_default), encoding='utf-8')
    (output / 'manifest.yaml').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, default=_json_default), encoding='utf-8')
    write_csv(output / 'stability.csv', stability_rows(configs, knowledge, verdicts, null))
    write_csv(output / 'ablation.csv', ablation_csv_rows(ablation_rows))
    write_csv(output / 'confusion_matrix.csv',
              confusion_csv_rows(result['confusion_matrix']['matrix'], classes))
    (output / 'report.html').write_text(html_report(result, manifest, knowledge), encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    generator = commands.add_parser('generate', help='Gerar base sintética de um cenário')
    generator.add_argument('--output', type=Path, required=True)
    generator.add_argument('--seed', type=int, default=42)
    generator.add_argument('--per-class', type=int, default=60)
    generator.add_argument('--scenario', choices=SCENARIOS, default='weak')
    generator.add_argument('--missing-vol', type=float, default=0.0)
    generator.add_argument('--missing-demo', type=float, default=0.0)
    generator.add_argument('--force', action='store_true')
    runner = commands.add_parser('run', help='Executar a auditoria e produzir os artefatos')
    runner.add_argument('--input', type=Path, required=True)
    runner.add_argument('--output', type=Path, required=True)
    runner.add_argument('--seed', type=int, default=42)
    runner.add_argument('--repetitions', type=int, default=30)
    runner.add_argument('--permutations', type=int, default=20)
    runner.add_argument('--scenario', choices=SCENARIOS)
    runner.add_argument('--data-kind', choices=['synthetic'], default='synthetic')
    runner.add_argument('--force', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'generate':
            meta = synthetic(args.output, args.seed, args.per_class, args.scenario,
                             args.missing_vol, args.missing_demo, args.force)
            print(json.dumps({'output': str(args.output), 'scenario': meta['scenario'],
                              'n_participants': meta['n_participants'],
                              'missing_vol': meta['missing_vol'],
                              'missing_demo': meta['missing_demo']}, ensure_ascii=False))
        else:
            result = run(args.input, args.output, args.data_kind, args.seed, args.scenario,
                         args.repetitions, args.permutations, args.force)
            raw = result['configs']['raw']
            print(json.dumps({
                'data_kind': result['data_kind'], 'scenario': result['scenario'],
                'repetitions': result['repetitions'],
                'macro_f1_median': raw['summaries']['tree']['macro_f1']['median'],
                'baseline_macro_f1_median': raw['summaries']['baseline']['macro_f1']['median'],
                'win_rate': raw['win_rate']}, ensure_ascii=False))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f'Erro: {exc}\n')


if __name__ == '__main__':
    main()
