# Especificação: NeuroAtlas Robust

## 1. Objetivo e problema

Construir um pipeline local e reproduzível que audite a estabilidade de sinais neuroanatômicos em classificação multiclasse, usando exclusivamente dados sintéticos na demonstração. O problema tratado é a fragilidade de análises baseadas em uma única partição ou em uma única árvore. O escopo é de pesquisa e ensino; não haverá uso diagnóstico individual.

## 2. Perguntas

### 2.1 Pergunta principal

Quais sinais entre volumes bilaterais de regiões subcorticais permanecem estáveis entre classes diagnósticas, partições e configurações de modelo, e como esses sinais devem ser interpretados à luz da anatomia funcional e da literatura?

### 2.2 Perguntas secundárias

1. Uma região permanece útil quando removida do conjunto de preditores?
2. A assimetria relativa acrescenta informação estável além dos volumes bilaterais?
3. A estabilidade da seleção depende da profundidade ou do modelo?
4. O desempenho supera de modo reproduzível o classificador majoritário?
5. As variáveis demográficas são preditores ou apenas confundidores?

## 3. Escopo e fora de escopo

### Incluído

- CSV tabular UTF-8;
- cinco classes preservadas literalmente;
- volumes regionais bilaterais como preditores primários;
- variáveis derivadas justificadas pela neuroanatomia;
- partições estratificadas repetidas;
- árvores de decisão e baseline majoritário;
- métricas de desempenho, estabilidade e ablação;
- base de conhecimento neuroanatômico e literatura de contexto;
- relatório HTML e saídas estruturadas;
- testes e execução reproduzível.

### Excluído

- dados reais de participantes no código, testes, exemplos, relatórios ou vídeo;
- diagnóstico individual, prognóstico ou recomendação clínica;
- inferência causal;
- alegação de biomarcador;
- validação externa ou replicação clínica;
- APIs de IA durante a execução;
- publicação automática ou deployment;
- renomeação de `NA_Psychosis` para esquizofrenia.

## 4. Contrato de dados

### 4.1 Esquema

O CSV terá exatamente 22 colunas:

`ID_ESNA`, `ICV`, `Laccumb`, `Lamyg`, `Lcaud`, `Lhippo`, `Lpal`, `Lput`, `Lthal`, `Ramyg`, `Raccumb`, `Rcaud`, `Rhippo`, `Rpal`, `Rput`, `Rthal`, `Age`, `Gender (1-Male)`, `Handedness (1-Right)`, `PBM_Comorbid_Control`, `Years_Education`, `Diagnosis_Main`.

### 4.2 Classes

As únicas classes aceitas serão `ADHD_Pure`, `BD`, `Control`, `NA_Psychosis` e `Psychotic_Depression`. Valores vazios não formam classe. Os rótulos não serão reescritos.

### 4.3 Preditores primários

Os 14 volumes regionais: `Laccumb`, `Lamyg`, `Lcaud`, `Lhippo`, `Lpal`, `Lput`, `Lthal`, `Ramyg`, `Raccumb`, `Rcaud`, `Rhippo`, `Rpal`, `Rput` e `Rthal`.

`ID_ESNA` e `Diagnosis_Main` não serão preditores. `ICV`, `Age`, `Gender (1-Male)`, `Handedness (1-Right)`, `PBM_Comorbid_Control` e `Years_Education` serão preservados na tabela, mas não serão preditores do modelo principal. A inclusão de covariáveis será tratada em uma análise exploratória separada, nunca implícita no modelo pré-especificado.

### 4.4 Dados sintéticos

- IDs únicos com prefixo `SYN-`;
- 300 participantes por padrão, 60 por classe;
- valores, frequências, relações e efeitos plantados inventados para teste de software;
- o gerador não lerá a base real nem estimará distribuições de pacientes;
- valores ausentes serão introduzidos de forma controlada e documentada;
- o cenário será explicitado em todos os manifestos e relatórios.

