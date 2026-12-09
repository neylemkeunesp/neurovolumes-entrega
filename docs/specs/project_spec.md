# Especificação: NeuroAtlas Robust

## 1. Objetivo e problema

Construir um pipeline local e reproduzível que audite a estabilidade de sinais neuroanatômicos em classificação multiclasse, usando exclusivamente dados sintéticos na demonstração. O problema tratado é a fragilidade de análises baseadas em uma única partição ou em uma única árvore. O escopo é de pesquisa e ensino; não haverá uso diagnóstico individual.

## 2. Perguntas

### 2.1 Pergunta principal

Quais sinais entre volumes bilaterais de regiões subcorticais permanecem estáveis entre classes diagnósticas, partições e configurações de modelo, e como esses sinais devem ser interpretados à luz da anatomia funcional e da literatura?

### 2.2 Perguntas secundárias

1. O sinal permanece acima do baseline quando uma região é removida do conjunto de preditores (leave-one-region-out)?
2. A assimetria relativa acrescenta informação estável além dos volumes bilaterais?
3. A estabilidade da seleção depende da profundidade ou do modelo?
4. O desempenho supera de modo reproduzível um preditor de chance?
5. As variáveis demográficas são preditores ou apenas confundidores?

## 3. Escopo e fora de escopo

### Incluído

- CSV tabular UTF-8;
- cinco classes preservadas literalmente;
- volumes regionais bilaterais como preditores primários;
- variáveis derivadas justificadas pela neuroanatomia;
- partições estratificadas repetidas;
- árvores de decisão e baseline de chance;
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

- IDs únicos com prefixo `SYN-` e opacos: o identificador não pode codificar classe, ordem de geração ou qualquer informação do alvo;
- 300 participantes por padrão, 60 por classe;
- valores, frequências, relações e efeitos plantados inventados para teste de software;
- o gerador não lerá a base real nem estimará distribuições de pacientes;
- valores ausentes introduzidos de forma controlada: por padrão 5% das células das 14 colunas de volume e 3% das células demográficas, por mecanismo MCAR (ausência independente do valor e da classe), com os parâmetros `--missing-vol` e `--missing-demo` (`0` desliga);
- a base de referência versionada (`data/synthetic_demo.csv`) foi gerada com `--missing-vol 0 --missing-demo 0` e não contém ausentes;
- o cenário será explicitado em todos os manifestos e relatórios.

## 5. Base de conhecimento neuroanatômico

Uma base YAML versionada (`knowledge/regions.yaml`), com as chaves de topo `schema_version`, `project`, `scope`, `regions`, `functional_systems` e `literature_policy`, registrará para cada região:

```yaml
- id: region_id
  source_columns: [LeftColumn, RightColumn]
  canonical_name: verified name or unresolved
  mapping_status: verified | provisional | unresolved
  functional_system: limbic | basal_ganglia | thalamic | unresolved | other
  primary_functions: []
  related_conditions: []
  references:
    - url: https://...
      evidence_type: review | meta-analysis | mega-analysis | primary
      scope: structural | functional
      claim: ""
      accessed: AAAA-MM
  caveat: ""           # opcional
  hypothesis_note: ""  # opcional
```

Regras:

1. `source_columns` e `canonical_name` são campos distintos;
2. `provisional` é reservado a regiões com nome canônico registrado e ainda não confirmado na fonte; `Lpal`/`Rpal` permanecem `unresolved` até verificação documental;
3. cada afirmação de função ou doença deve possuir uma referência;
4. a literatura é contexto, não validação da base sintética;
5. funções principais não devem ser convertidas em alegações causais;
6. `evidence_type` segue o termo que o próprio artigo emprega: use `meta-analysis` quando o artigo se descreve como meta-análise, incluindo as análises prospectivas de consórcio do ENIGMA, e reserve `mega-analysis` para estudos de consórcio com dados individuais agrupados que não se autodescrevem como meta-análise;
7. `accessed` registra o mês em que a fonte foi conferida; `hypothesis_note` registra uma hipótese a testar, nunca um achado.

## 6. Variáveis derivadas

