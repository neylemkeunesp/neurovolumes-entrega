"""Pipeline local de pesquisa. Execute --help para conhecer os comandos."""
import argparse
import csv
import hashlib
import html
import importlib.metadata
import json
import math
import platform
import random
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                             classification_report, confusion_matrix, f1_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

FEATURES = ['Laccumb', 'Lamyg', 'Lcaud', 'Lhippo', 'Lpal', 'Lput', 'Lthal',
            'Ramyg', 'Raccumb', 'Rcaud', 'Rhippo', 'Rpal', 'Rput', 'Rthal']
COLUMNS = ['ID_ESNA', 'ICV'] + FEATURES + ['Age', 'Gender (1-Male)',
           'Handedness (1-Right)', 'PBM_Comorbid_Control', 'Years_Education', 'Diagnosis_Main']
DIAGNOSES = ['ADHD_Pure', 'BD', 'Control', 'NA_Psychosis', 'Psychotic_Depression']
DEPTHS = [2, 3, 5]


def synthetic(path, seed=42, per_class=60):
    """Distribuições arbitrárias: não simulam efeitos clínicos conhecidos."""
    if per_class < 10:
        raise ValueError('Use pelo menos 10 participantes por classe.')
    rng = random.Random(seed)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(COLUMNS)
        for k, label in enumerate(DIAGNOSES):
            for i in range(per_class):
                size = rng.gauss(1, .08)
                values = [round(max(1, rng.gauss(base * size + k * 90, base * .12)), 2)
                          for base in [600, 1500, 3500, 4000, 1800, 5000, 7000,
                                       1500, 600, 3500, 4000, 1800, 5000, 7000]]
                writer.writerow([f'SYN-{k}-{i:04}', round(1400000 * size, 2)] + values +
                                [rng.randint(18, 70), rng.choice([1, 2]), rng.choice([1, 2]),
                                 rng.choice([0, 1]), rng.randint(5, 22), label])


def load_data(path):
    rows, labels, ids = [], [], []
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
            values = []
            for feature in FEATURES:
                raw = row[feature].strip()
                if not raw:
                    values.append(float('nan'))
                    continue
                try:
                    number = float(raw)
                except ValueError as exc:
                    raise ValueError(f'Linha {line}: {feature} não é numérico.') from exc
                if not math.isfinite(number) or number <= 0:
                    raise ValueError(f'Linha {line}: {feature} deve ser positivo e finito.')
                values.append(number)
            ids.append(subject)
            labels.append(diagnosis)
            rows.append(values)
    if len(ids) != len(set(ids)):
        raise ValueError('Participante repetido: ID_ESNA deve ser único.')
    counts = Counter(labels)
    if len(counts) < 2 or min(counts.values()) < 10:
        raise ValueError('Exigidas pelo menos duas classes e 10 participantes por classe.')
    return np.array(rows), np.array(labels), ids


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


def evaluate(y, prediction, classes):
    return {
        'accuracy': float(accuracy_score(y, prediction)),
        'balanced_accuracy': float(balanced_accuracy_score(y, prediction)),
        'macro_f1': float(f1_score(y, prediction, average='macro', zero_division=0)),
        'confusion_matrix': confusion_matrix(y, prediction, labels=classes).tolist(),
        'per_class': classification_report(y, prediction, labels=classes,
                                            output_dict=True, zero_division=0)}


def analyze(x, y, seed=42):
    train, validation, test = split_indices(y, seed)
    if np.isnan(x[train]).all(axis=0).any():
        raise ValueError('Há coluna sem valores observados no treino.')
    scores = []
    for depth in DEPTHS:
        candidate = make_model(depth, seed).fit(x[train], y[train])
        score = f1_score(y[validation], candidate.predict(x[validation]),
                         average='macro', zero_division=0)
        scores.append({'max_depth': depth, 'validation_macro_f1': float(score)})
    best = max(scores, key=lambda item: item['validation_macro_f1'])
    final_train = np.concatenate([train, validation])
    model = make_model(best['max_depth'], seed).fit(x[final_train], y[final_train])
    baseline = DummyClassifier(strategy='most_frequent').fit(x[final_train], y[final_train])
    classes = sorted(set(y.tolist()))
    return {
        'classes': classes,
        'features': FEATURES,
        'missing_values': {name: int(np.isnan(x[:, j]).sum()) for j, name in enumerate(FEATURES)},
        'partitions': {name: {'n': len(indices), 'classes': dict(Counter(y[indices].tolist()))}
                       for name, indices in [('train', train), ('validation', validation), ('test', test)]},
        'selection': scores,
        'selected_max_depth': best['max_depth'],
        'final_fit_n': len(final_train),
        'tree': evaluate(y[test], model.predict(x[test]), classes),
        'baseline': evaluate(y[test], baseline.predict(x[test]), classes),
        'feature_importance': dict(zip(FEATURES, model['tree'].feature_importances_.tolist()))}


