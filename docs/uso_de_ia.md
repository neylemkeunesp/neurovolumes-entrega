# Uso de IA

## Finalidade

Este projeto demonstra desenvolvimento de software científico assistido por IA. A IA é usada como ferramenta de engenharia e, no pipeline analítico, como componente local de classificação por árvore de decisão.

## IA como ferramenta de desenvolvimento

As agentes de IA auxiliam:

1. leitura do enunciado e recuperação dos requisitos;
2. formulação da pergunta científica e do escopo;
3. especificação de entradas, processamento, saídas, erros e critérios de aceite;
4. planejamento modular e implementação do pipeline;
5. geração e refatoração de testes;
6. diagnóstico de falhas de validação;
7. organização da base de conhecimento neuroanatômico;
8. produção de documentação, relatório e roteiro do pitch.

O uso da IA não constitui revisão científica independente. A validação do código e das afirmações continua sendo responsabilidade do aluno, e toda execução deve ser conferida por comandos reais.

## IA como componente

A árvore de decisão é um modelo de machine learning supervisionado local. Ela é treinada e avaliada em 30 repetições de partições estratificadas 60/20/20 (profundidade escolhida na validação, reajuste em treino+validação, avaliação no teste reservado) e comparada com um preditor de chance (`DummyClassifier(strategy="uniform")`). A auditoria de estabilidade está implementada: frequência de seleção na árvore final, ablação leave-one-region-out e leave-one-feature-out, e as variáveis derivadas de §6 como configurações secundárias. O componente não é um LLM e não realiza chamada remota durante a análise.

## Separação epistêmica

A especificação prevê que o relatório e a documentação distingam as camadas abaixo. O relatório atual ainda não as apresenta separadamente:

- **verdade do simulador:** efeitos e relações deliberadamente inseridos pelo gerador;
- **observação computacional:** métricas e estabilidade obtidas pelo pipeline;
- **contexto da literatura:** anatomia, função e achados publicados;
- **conclusão permitida:** interpretação estritamente delimitada ao cenário sintético.

Recuperar um efeito plantado demonstra que o método detecta o sinal de teste; não confirma o estudo que motivou o cenário. Importância de uma variável em uma árvore não prova causalidade, biomarcador ou utilidade diagnóstica.

## Transparência e limites

- As ferramentas de IA podem cometer erros de código, citação e interpretação; por isso, comandos, saídas e fontes são verificados.
- A IA não deve inventar tamanho amostral, aprovação ética, proveniência, desempenho ou consenso científico.
- Referências devem ser recuperadas de fontes identificáveis; conhecimento sem fonte deve ser marcado como não verificado.
- O mapeamento de rótulos abreviados para estruturas canônicas deve permanecer provisório até que a proveniência seja documentada.
- A execução analítica será local. Nenhum dado de participante real deve ser enviado a API de IA.
