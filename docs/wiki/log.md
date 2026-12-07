# Log da wiki

> Registro cronológico, somente acréscimo. Formato: `## [AAAA-MM-DD] ação | assunto`.

## [2026-12-07] create | Wiki do NeuroAtlas Robust
- Domínio: revisão neuroanatômica e método de auditoria do projeto NeuroAtlas Robust
- Criadas 7 páginas de entidade a partir de `knowledge/regions.yaml`
- Criadas 4 páginas de conceito, 1 de comparação e 1 de fontes
- Criados `SCHEMA.md`, `index.md` e `log.md`
- Fontes da verdade: `knowledge/regions.yaml`, `docs/specs/project_spec.md`, `AGENTS.md`

## [2026-12-07] update | Método de auditoria e índice por sistema funcional
- Criada `concepts/metodo-de-auditoria.md` com trechos literais da spec §8, §9.1–9.2, §10.3 e §11
- `index.md` ganhou a seção **Por sistema funcional**, agrupada por `functional_systems.region_ids`
- Regeneradas as 7 páginas de entidade: o sistema funcional agora vem de `functional_systems.region_ids`, e o pallidum aparece como **Estrutura pendente de verificação** em vez de Gânglios da base

## [2026-12-07] update | Fontes específicas por região
- Adicionadas ao `regions.yaml` as fontes funcionais específicas de hipocampo (NBK482171), amígdala (NBK537102) e caudado (NBK557407), com claims conferidas no texto dos capítulos
- Regeneradas as 7 páginas de entidade e `raw/verified-sources.md`
- Registrado que a frase do capítulo do caudado sobre Parkinson, TOC e esquizofrenia não foi incorporada às condições do cartão

## [2026-12-07] create | Páginas de condição
- Criadas `conditions/adhd.md`, `transtorno-bipolar.md`, `esquizofrenia.md` e `huntington.md`, com descrições sourced de capítulos do StatPearls lidos via web_extract
- Criada `conditions/rotulos-do-conjunto.md`, que registra os cinco rótulos preservados literalmente e proíbe a equivalência entre `NA_Psychosis` e esquizofrenia
- `raw/verified-sources.md` recebeu as quatro fontes e a nota de escopo da leitura
- `SCHEMA.md` atualizado: diretório `conditions/`, linha de fonte e tags `condicao` e `rotulo-do-conjunto`

## [2026-12-07] update | Condições do caudado
- O caudado ganha Parkinson disease, Dementia, Obsessive-compulsive disorder e Schizophrenia, sustentadas pelo capítulo de revisão do caudado (NBK557407), com a ressalva de que é afirmação de revisão e não achado volumétrico
- Regeneradas as páginas de entidade, a comparação e as páginas de condição; a auditoria de condições foi ampliada com sinônimos EN→PT-BR e continua sem pendências

## [2026-12-07] create | Limites de medição
- Criada `concepts/limites-de-medicao.md` com a literatura de confiabilidade de segmentação automática: ICC por estrutura (amígdala 0,6; tálamo e caudado 0,9; > 0,83 para tálamo, caudado, putâmen, hipocampo e pallidum no mesmo scanner), queda entre plataformas (0,527–0,953), variabilidade entre sessões < 2,3–4,3% e incompatibilidade entre versões do FreeSurfer para pallidum e putamen
- Registrado que accumbens e amígdala, duas das sete regiões da base, estão entre as de pior confiabilidade, e que a base não registra scanner, sequência, versão de software nem site
- `raw/verified-sources.md` ganhou a seção de fontes usadas apenas pela wiki