## 5. Base de conhecimento neuroanatômico

Uma base YAML versionada registrará, para cada região:

```yaml
- id: region_id
  source_columns: [LeftColumn, RightColumn]
  canonical_name: verified name or unresolved
  mapping_status: verified | provisional | unresolved
  functional_system: limbic | basal_ganglia | thalamic | other
  primary_functions: []
  related_conditions: []
  references:
    - url: https://...
      evidence_type: review | meta-analysis
      scope: structural | functional
      claim: ""
```

Regras:

1. `source_columns` e `canonical_name` são campos distintos;
2. `Lpal`/`Rpal` permanecem provisionais até verificação documental;
3. cada afirmação de função ou doença deve possuir uma referência;
4. a literatura é contexto, não validação da base sintética;
5. funções principais não devem ser convertidas em alegações causais.

## 6. Variáveis derivadas

As transformações serão executadas dentro do pipeline de treino e nunca antes da partição.

### 6.1 Normalização intracraniana

Para cada volume regional `V`:

`V_norm = V / ICV * 1000`.

A normalização será testada como alternativa ao modelo com volumes brutos, não assumida como superior.

### 6.2 Assimetria relativa

Para o par bilateral `(L,R)`:

`asymmetry = (R - L) / mean(R, L)`.

A assimetria usa a média como denominador para evitar a instabilidade de razões com denominadores pequenos. O sinal e o valor absoluto serão registrados.

### 6.3 Resumo por sistema funcional

Os constituintes de cada sistema serão padronizados antes da média. Os sistemas serão pré-especificados na base de conhecimento. Nenhum agrupamento será criado retroativamente a partir dos resultados do modelo.

### 6.4 Correlação bilateral

A correlação de Pearson entre `L` e `R` será um indicador de consistência hemisférica, não uma variável preditora no modelo principal.

## 7. Cenários sintéticos

### 7.1 Nulo

Nenhum efeito de classe. O baseline define o desempenho esperado.

### 7.2 Sinal fraco

Pequenos efeitos plantados em regiões previamente implicadas na literatura. Os tamanhos e sentidos serão parâmetros didáticos, não estimativas clínicas.

### 7.3 Confundido

Efeitos plantados parcialmente correlacionados a idade, `ICV` ou lateralidade. O cenário testará a robustez às regras de exclusão e normalização.

O manifesto deverá conter o nome do cenário, seed, parâmetros plantados e a declaração de que os efeitos não são achados clínicos.

## 8. Partições e prevenção de vazamento

- partição estratificada;
- número de repetições: 30 por padrão;
- em cada repetição: 60% treino, 20% validação e 20% teste;
- participantes não podem aparecer em mais de uma partição dentro de uma repetição;
- imputação, normalização, padronização e seleção de hiperparâmetros serão ajustados somente no treino durante a seleção;
- hiperparâmetros serão escolhidos na validação;
- o modelo final de cada repetição será reajustado no treino+validação e avaliado no teste da repetição;
- resultados serão reportados como distribuição, não como a melhor partição.

## 9. Modelos e baseline

### 9.1 Modelo principal

Árvore de decisão com `class_weight="balanced"`, `min_samples_leaf=3`, Gini e profundidades candidatas 2, 3 e 5.

### 9.2 Baseline

`DummyClassifier(strategy="most_frequent")`, ajustado na mesma partição de treino do modelo correspondente.

### 9.3 Critério de estabilidade

Uma variável `v` terá frequência de seleção:

`selection_frequency(v) = selected_in_repetitions / total_repetitions`.

Uma região será marcada como estável somente quando:

1. `selection_frequency` cumprir limiar pré-especificado de 0,60;
2. o modelo superar o baseline em critério pré-especificado em ao menos 80% das repetições;
3. a região permanecer útil sob leave-one-region-out;
4. a hipótese anatômica associada estiver registrada na base de conhecimento.

Importância de variável é dependente do modelo e não representa causalidade.

## 10. Métricas e saídas