As transformações serão executadas dentro do pipeline de treino e nunca antes da partição.

### 6.1 Normalização intracraniana

Para cada volume regional `V`:

`V_norm = V / ICV * 1000`.

A normalização será testada como alternativa ao modelo com volumes brutos, não assumida como superior. O modelo principal usa os 14 volumes brutos (§4.3); a configuração normalizada é secundária, identificada como `config=icv_norm` nas saídas, e não entra nos limiares de §9.3.

### 6.2 Assimetria relativa

Para o par bilateral `(L,R)`:

`asymmetry = (R - L) / mean(R, L)`.

A assimetria usa a média como denominador para evitar a instabilidade de razões com denominadores pequenos. O sinal e o valor absoluto serão registrados.

### 6.3 Resumo por sistema funcional

Cada volume regional é padronizado com a média e o desvio-padrão calculados apenas no conjunto de treino da repetição (`z = (V − média_treino) / desvio_treino`), e o resumo do sistema é a média dos z-scores das regiões que o compõem. Sistemas com uma única região são idênticos à região e não acrescentam informação. Os sistemas serão pré-especificados na base de conhecimento; nenhum agrupamento será criado retroativamente a partir dos resultados do modelo. Regiões com `mapping_status: unresolved` ficam fora de qualquer resumo de sistema.

### 6.4 Correlação bilateral

A correlação de Pearson entre `L` e `R` será um indicador de consistência hemisférica, não uma variável preditora no modelo principal.

As variáveis derivadas de §6.1–6.4 entram apenas em análises de sensibilidade, sempre identificadas por `config` nas saídas; o modelo principal e os limiares de §9.3 usam exclusivamente os 14 volumes brutos.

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
- cada repetição `r` (0 a 29) usa `seed_r = seed_base + r` para a partição e para o modelo; `seed_base` é o valor de `--seed`;
- o manifesto registra `seed_base`, `repetitions` e a lista de `seeds`;
- participantes não podem aparecer em mais de uma partição dentro de uma repetição;
- imputação, normalização, padronização e seleção de hiperparâmetros serão ajustados somente no treino durante a seleção;
- hiperparâmetros serão escolhidos na validação;
- o modelo final de cada repetição será reajustado no treino+validação e avaliado no teste da repetição;
- resultados serão reportados como distribuição, não como a melhor partição.

## 9. Modelos e baseline

### 9.1 Modelo principal

Árvore de decisão com `class_weight="balanced"`, `min_samples_leaf=3`, Gini e profundidades candidatas 2, 3 e 5.

### 9.2 Baseline

`DummyClassifier(strategy="uniform", random_state=seed_r)`, ajustado na mesma partição de treino do
modelo correspondente. É um preditor de chance: não usa os volumes e sorteia a classe uniformemente.
O desempenho esperado sem sinal é o dele, e não o de um classificador que responde sempre a classe
majoritária.

### 9.3 Critério de estabilidade

Definições pré-especificadas, fixadas antes de observar resultados:

- **Selecionada:** a variável `v` conta como selecionada na repetição `r` quando aparece como nó de divisão na árvore final da repetição `r`, isto é, a árvore reajustada em treino+validação com a profundidade escolhida na validação. A árvore usada para escolher a profundidade não conta.
- **Frequência de seleção:** `selection_frequency(v) = selected_in_repetitions / total_repetitions`, com `total_repetitions = 30`.
- **Vitória sobre o baseline:** `Δ_r = macro_F1(modelo) − macro_F1(baseline) ≥ 0,02` na repetição `r`.
- **Limiares:** `selection_frequency ≥ 0,60`; `Δ_r ≥ 0,02` em ao menos 80% das repetições; ablação leave-one-region-out com `Δ_r ≥ 0,02` em ao menos 80% das repetições para toda região removida.

Uma região será marcada como estável somente quando, simultaneamente:

