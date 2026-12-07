---
title: Mapeamento canônico
created: 2026-12-07
updated: 2026-12-07
type: concept
tags: [mapeamento, mapeamento-nao-resolvido]
sources: [../raw/verified-sources.md, ../../specs/project_spec.md]
---

# Mapeamento canônico

`source_columns` e `canonical_name` são campos distintos: o rótulo abreviado da base de origem nunca é expandido por inferência.

## Vocabulário de `mapping_status`

| Status | Significado |
|---|---|
| `verified` | nome canônico confirmado na fonte |
| `provisional` | nome canônico registrado, ainda não confirmado na fonte |
| `unresolved` | a abreviação não pode ser expandida sem verificar a proveniência da coluna |

## Lpal / Rpal

As colunas `Lpal` e `Rpal` estão com `mapping_status: unresolved` — unresolved — provável globo pálido, pendente de verificação documental. A regra 2 do §5 reserva `provisional` a regiões com nome canônico registrado e ainda não confirmado; por isso o pallidum usa `unresolved`.

Consequências no método:

- a região fica fora de qualquer resumo de sistema funcional;
- fica fora de qualquer claim de estabilidade enquanto `unresolved`;
- aparece nos relatórios apenas como coluna não resolvida.

**Ressalva registrada:** Não expandir o rótulo para uma estrutura canônica sem verificar a proveniência da coluna na base de origem.

**Hipótese registrada:** Se Lpal/Rpal corresponderem ao globo pálido, espera-se aumento de volume na esquizofrenia (d=0,21) e associação positiva com a duração da doença — hipótese a testar, não achado.

## Fonte candidata, ainda não citada

StatPearls, *Neuroanatomy, Globus Pallidus* — https://www.ncbi.nlm.nih.gov/books/NBK557755/ (PMID 32491687). Só entra na base se a proveniência de `Lpal`/`Rpal` for confirmada.

## Ligações

- [Pallidum](../entities/pallidum.md)
- [Sistemas funcionais](sistemas-funcionais.md)
- [Critério de estabilidade](criterio-de-estabilidade.md)
- [Literatura por condição](../comparisons/literatura-por-condicao.md)
