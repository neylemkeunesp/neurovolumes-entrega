---
title: Método de auditoria
created: 2026-12-07
updated: 2026-12-07
type: concept
tags: [metodo, auditoria, estabilidade]
sources: [../../specs/project_spec.md]
---

# Método de auditoria

O método em três movimentos: **repetir** partições estratificadas, **comparar** cada repetição com um baseline ingênuo e **ablar** regiões e variáveis para verificar se o sinal depende de uma única peça. Os blocos abaixo são trechos literais de `docs/specs/project_spec.md`; a numeração é a da spec.

## Partições e prevenção de vazamento (spec §8)

## 8. Partições e prevenção de vazamento

- partição estratificada;
- número de repetições: 30 por padrão;
- em cada repetição: 60% treino, 20% validação e 20% teste;
- cada repetição `r` (0 a 29) usa `seed_r = seed_base + r` para a partição e para o modelo; `seed_base` é o valor de `--seed`;
- o manifesto registra `seed_base`, `repetitions` e a lista de `seeds`;
- participantes não podem aparecer em mais de uma partição dentro de uma repetição;
- imputação, normalização, padronização e seleção de hiperparâmetros serão ajustados somente no treino durante a seleção;
- hiperparâmetros serão escolhidos na validação;
- o modelo final de cada repetição será reajustado no treino+validação e avaliado no teste da repetição;
- resultados serão reportados como distribuição, não como a melhor partição.

## Modelo e baseline (spec §9.1–9.2)

### 9.1 Modelo principal

Árvore de decisão com `class_weight="balanced"`, `min_samples_leaf=3`, Gini e profundidades candidatas 2, 3 e 5.

### 9.2 Baseline

`DummyClassifier(strategy="uniform", random_state=seed_r)`, ajustado na mesma partição de treino do modelo correspondente.

## Ablação (spec §10.3)

### 10.3 Ablação

- leave-one-region-out;
- leave-one-feature-out quando aplicável;
- variação de macro-F1 e seleção após remoção.

## Relatório em quatro camadas (spec §11)

## 11. Relatório

O relatório deve separar visual e textualmente:

1. **Verdade do simulador:** efeitos plantados e parâmetros;
2. **Observação computacional:** métricas, estabilidade e ablação;
3. **Contexto da literatura:** anatomia, função e achados publicados;
4. **Conclusão permitida:** interpretação limitada ao cenário sintético.

Também deve incluir cartões neuroanatômicos com nome canônico ou `mapping_status` explícito, sistema funcional, funções, condições relacionadas e referências.

## Como isso alimenta o critério de estabilidade

A frequência de seleção vem das árvores finais de cada repetição; a vitória sobre o baseline é medida por Δ de macro-F1; e a ablação leave-one-region-out é o teste de que o sinal não depende de uma única região. Os limiares e as definições ficam em [Critério de estabilidade](criterio-de-estabilidade.md).

## Ligações

- [Critério de estabilidade](criterio-de-estabilidade.md)
- [Sistemas funcionais](sistemas-funcionais.md)
- [Proteção de dados](protecao-de-dados.md)
- [Literatura por condição](../comparisons/literatura-por-condicao.md)
