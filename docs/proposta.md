# NeuroAtlas Robust: proposta de projeto final

## Trilha

**Pesquisa.** O projeto desenvolve um pipeline científico local para avaliar a estabilidade de sinais neuroanatômicos em uma base sintética demonstrativa. A contribuição é sobretudo metodológica: mostrar como uma análise exploratória pode ser transformada em um procedimento verificável, sensível ao domínio e honesto quanto aos limites da evidência.

## Problema e pergunta científica

Uma análise apoiada em uma única partição pode produzir uma árvore de decisão aparentemente informativa e uma variável aparentemente importante. A variabilidade entre partições, a dependência do modelo e a ausência de um baseline, contudo, podem sustentar interpretações frágeis.

A pergunta que orienta o projeto é:

> Quais sinais entre volumes bilaterais de regiões subcorticais permanecem estáveis entre classes diagnósticas, partições e configurações de modelo, e como esses sinais devem ser interpretados à luz da anatomia funcional e da literatura?

A entrada principal será um CSV sintético com 22 colunas e os nomes originais das regiões. O alvo será `Diagnosis_Main`. As categorias `ADHD_Pure`, `BD`, `Control`, `NA_Psychosis` e `Psychotic_Depression` serão preservadas literalmente, sem reinterpretar `NA_Psychosis` como esquizofrenia.

## Abordagem B+C

O projeto combinará dois componentes:

1. **Laboratório reproduzível de análise assistida por IA:** especificação, geração de dados, validação, preprocessamento, modelagem, relatório, testes e documentação serão desenvolvidos com apoio de agentes de IA sob regras explícitas de escopo e proteção de dados.
2. **Auditoria de robustez:** em vez de apresentar apenas a melhor árvore, o pipeline repetirá partições estratificadas e registrará a distribuição das métricas, a comparação com um classificador majoritário, a frequência de seleção das variáveis, a variabilidade dos rankings e os efeitos de ablação de regiões e variáveis.

Uma variável será discutida como sinal estável somente quando houver evidência convergente de seleção repetida, desempenho acima do baseline, persistência sob ablação e compatibilidade com uma hipótese neuroanatômica previamente registrada.

## Camada de conhecimento da área

O relatório ligará as colunas de volumes a uma base de conhecimento versionada, contendo:

- nome canônico e colunas de origem;
- hemisfério e sistema funcional;
- funções principais descritas em fontes anatômicas;
- condições potencialmente relacionadas, com tipo de evidência e escopo;
- referências bibliográficas;
- status de verificação do mapeamento entre rótulos abreviados e estruturas canônicas.

O mapeamento de `Lpal` e `Rpal` será tratado como **provisório até verificação documental**, pois a abreviação da fonte não deve ser expandida apenas por inferência. A base de conhecimento orientará hipóteses e a leitura dos resultados, mas não será usada para provar causalidade, diagnóstico ou validade clínica.

Também serão especificadas variáveis derivadas justificáveis: normalização pelo volume intracraniano, assimetria relativa bilateral `(R-L)/média(R,L)`, resumos por sistema funcional após padronização e indicadores de consistência entre hemisférios.

## Dados sintéticos e cenários

O gerador produzirá cenários explícitos e reproduzíveis:

1. **Nulo:** sem efeito de classe; espera-se desempenho próximo do baseline.
2. **Sinal fraco:** pequenos efeitos plantados para testar a sensibilidade do método.
3. **Confundido:** efeitos plantados correlacionados a variáveis de ruído para testar normalização e regras de exclusão.

Os efeitos plantados serão verdades do simulador, não estimativas de pacientes. A literatura será usada apenas como contexto e para formular hipóteses. Recuperar um efeito plantado valida o funcionamento do software, mas não confirma a publicação de origem.

## Uso de IA

A IA atua como **ferramenta de desenvolvimento** no planejamento, implementação, refatoração, geração de testes, diagnóstico de falhas e documentação. Também atua como **componente local da solução**, por meio de árvores de decisão usadas na auditoria de estabilidade. A execução do pipeline será local e não utilizará LLMs nem enviará dados a APIs.

## Ética e limites

Todos os exemplos, testes, relatórios e demonstrações usarão dados sintéticos. Não será necessário incluir dados reais para concluir a atividade. Resultados sintéticos serão rotulados como demonstrativos e não sustentarão alegações clínicas, biomarcadores, causalidade ou desempenho clínico. O arquivo real previamente tratado fora da versão corrente permanece fora do pacote de entrega e não será incorporado a novos commits.

## Artefatos esperados

- especificação executável em `docs/specs/project_spec.md`;
- instruções para agentes em `AGENTS.md`;
- skill de revisão científica em `.agents/skills/revisao-cientifica/SKILL.md`;
- base de conhecimento neuroanatômico versionada;
- pipeline Python funcional e CLI;
- testes pytest com fixtures sintéticas;
- relatório HTML, métricas JSON, tabelas de estabilidade e manifesto YAML;
- README, dependências, documentação de IA, ética, validação e roteiro do vídeo de 4 a 8 minutos.

## Critério de sucesso

O projeto será considerado concluído quando a demonstração completa puder ser executada a partir de dados gerados do zero, produzir saídas auditáveis, passar nos testes e demonstrar que suas conclusões distinguem corretamente verdade do simulador, observação computacional, contexto da literatura e conclusão permitida.
