# Schema da wiki

## Domínio

Revisão neuroanatômica e método de auditoria do projeto **NeuroAtlas Robust**: as sete
regiões subcorticais, os sistemas funcionais, as condições da literatura com o que cada uma
registra, e as regras de especificação e proteção de dados que restringem a interpretação.

## Fonte da verdade

As páginas são **derivadas**. Não edite uma página para corrigir um fato: corrija a fonte e
regenere.

| Página | Fonte |
|---|---|
| `entities/*.md` | `knowledge/regions.yaml` → `regions` |
| `conditions/*.md` | capítulos de revisão verificados + `related_conditions` do `regions.yaml` |
| `concepts/sistemas-funcionais.md` | `knowledge/regions.yaml` → `functional_systems` + spec §6.3 |
| `concepts/criterio-de-estabilidade.md` | `docs/specs/project_spec.md` §9.3 (trecho literal) |
| `concepts/metodo-de-auditoria.md` | `docs/specs/project_spec.md` §8, §9.1–9.2, §10.3 e §11 (trechos literais) |
| `concepts/protecao-de-dados.md` | `AGENTS.md` (trecho literal) + spec §3 |
| `concepts/limites-de-medicao.md` | literatura de confiabilidade verificada (não citada pelo `regions.yaml`) |
| `comparisons/literatura-por-condicao.md` | `knowledge/regions.yaml` → `references` |
| `raw/verified-sources.md` | registro de verificação das fontes, incluindo as usadas só pela wiki |

## Estrutura

```
docs/wiki/
├── SCHEMA.md      # este arquivo
├── index.md       # catálogo por tipo
├── log.md         # registro cronológico, somente acréscimo
├── entities/      # uma página por região
├── conditions/    # uma página por condição da literatura + rótulos do conjunto
├── concepts/      # sistemas, método, mapeamento, proteção de dados
├── comparisons/   # literatura por condição
└── raw/           # fontes verificadas (imutável: só leitura)
```

`index.md`, `log.md` e `SCHEMA.md` são de navegação e não levam frontmatter. Todas as demais
páginas levam.

## Convenções

- Nomes de arquivo em minúsculas, com hífen, sem espaços (`nucleus-accumbens.md`).
- Links **relativos em Markdown**, não `[[wikilinks]]`: a wiki vai junto na entrega do
  repositório e precisa renderizar no GitHub e em qualquer editor, não só no Obsidian.
- Cada página tem no mínimo dois links de saída.
- Ao atualizar uma página, atualize `updated`.
- Toda página nova entra no `index.md` e gera uma entrada no `log.md`.
- Nunca escreva dados de participantes reais em nenhuma página.

## Frontmatter

```yaml
---
title: Título da página
created: AAAA-MM-DD
updated: AAAA-MM-DD
type: entity | concept | comparison | summary
tags: [da taxonomia abaixo]
sources: [caminhos relativos ou URLs]
---
```

## Taxonomia de tags

Toda tag usada precisa estar nesta lista; tag nova entra aqui antes de ser usada.

- **Anatomia:** `regiao`, `sistema-funcional`
- **Mapeamento:** `mapeamento`, `mapeamento-nao-resolvido`
- **Condições:** `condicao`, `rotulo-do-conjunto`
- **Método:** `metodo`, `auditoria`, `estabilidade`
- **Literatura:** `literatura`, `meta-analise`
- **Dados e entrega:** `protecao-de-dados`, `entrega`

## Limiares de página

- **Criar página** quando a entidade é uma região da base de conhecimento, uma condição citada
  em `related_conditions`, ou um conceito que a spec define explicitamente.
- **Não criar página** para menção passageira, estrutura não verificada ou assunto fora do
  domínio.
- **Dividir** páginas acima de ~200 linhas.

## Política de atualização

1. Verifique a data das fontes: informação mais recente prevalece.
2. Se houver contradição real, registre as duas posições com data e fonte, e marque
   `contradictions:` no frontmatter.
3. Claims não conferidas permanecem marcadas como não conferidas — nunca são promovidas a
   fato por repetição.
4. Toda alteração de fonte ou de spec exige regenerar as páginas derivadas e acrescentar
   entrada no `log.md`.
5. Descrição clínica só entra com fonte; o projeto não define nem reinterpreta os rótulos do
   conjunto de dados como entidades clínicas.
