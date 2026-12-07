---
title: Sistemas funcionais
created: 2026-12-07
updated: 2026-12-07
type: concept
tags: [sistema-funcional, metodo]
sources: [../raw/verified-sources.md, ../../specs/project_spec.md]
---

# Sistemas funcionais

Agrupamentos pré-especificados na base de conhecimento. Nenhum agrupamento é criado retroativamente a partir dos resultados do modelo.

| Sistema | Regiões | Agregação |
|---|---|---|
| Sistema límbico | [Amígdala](../entities/amygdala.md), [Hipocampo](../entities/hippocampus.md) | mean of regional z-scores computed with training-set mean and sd (spec §6.3) |
| Gânglios da base | [Núcleo accumbens](../entities/nucleus-accumbens.md), [Núcleo caudado](../entities/caudate.md), [Putâmen](../entities/putamen.md) | mean of regional z-scores computed with training-set mean and sd (spec §6.3) |
| Sistema talâmico | [Tálamo](../entities/thalamus.md) | mean of regional z-scores computed with training-set mean and sd (spec §6.3) |
| Estrutura pendente de verificação | [unresolved](../entities/pallidum.md) | excluded until mapping is verified |

## Regra de agregação (spec §6.3)

Cada volume regional é padronizado com a média e o desvio-padrão calculados **apenas no conjunto de treino da repetição** (`z = (V − média_treino) / desvio_treino`), e o resumo do sistema é a média dos z-scores das regiões que o compõem. Sistemas com uma única região são idênticos à região e não acrescentam informação. Regiões com `mapping_status: unresolved` ficam fora de qualquer resumo de sistema.

## Ligações

- [Mapeamento canônico](mapeamento-canonico.md)
- [Critério de estabilidade](criterio-de-estabilidade.md)
- [Literatura por condição](../comparisons/literatura-por-condicao.md)
- [Fontes verificadas](../raw/verified-sources.md)
