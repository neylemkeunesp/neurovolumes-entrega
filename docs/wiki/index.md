# Wiki do NeuroAtlas Robust

> Catálogo do material de revisão. A fonte da verdade é `knowledge/regions.yaml` e `docs/specs/project_spec.md`; as páginas são derivadas delas.
> Última atualização: 2026-12-07 | Páginas: 20

## Por sistema funcional

> O agrupamento segue `functional_systems.region_ids` da base de conhecimento.

**Sistema límbico**

- [Amígdala](entities/amygdala.md)
- [Hipocampo](entities/hippocampus.md)

**Gânglios da base**

- [Núcleo accumbens](entities/nucleus-accumbens.md)
- [Núcleo caudado](entities/caudate.md)
- [Putâmen](entities/putamen.md)

**Sistema talâmico**

- [Tálamo](entities/thalamus.md)

**Estrutura pendente de verificação**

- [Pallidum (mapeamento não resolvido)](entities/pallidum.md)

## Condições

- [ADHD (transtorno do déficit de atenção e hiperatividade)](conditions/adhd.md) — O que é, o que a base registra e o que não foi conferido.
- [Esquizofrenia (entidade da literatura)](conditions/esquizofrenia.md) — Entidade da literatura, com a ressalva de não equivalência com NA_Psychosis.
- [Doença de Huntington](conditions/huntington.md) — Descrição e a única referência que sustenta a condição no caudado.
- [Rótulos do conjunto de dados](conditions/rotulos-do-conjunto.md) — Os cinco rótulos preservados literalmente e as regras que os protegem.
- [Transtorno bipolar](conditions/transtorno-bipolar.md) — Descrição, claims verificadas e o que a literatura não mostra.

## Entidades (regiões)

- [Amígdala](entities/amygdala.md) — colunas de origem, funções, condições e referências verificadas
- [Núcleo caudado](entities/caudate.md) — colunas de origem, funções, condições e referências verificadas
- [Hipocampo](entities/hippocampus.md) — colunas de origem, funções, condições e referências verificadas
- [Núcleo accumbens](entities/nucleus-accumbens.md) — colunas de origem, funções, condições e referências verificadas
- [unresolved — provável globo pálido, pendente de verificação documental](entities/pallidum.md) — colunas de origem, funções, condições e referências verificadas
- [Putâmen](entities/putamen.md) — colunas de origem, funções, condições e referências verificadas
- [Tálamo](entities/thalamus.md) — colunas de origem, funções, condições e referências verificadas

## Conceitos

- [Critério de estabilidade](concepts/criterio-de-estabilidade.md) — Trecho literal da spec §9.3: definições, limiares e consequências.
- [Mapeamento canônico](concepts/mapeamento-canonico.md) — Vocabulário de mapping_status e a decisão sobre Lpal/Rpal.
- [Método de auditoria](concepts/metodo-de-auditoria.md) — Partições, baseline, ablação e o relatório em quatro camadas, em trechos literais da spec.
- [Proteção de dados e entrega](concepts/protecao-de-dados.md) — Regras de entrega e proteção de dados, do harness e da spec.
- [Sistemas funcionais](concepts/sistemas-funcionais.md) — Os quatro sistemas pré-especificados e a regra de agregação com estatísticas de treino.

- [Limites de medição](concepts/limites-de-medicao.md) — confiabilidade da segmentação automática: ICC por estrutura, viés entre plataformas e versões do FreeSurfer.

## Comparações

- [Literatura por condição](comparisons/literatura-por-condicao.md) — O que a base registra por condição, e o que a literatura não mostra.

## Fontes

- [Fontes verificadas](raw/verified-sources.md) — O que foi conferido em cada fonte, e o que ficou sem conferir.

## Convenções

- [SCHEMA.md](SCHEMA.md) — estrutura, frontmatter, taxonomia de tags e política de atualização
- [log.md](log.md) — registro cronológico de ações