### 10.1 Métricas por repetição

- macro-F1;
- acurácia balanceada;
- acurácia;
- métricas por classe;
- matriz de confusão;
- diferença em macro-F1 contra o baseline.

### 10.2 Resumos

- mediana;
- primeiro e terceiro quartis;
- mínimo e máximo;
- desvio padrão;
- distribuição de frequências de seleção e ranks.

### 10.3 Ablação

- leave-one-region-out;
- leave-one-feature-out quando aplicável;
- variação de macro-F1 e seleção após remoção.

### 10.4 Artefatos

O pipeline produzirá:

- `report.html`;
- `metrics.json`;
- `stability.csv`;
- `ablation.csv`;
- `confusion_matrix.csv`;
- `manifest.yaml`.

O `manifest.yaml` será JSON compatível com YAML 1.2 e conterá checksum da entrada, seed, cenário, esquema, classes, partições, parâmetros, versões e timestamp.

## 11. Relatório

O relatório deve separar visual e textualmente:

1. **Verdade do simulador:** efeitos plantados e parâmetros;
2. **Observação computacional:** métricas, estabilidade e ablação;
3. **Contexto da literatura:** anatomia, função e achados publicados;
4. **Conclusão permitida:** interpretação limitada ao cenário sintético.

Também deve incluir cartões neuroanatômicos com nome canônico ou status provisório, sistema funcional, funções, condições relacionadas e referências.

## 12. Casos de erro

O pipeline deve falhar com mensagem clara e código de saída não zero para:

- arquivo ausente, vazio ou ilegível;
- esquema ausente, extra, duplicado ou incorreto;
- linha irregular;
- ID ou target vazio;
- ID duplicado;
- ID sem `SYN-` no modo sintético;
- classe desconhecida;
- volume não numérico, não finito ou não positivo;
- classe com menos de 10 registros;
- coluna de preditor sem observações no treino;
- diretório de saída já existente;
- cenário desconhecido;
- tentativa de modo real na demonstração.

## 13. IA como ferramenta e componente

### Ferramenta

A IA será usada no planejamento, implementação, refatoração, geração de testes, diagnóstico e documentação. O harness deve limitar o escopo e proteger dados.

### Componente

O componente de IA será a árvore de decisão local usada na auditoria. Não haverá LLM na execução analítica nem chamada remota.

## 14. Reprodução e verificação

Comandos mínimos:

```bash
python -m pytest -q
python neurovolumes.py generate --scenario null --output data/null.csv --seed 42
python neurovolumes.py run --input data/null.csv --scenario null --output outputs/null-run
```

Os testes cobrirão, no mínimo:

- esquema e classes;
- IDs duplicados e inválidos;
- volumes inválidos;
- valores ausentes;
- partições disjuntas e estratificadas;
- imputação ajustada apenas no treino;
- reprodutibilidade;
- rejeição do modo real;
- cenários nulos, fracos e confundidos;
- cálculo da frequência de seleção;
- leave-one-region-out;
- separação das quatro camadas de interpretação;
- presença e conteúdo das saídas.

## 15. Critérios de aceite

1. Todos os testes pytest passam com fixtures sintéticas.
2. Os três cenários executam do zero, sem acesso à base real.
3. O relatório contém métricas, baseline, estabilidade, ablação e contexto neuroanatômico.
4. O manifesto registra todos os parâmetros e checksums necessários à reprodução.
5. Nenhum arquivo de participante real é adicionado ao pacote ou a novos commits.
6. O texto nunca apresenta efeito plantado, importância de variável ou desempenho sintético como biomarcador, causalidade ou validade clínica.
7. `NA_Psychosis` permanece literal.
8. O mapeamento canônico de abreviações não verificadas permanece marcado como provisório.
9. O artefato funciona como demonstração de desenvolvimento científico assistido por IA.
10. O pitch de 4 a 8 minutos explica problema, spec, harness, IA, testes, reprodutibilidade e ética.