1. `selection_frequency ≥ 0,60` para as suas duas colunas (L e R); se apenas uma atingir o limiar, a região é registrada como parcialmente estável;
2. o modelo vencer o baseline em ao menos 80% das repetições;
3. o sinal não depender de uma única região: a ablação leave-one-region-out de qualquer região mantiver `Δ_r ≥ 0,02` em ao menos 80% das repetições;
4. a hipótese anatômica associada estiver registrada na base de conhecimento com `mapping_status` diferente de `unresolved`.

Consequências explícitas:

- `Lpal`/`Rpal` ficam fora de qualquer claim de estabilidade enquanto `mapping_status: unresolved`; aparecem nos relatórios apenas como colunas não resolvidas;
- o efeito de ablação por região (`macro_F1 sem a região − macro_F1 completo`) é estatística descritiva, sem limiar de corte;
- as configurações secundárias (§6) são reportadas com `config=<nome>` e não entram nos limiares acima;
- importância de variável é dependente do modelo e não representa causalidade.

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
- distribuição de frequências de seleção e de ranks de importância (rank por redução de impureza dentro de cada repetição; reporta-se a variabilidade dos ranks, não o rank médio).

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

`stability.csv` e `ablation.csv` terão uma coluna `config` identificando a configuração (`raw` para o modelo principal).

O `manifest.yaml` será JSON compatível com YAML 1.2 e conterá `spec_version`, `scenario`, `planted_effects`, `data_kind`, `seed_base`, `repetitions`, `seeds`, `thresholds` (0,60; 0,80; 0,02), `schema`, `diagnostic_categories`, `partitions`, `parameters` (incluindo `permutations`, `permutation_seed` e `permutation_rule`), `input_sha256` (SHA-256 do arquivo de entrada), `python`, `versions` e `timestamp`.

## 11. Relatório

O relatório deve separar visual e textualmente:

1. **Verdade do simulador:** efeitos plantados e parâmetros;
2. **Observação computacional:** métricas, estabilidade e ablação;
3. **Contexto da literatura:** anatomia, função e achados publicados;
4. **Conclusão permitida:** interpretação limitada ao cenário sintético.

Também deve incluir cartões neuroanatômicos com nome canônico ou `mapping_status` explícito, sistema funcional, funções, condições relacionadas e referências.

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

O `run` recusa diretório de saída existente e o `generate` recusa arquivo existente; para reexecutar, use um caminho novo (sufixo de timestamp) ou `--force`, que remove o destino indicado.

## 13. IA como ferramenta e componente

### Ferramenta

A IA será usada no planejamento, implementação, refatoração, geração de testes, diagnóstico e documentação. O harness deve limitar o escopo e proteger dados.

### Componente

O componente de IA será a árvore de decisão local usada na auditoria. Não haverá LLM na execução analítica nem chamada remota.

## 14. Reprodução e verificação

Comandos mínimos (alvo da implementação):

```bash
python -m pytest -q
python neurovolumes.py generate --scenario null --output data/null.csv --seed 42 --missing-vol 0.05 --missing-demo 0.03
python neurovolumes.py run --input data/null.csv --scenario null --output outputs/null-run-$(date +%Y%m%d-%H%M%S)
```

A CLI aceita `--scenario`, `--missing-vol`, `--missing-demo`, `--repetitions`, `--permutations` e `--force`. Sem `--force`, cada execução exige um caminho de saída novo, para não sobrescrever evidência anterior.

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
8. O mapeamento canônico de abreviações não verificadas permanece marcado como `provisional` ou `unresolved`, e `Lpal`/`Rpal` permanecem `unresolved`.
9. O artefato funciona como demonstração de desenvolvimento científico assistido por IA.
10. O pitch de 4 a 8 minutos explica problema, spec, harness, IA, testes, reprodutibilidade e ética.

## 16. Pendências

### 16.1 Baseline de chance em §9.2 (decidido e aplicado)

Observado em 08/12/2026: com o baseline majoritário, o cenário `null` marcava o tálamo como
estável. A árvore obtinha macro-F1 0,216 no `null`, o mesmo que um preditor aleatório uniforme
(0,212), enquanto o baseline majoritário obtinha 0,067 — o critério `Δ ≥ 0,02` era satisfeito sem
nenhum sinal.

