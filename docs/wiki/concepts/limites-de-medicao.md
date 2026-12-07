---
title: Limites de medição
created: 2026-12-07
updated: 2026-12-07
type: concept
tags: [metodo, literatura, auditoria]
sources: [../raw/verified-sources.md]
---

# Limites de medição

Os volumes da base não são leituras diretas do cérebro: são estimativas de uma segmentação
automática sobre uma imagem de ressonância. Esta página registra o que a literatura mostra
sobre a confiabilidade dessas estimativas — e o que isso implica para o projeto.

## Repetibilidade no mesmo scanner

- **Morey et al. 2010** ([PMID 20162602](https://pubmed.ncbi.nlm.nih.gov/20162602/), Human Brain
  Mapping): 23 participantes, com sessões no mesmo dia e em dias diferentes. A confiabilidade
  variou muito entre estruturas: **amígdala ICC = 0,6**, contra **tálamo e caudado ICC = 0,9**.
  Os padrões foram semelhantes para FSL/FIRST e FreeSurfer, e a confiabilidade dependeu do
  volume da estrutura, da razão volume/área de superfície, do intervalo entre scans e do
  método de segmentação.
- **FIRST, 2013** ([PMID 22815187](https://pubmed.ncbi.nlm.nih.gov/22815187/)): 190 exames de 87
  sujeitos. Tálamo, caudado, putâmen, hipocampo e globo pálido foram segmentados de forma
  confiável no mesmo scanner (**ICC > 0,83**). **Accumbens e amígdala foram considerados não
  confiáveis**, dentro e entre plataformas.
- **NeuroImage 2009** ([PMID 19233293](https://pubmed.ncbi.nlm.nih.gov/19233293/)): a
  variabilidade entre sessões em dias diferentes, no mesmo scanner, foi **menor que 4,3%** no
  grupo idoso e **menor que 2,3%** no grupo jovem, para hipocampo, tálamo, caudado, putâmen,
  ventrículos laterais e volume intracraniano total. Dentro do mesmo scanner, as medidas foram
  pouco afetadas por média de aquisições, correção de B1, sequência, upgrade de scanner e atlas.

## Entre plataformas, campos e versões de software

- **Entre plataformas** (PMID 22815187): a confiabilidade cai para **0,527 < ICC < 0,953**; os
  valores abaixo de 0,7 se devem a diferenças sistemáticas entre plataformas ou à baixa
  confiabilidade do hipocampo entre bobinas de 8 e de 1 canal.
- **Entre fabricantes e campos** (PMID 19233293): Siemens Sonata vs GE Signa e 1,5T vs 3T
  introduzem **viés de volume**, com variância comparável à intra-scanner — ou seja, o problema
  é deslocamento sistemático, não ruído maior. Os próprios autores marcam os resultados dos
  grupos jovens como preliminares.
- **Entre versões do FreeSurfer** ([PMID 36437735](https://pubmed.ncbi.nlm.nih.gov/36437735/),
  Human Brain Mapping 2023): versões não são equivalentes. **Pallidum e putamen** têm baixa
  compatibilidade entre v5.3 e v6.0; v7.1 é compatível com v6.0. Diferenças de versão chegam a
  alterar resultados de análises subsequentes, e correção de efeito de lote só resolve parte do
  problema quando os sites usam versões diferentes.

## O que isso significa para o NeuroAtlas Robust

1. **Duas das sete regiões da base estão entre as piores.** Accumbens e amígdala são
   justamente as estruturas de menor confiabilidade nos dois estudos de repetibilidade. Se o
   gerador sintético plantar efeitos ali, o método de auditoria precisa mostrar que não está
   apenas reproduzindo ruído de segmentação.
2. **O ruído de medição e os efeitos de grupo são da mesma ordem.** A variabilidade entre
   sessões ficou abaixo de 2,3–4,3%. Comparar esse número com os efeitos que a base cita
   (d ≈ −0,25 a −0,46) exige converter Cohen's d em diferença percentual, o que depende do
   desvio-padrão de cada estrutura — **que a base não registra**. É uma limitação real, não uma
   conclusão.
3. **Viés entre plataformas não se corrige com amostra maior.** Requer harmonização ou
   covariável de site. O `regions.yaml` não registra scanner, sequência, versão do software nem
   site: **não é possível saber se o conjunto original mistura plataformas ou versões**.
4. **A incompatibilidade entre versões reforça a cautela com `Lpal`/`Rpal`.** Além da
   proveniência do rótulo, há a proveniência do processamento — pallidum e putamen são
   justamente as estruturas cujo volume muda entre versões do FreeSurfer.

## O que o projeto já faz a respeito

- A spec trata a normalização por ICV como configuração secundária e exige ajuste apenas no
  treino (§6.1, §8).
- As 30 repetições, o baseline majoritário e a ablação (§8, §9, §10.3) são a resposta
  metodológica ao ruído — e é por isso que o relatório deve mostrar distribuição, nunca a
  melhor partição.
- A proibição de biomarcador e de validade clínica (§3) é coerente com o fato de os efeitos
  serem de grupo e se sobreporem muito entre indivíduos.

## Ligações

- [Critério de estabilidade](criterio-de-estabilidade.md)
- [Método de auditoria](metodo-de-auditoria.md)
- [Literatura por condição](../comparisons/literatura-por-condicao.md)
- [Fontes verificadas](../raw/verified-sources.md)