def html_report(result, manifest):
    esc = html.escape
    synthetic_note = ('DADOS SINTÉTICOS: resultados demonstrativos, sem validade clínica.'
                      if manifest['data_kind'] == 'synthetic' else
                      'DADOS REAIS: análise exploratória; desempenho não validado externamente.')
    rows = ''.join(f'<tr><td>{label}</td><td>{result[key]["macro_f1"]:.3f}</td>'
                   f'<td>{result[key]["balanced_accuracy"]:.3f}</td>'
                   f'<td>{result[key]["accuracy"]:.3f}</td></tr>'
                   for label, key in [('Árvore', 'tree'), ('Baseline', 'baseline')])
    header = ''.join(f'<th>{esc(c)}</th>' for c in result['classes'])
    matrix = ''.join('<tr><th>' + esc(c) + '</th>' + ''.join(f'<td>{v}</td>' for v in values) + '</tr>'
                     for c, values in zip(result['classes'], result['tree']['confusion_matrix']))
    importance = ''.join(f'<tr><td>{esc(k)}</td><td>{v:.3f}</td></tr>' for k, v in
                         sorted(result['feature_importance'].items(), key=lambda p: -p[1]))
    config = esc(json.dumps({'partitions': result['partitions'], 'selection': result['selection'],
                             'selected_max_depth': result['selected_max_depth'],
                             'final_fit_n': result['final_fit_n'],
                             'missing_values': result['missing_values']}, ensure_ascii=False, indent=2))
    return f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>NeuroVolumes - relatório</title>
<style>body{{font:17px/1.6 system-ui,sans-serif;max-width:1000px;margin:40px auto;padding:0 24px;color:#183247}}
h1,h2{{line-height:1.2}}.notice{{padding:18px;background:#fff3cd;border-left:5px solid #ad7300}}
table{{border-collapse:collapse;width:100%;margin:20px 0}}td,th{{padding:9px;text-align:left;border-bottom:1px solid #ccd9df}}
th{{background:#edf4f7}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf4f7;padding:18px;font-size:13px}}
@media print{{body{{margin:12px;font-size:12px}}table,pre{{break-inside:avoid}}}}</style>
<h1>NeuroVolumes</h1><p>Classificação exploratória de diagnósticos com volumes cerebrais.</p>
<p class="notice">{synthetic_note}</p>
<h2>Avaliação no teste reservado</h2><p>Macro-F1 pondera igualmente as classes. Acurácia balanceada é a média do recall por classe.</p>
<table><tr><th>Modelo</th><th>Macro-F1</th><th>Acurácia balanceada</th><th>Acurácia</th></tr>{rows}</table>
<h2>Matriz de confusão da árvore</h2><p>Linhas: classe observada. Colunas: classe predita.</p>
<table><tr><th>Observada / Predita</th>{header}</tr>{matrix}</table>
<h2>Importância das variáveis</h2><p>Importância por redução de impureza no modelo ajustado; não representa causalidade ou biomarcador.</p>
<table><tr><th>Variável</th><th>Importância</th></tr>{importance}</table>
<h2>Configuração e partições</h2><p>A seleção usou treino e validação. O modelo final foi reajustado em treino+validação. O teste foi reservado.</p><pre>{config}</pre>
<h2>Limitações</h2><p>Uma divisão amostral, sem intervalo de confiança ou validação externa. Idade, sexo, volume intracraniano, centro e equipamento não são controlados neste protótipo. Não utilizar para decisões clínicas individuais. As categorias não são reinterpretadas automaticamente.</p>
<h2>Manifesto</h2><pre>{esc(json.dumps(manifest, ensure_ascii=False, indent=2))}</pre></html>'''


def run(input_path, output, data_kind, seed=42):
    if data_kind != 'synthetic':
        raise ValueError('Este projeto demonstrativo aceita somente dados sintéticos.')
    output = Path(output)
    if output.exists():
        raise ValueError('Diretório de saída já existe; escolha um novo para preservar resultados.')
    x, y, _ = load_data(input_path)
    result = analyze(x, y, seed)
    manifest = {
        'project': 'NeuroVolumes', 'data_kind': data_kind, 'seed': seed,
        'schema': COLUMNS, 'diagnostic_categories': DIAGNOSES,
        'synthetic_method': 'Independent arbitrary distributions; no fitting to patient values',
        'input_sha256': hashlib.sha256(Path(input_path).read_bytes()).hexdigest(),
        'python': platform.python_version(),
        'versions': {p: importlib.metadata.version(p) for p in ['scikit-learn', 'numpy', 'scipy']},
        'split': 'stratified 60/20/20; final fit train+validation',
        'parameters': {'candidate_depths': DEPTHS, 'selected_max_depth': result['selected_max_depth'],
                       'min_samples_leaf': 3, 'class_weight': 'balanced', 'criterion': 'gini',
                       'imputation': 'median', 'selection_metric': 'macro_f1'},
        'partitions': result['partitions']}
    output.mkdir(parents=True)
    (output / 'metrics.json').write_text(json.dumps({'data_kind': data_kind, **result}, ensure_ascii=False, indent=2), encoding='utf-8')
    (output / 'manifest.yaml').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    (output / 'report.html').write_text(html_report(result, manifest), encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    generator = commands.add_parser('generate', help='Gerar base sintética demonstrativa')
    generator.add_argument('--output', type=Path, required=True)
    generator.add_argument('--seed', type=int, default=42)
    generator.add_argument('--per-class', type=int, default=60)
    runner = commands.add_parser('run', help='Executar classificação e produzir relatório')
    runner.add_argument('--input', type=Path, required=True)
    runner.add_argument('--output', type=Path, required=True)
    runner.add_argument('--seed', type=int, default=42)
    runner.add_argument('--data-kind', choices=['synthetic'], default='synthetic')
    args = parser.parse_args()
    try:
        if args.command == 'generate':
            synthetic(args.output, args.seed, args.per_class)
        else:
            result = run(args.input, args.output, args.data_kind, args.seed)
            print(json.dumps({'data_kind': args.data_kind, 'macro_f1': result['tree']['macro_f1'],
                              'baseline_macro_f1': result['baseline']['macro_f1']}, ensure_ascii=False))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f'Erro: {exc}\n')


if __name__ == '__main__':
    main()
