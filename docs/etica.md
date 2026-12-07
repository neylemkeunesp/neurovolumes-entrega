# Ética, privacidade e limites

## Dados sintéticos

Toda análise, teste, relatório e demonstração do NeuroAtlas Robust utiliza dados gerados artificialmente. Somente nomes de colunas, classes e estrutura tabular são preservados. Registros, prevalências, distribuições e relações com doenças não são copiados da base real.

Os efeitos plantados nos cenários são Truths de teste do simulador. Não são estimativas de pacientes e não podem ser usados para confirmar achados publicados.

## Proteção de participantes

Nenhum CSV real deve ser adicionado ao código, testes, examples, relatórios, vídeos, packages de entrega ou novos commits. O prefixo `SYN-` é apenas uma proteção operacional; ele não comprova anonimização. O modo real deve ser rejeitado pela demonstração.

Este repositório foi criado sem histórico anterior: nenhum commit contém dados de participantes reais. O repositório anterior, privado, contém versões com a base real e não deve ser publicado nem usado como base de entrega. O pacote final não deve incluir diretórios restritos nem arquivos sem rastreio com dados reais.

## Interpretação

Resultados sintéticos não Establishing:

- validade clínica ou diagnóstica;
- biomarcadores;
- causalidade;
- mecanismos de doença;
- eficácia de tratamento;
- prevalência ou risco populacional.

Literatura será usada como contexto e formulação de hipóteses, não como validação da base sintética. As quatro camadas — verdade do simulador, observação computacional, contexto da literatura e conclusão permitida — devem permanecer separadas.

## Equidade e limitações

O pipeline não controla centro de aquisição, scanner, protocolo, medicamentos, comorbidades, escolaridade ou todos os fatores de confusão. Variáveis demográficas não entram no modelo principal. Análises com covariáveis, se futures, serão exploratórias, ajustadas e explicitamente interpretadas.

Não reinterpretar `NA_Psychosis` como esquizofrenia. Não usar as codificações demonstrativas dos campos auxiliares como dicionário clínico validado. Não fazer recomendação individual a partir de qualquer saída.

## Transparência

O relatório deve indicar dados sintéticos, cenário, seed, parâmetros, partições, métricas, limitações e referências. Comandos realmente executados e resultados observados devem ser registrados em `docs/validacao.md`; verificações não executadas não devem ser declaradas.
