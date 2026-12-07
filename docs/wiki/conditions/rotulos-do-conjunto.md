---
title: Rótulos do conjunto de dados
created: 2026-12-07
updated: 2026-12-07
type: concept
tags: [rotulo-do-conjunto, protecao-de-dados]
sources: [../../specs/project_spec.md, ../../AGENTS.md]
---

# Rótulos do conjunto de dados

As cinco classes do CSV sintético são preservadas **literalmente** e nunca são reescritas:

| Rótulo | Correspondência na literatura da base |
|---|---|
| `ADHD_Pure` | nenhuma equivalência assumida; a base cita literatura de ADHD |
| `BD` | nenhuma equivalência assumida; a base cita literatura de transtorno bipolar |
| `Control` | classe de referência do gerador; nenhum significado clínico é asserted |
| `NA_Psychosis` | **não é esquizofrenia**; o projeto proíbe essa equivalência |
| `Psychotic_Depression` | nenhuma descrição na base; rótulo preservado como rótulo |

## Regras

- Os rótulos vêm do conjunto de dados original e são preservados como rótulos, não como diagnósticos.
- O projeto **não** descreve `NA_Psychosis` nem `Psychotic_Depression` como entidades clínicas: não há fonte que os defina, e inventar uma definição violaria a regra 3 do §5.
- `NA_Psychosis` nunca é reinterpretado como esquizofrenia (spec §3, `AGENTS.md`, `literature_policy` da base).
- O gerador sintético usa 60 participantes por classe e **não** copia prevalências da base real.
- Resultados sintéticos não sustentam alegações clínicas, biomarcadores, causalidade ou desempenho clínico.

## Ligações

- [Esquizofrenia (entidade da literatura)](esquizofrenia.md)
- [ADHD](adhd.md)
- [Transtorno bipolar](transtorno-bipolar.md)
- [Proteção de dados](../concepts/protecao-de-dados.md)
- [Fontes verificadas](../raw/verified-sources.md)
