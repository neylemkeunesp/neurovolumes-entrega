---
title: Proteção de dados e entrega
created: 2026-12-07
updated: 2026-12-07
type: concept
tags: [protecao-de-dados, entrega]
sources: [../../AGENTS.md, ../../specs/project_spec.md]
---

# Proteção de dados e entrega

Trecho literal de `AGENTS.md` — a fonte da verdade é o harness.

- Este repositório foi criado sem histórico: nenhum commit contém dados de participantes reais.
- Nunca copie `fernanda1.csv`, `conversa_neurovolumes.md` ou qualquer arquivo de `data/restricted` para este repositório ou para o pacote de entrega.
- O repositório anterior, privado, contém a base real e não deve ser publicado nem usado como base de entrega.
- Antes de publicar, confirme que não há arquivos sem rastreio com dados reais na árvore de trabalho.

## Regras complementares da spec

- somente dados sintéticos em código, testes, exemplos, relatórios e vídeo;
- o gerador não lê a base real nem estima distribuições de pacientes;
- `NA_Psychosis` permanece literal e nunca é reinterpretado como esquizofrenia;
- o prefixo `SYN-` é proteção operacional, não prova de anonimização.

## Ligações

- [Critério de estabilidade](criterio-de-estabilidade.md)
- [Mapeamento canônico](mapeamento-canonico.md)
- [Fontes verificadas](../raw/verified-sources.md)