**Decisão do responsável, aplicada:** §9.2 passa a usar `DummyClassifier(strategy="uniform",
random_state=seed_r)`. Efeito medido nas 30 repetições:

| Cenário | árvore | baseline de chance | Δ mediano | vitórias | regiões estáveis |
|---|---|---|---|---|---|
| `null` | 0,216 | 0,212 | +0,003 | 0,40 | nenhuma |
| `weak` | 0,223 | 0,212 | +0,011 | 0,40 | nenhuma |
| `confounded` | 0,201 | 0,212 | −0,004 | 0,30 | nenhuma |

O objetivo foi atingido: o cenário `null` deixou de marcar qualquer região como estável. Os
limiares de §9.3 (0,60; 0,80; 0,02) não foram alterados.

### 16.2 O cenário `weak` não é detectável por este método (em aberto)

Com o baseline de chance, nenhum cenário marca região estável — inclusive o `weak`, onde há
efeitos plantados. A macro-F1 da árvore no `weak` (0,223) está 0,007 acima da do `null` (0,216):
os efeitos plantados de 3% a 8%, com ruído de 12% e 60 participantes por classe, não são
detectáveis de forma reproduzível nesta amostra.

Decisão pendente do responsável:

1. **Aumentar os efeitos plantados do gerador.** São parâmetros didáticos, não limiares da spec.
   Com efeitos maiores, o `weak` passaria a demonstrar a recuperação das regiões plantadas, e o
   contraste com o `null` ficaria instrutivo.
2. **Aceitar o resultado.** É honesto: o método se recusa a afirmar estabilidade onde o sinal não
   é detectável, e o `null` funciona como controle negativo.

### 16.3 Frequência de seleção alta sem sinal (medido; critério em aberto)

**Instrumento implementado.** `permutation_null` (§16.3): embaralha os rótulos, preservando as
variáveis e as marginais de classe, e repete o mesmo procedimento das 30 repetições para cada uma
das `P` permutações (`P = 20` por padrão, semente `seed_base + 1000000`). O nulo entra em
`metrics.json`, `stability.csv`, `manifest.yaml` e no relatório, e a regra pré-especificada é:
a frequência observada só conta como evidência se exceder o máximo do nulo — teste unilateral de
permutação, nível `1/(P+1)` ≈ 4,8%.

**Calibração do instrumento.** No cenário `null`, a média das frequências observadas (0,607) cai
dentro da distribuição das médias nulas (0,517 a 0,662; 6 de 20 permutações com média maior ou
igual). O nulo se comporta como rótulos permutados, como deve ser.

**Resultado medido.** Frequência de seleção por variável, 30 repetições:

| Cenário | variáveis acima do nulo | média observada | média nula | permutações com média ≥ observada |
|---|---|---|---|---|
| `null` | 2 de 14 (`Lcaud`, `Rthal`) | 0,607 | 0,575 | 6 de 20 |
| `weak` | 0 de 14 | 0,590 | 0,567 | 7 de 20 |
| `confounded` | 1 de 14 (`Raccumb`) | 0,552 | 0,578 | 14 de 20 |

Duas consequências:

1. **O limiar de 0,60 de §9.3 não é uma barra meaningful.** Sob nenhum sinal, cada variável é
   selecionada em média em 57,5% das repetições, e os máximos por variável chegam a 0,87–1,00.
   O limiar de 0,60 fica na média do comportamento sem sinal.
2. **Os efeitos plantados do `weak` não elevam a frequência de seleção.** Nenhuma variável excede
   o próprio nulo, e a média global é indistinguível da nula (7 de 20). A frequência de seleção
   não carrega informação sobre o sinal plantado neste gerador.

**Decisão pendente do responsável:** substituir o limiar fixo de 0,60 pelo teste de permutação em
§9.3. Efeito medido hoje: nenhum veredito muda, porque o critério 2 já reprova todos os cenários —
mas o critério 1 deixaria de tratar ruído como seleção frequente, o que passaria a importar se os
efeitos plantados forem aumentados (§16.2). Enquanto isso, o nulo é reportado como diagnóstico.
