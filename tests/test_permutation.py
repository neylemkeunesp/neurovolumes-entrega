"""§16.3: nulo por permutação da frequência de seleção."""
import numpy as np

from neurovolumes import FEATURES, permutation_null, run_repetitions, selection_frequency


def planted_table(seed=7, per_class=20):
    """A primeira variável prediz a classe; as demais são ruído independente."""
    rng = np.random.default_rng(seed)
    labels = ['A'] * per_class + ['B'] * per_class + ['C'] * per_class
    y = np.array(labels)
    x = rng.normal(size=(len(labels), len(FEATURES)))
    code = np.array([{'A': 0.0, 'B': 10.0, 'C': 20.0}[label] for label in labels])
    x[:, 0] = code + rng.normal(scale=0.1, size=len(labels))
    return x, y


def test_null_is_deterministic_by_seed():
    x, y = planted_table()
    first = permutation_null(x, y, seed_base=42, repetitions=5, permutations=3, names=FEATURES)
    second = permutation_null(x, y, seed_base=42, repetitions=5, permutations=3, names=FEATURES)
    assert first == second


def test_null_depends_on_the_seed_base():
    x, y = planted_table()
    first = permutation_null(x, y, 42, 5, 3, FEATURES)
    second = permutation_null(x, y, 43, 5, 3, FEATURES)
    assert first != second


def test_null_reports_every_feature_with_valid_values():
    x, y = planted_table()
    null = permutation_null(x, y, 42, 5, 3, FEATURES)
    assert set(null) == set(FEATURES)
    for entry in null.values():
        assert len(entry['null_values']) == 3
        assert all(0.0 <= value <= 1.0 for value in entry['null_values'])
        assert entry['null_max'] == max(entry['null_values'])
        assert entry['null_mean'] <= entry['null_max'] + 1e-12


def test_null_is_not_degenerate_without_signal():
    """Mesmo sem sinal a árvore seleciona variáveis: é o mecanismo descrito em §16.3."""
    x, y = planted_table()
    null = permutation_null(x, y, 42, 5, 3, FEATURES)
    assert max(entry['null_mean'] for entry in null.values()) > 0.0


def test_planted_feature_exceeds_its_null():
    x, y = planted_table()
    observed, _ = selection_frequency(run_repetitions(x, y, 42, 10, FEATURES), FEATURES)
    null = permutation_null(x, y, 42, 10, 5, FEATURES)
    target = FEATURES[0]
    assert observed[target] == 1.0
    assert observed[target] > null[target]['null_max']
    assert null[target]['null_mean'] < 0.8
