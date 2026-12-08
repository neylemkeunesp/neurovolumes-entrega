# Instruções para agentes

Leia `docs/proposta.md` e `docs/specs/project_spec.md` antes de alterar o projeto. Este é um pipeline local de pesquisa e ensino, sem uso diagnóstico individual.

## Escopo

- Implemente o NeuroAtlas Robust conforme a especificação: dados sintéticos, três cenários, auditoria de robustez, base neuroanatômica e relatório em quatro camadas epistêmicas.
- Preserve os nomes das 22 colunas e as cinco classes exatamente como definidos na spec.
- Use somente dados sintéticos em código, testes, exemplos, relatórios e vídeos.
- Não copie registros, prevalências, distribuições ou estatísticas de uma base real. O gerador não pode ler `fernanda1.csv` nem `data/restricted`.
- O arquivo real previamente tratado fora da versão corrente do Git e não deve ser adicionado a novos commits, packages ou artefatos.
- O prefixo `SYN-` é proteção operacional, não prova de anonimização. O modo real deve ser rejeitado.
- Não reinterpretar `NA_Psychosis` como esquizofrenia.

## Neuroanatomia e literatura

- Use a base de conhecimento em `knowledge/regions.yaml` como fonte estruturada do mapeamento e do contexto.
- Separe `source_columns` de `canonical_name`. Mantenha `Lpal`/`Rpal` com `mapping_status: unresolved` até verificação documental.
- Não invente funções, relações com doenças, tamanho amostral, aprovação ética, origem dos dados, consenso científico ou performance.
- Toda afirmação anatômica ou clínica deve estar ligada a uma referência identificável e qualificada quanto ao escopo e ao tipo de evidência.
- Literatura motiva hipóteses e interpreta o relatório; ela não valida resultados sintéticos nem comprova causalidade.

## Pipelines e vazamento

- Ajuste imputação, normalização, padronização, feature engineering e seleção de hiperparâmetros somente com dados de treino.
- Particione participantes por repetição, estratificando por classe. Nunca reutilize um participante entre partições da mesma repetição.
- Selecione a profundidade na validação; reajuste o modelo escolhido em treino+validação e avalie no teste da repetição.
- Considere selecionada apenas a variável que aparece como nó de divisão na árvore final da repetição (reajustada em treino+validação); a árvore usada para escolher a profundidade não conta.
- Compare o modelo com `DummyClassifier(strategy="uniform", random_state=seed_r)` em todas as repetições.
- Não apresente a melhor partição ou a melhor árvore como achado principal. Reporte distribuição, dispersão e estabilidade.
- Trate frequência de seleção e importance como propriedades do modelo, nunca como causalidade ou biomarcador.

## Componentes de robustez

- Implemente os cenários `null`, `weak` e `confounded` com parâmetros, seeds e verdade do simulador explícitos.
- Registre por repetição: macro-F1, acurácia balanceada, acurácia, métricas por classe, matriz de confusão e diferença contra o baseline.
- Produza e versione os schemas de `report.html`, `metrics.json`, `stability.csv`, `ablation.csv`, `confusion_matrix.csv` e `manifest.yaml`, com a coluna `config` em `stability.csv` e `ablation.csv`.
- Execute leave-one-region-out e implemente leave-one-feature-out quando aplicável.
- Aplique os limiares pré-especificados em `docs/specs/project_spec.md` §9.3 (0,60; 80% das repetições; Δ ≥ 0,02); não os altere depois de observar os resultados.

## Relatório e comunicação

- O relatório deve separar: verdade do simulador, observação computacional, contexto da literatura e conclusão permitida.
- Identifique visivelmente todos os resultados como sintéticos e não reproduza achados clínicos como se fossem válidos.
- Explique a anatomia e as funções em linguagem acessível, sem sugerir que uma região isolada explica uma doença.
- Mantenha o pitch entre 4 e 8 minutos e enquadre a contribuição como método de auditoria e desenvolvimento assistido por IA, não como ferramenta revolucionária de ML.

## Qualidade e reprodutibilidade

- Antes de considerar uma alteração validada, execute `python -m pytest -q` e a demonstração documentada.
- Use saídas novas para não sobrescrever evidência anterior: caminho novo ou `--force`.
- Registre comandos realmente executados, versões, seed, checksum e resultados observados em `docs/validacao.md`.
- Atualize `requirements.txt` quando houver dependência nova e mantenha o ambiente reproduzível.
- Consulte `.agents/skills/revisao-cientifica/SKILL.md` para a revisão final.

## Entrega e proteção de dados

- Este repositório foi criado sem histórico: nenhum commit contém dados de participantes reais.
- Nunca copie `fernanda1.csv`, `conversa_neurovolumes.md` ou qualquer arquivo de `data/restricted` para este repositório ou para o pacote de entrega.
- O repositório anterior, privado, contém a base real e não deve ser publicado nem usado como base de entrega.
- Antes de publicar, confirme que não há arquivos sem rastreio com dados reais na árvore de trabalho.
