# Especificação: NeuroVolumes demonstrativo

## Objetivo e problema
Demonstrar como IA auxilia a especificação, implementação, testes e documentação de um projeto que analisaria volumes cerebrais. O foco é o desenvolvimento verificável, não resultados clínicos. Trilha de Pesquisa.

## Entradas
CSV UTF-8 com 22 colunas: `ID_ESNA`, `ICV`, `Laccumb`, `Lamyg`, `Lcaud`, `Lhippo`, `Lpal`, `Lput`, `Lthal`, `Ramyg`, `Raccumb`, `Rcaud`, `Rhippo`, `Rpal`, `Rput`, `Rthal`, `Age`, `Gender (1-Male)`, `Handedness (1-Right)`, `PBM_Comorbid_Control`, `Years_Education`, `Diagnosis_Main`.
Categorias preservadas literalmente: ADHD_Pure, BD, Control, NA_Psychosis, Psychotic_Depression. Valor vazio não é uma sexta categoria. Não reinterpretar NA_Psychosis como esquizofrenia.
Todos os valores são artificiais; IDs únicos começam por SYN-. O gerador não lê o arquivo real nem estima distribuições de pacientes. Padrão: 60 linhas por classe, 300 no total. Frequências e codificações auxiliares são escolhas didáticas, não reprodução da fonte.

## Processamento
Validar esquema, unicidade de ID, categoria, volumes positivos e finitos. Valores vazios nos volumes são imputados; pelo menos duas classes e dez linhas por classe. Usar os 14 volumes regionais como preditores e Diagnosis_Main como alvo. ID, ICV e campos demográficos são preservados na tabela, mas excluídos do modelo.
Divisão estratificada 60/20/20 e semente 42. Imputação por mediana ajustada no treino durante a seleção. Árvore com profundidades 2, 3 ou 5, folha mínima 3, pesos balanceados e Gini. Escolher pela macro-F1 na validação (empate favorece menor profundidade), reajustar em treino+validação e avaliar no teste reservado. Comparar com DummyClassifier most_frequent.

## Saídas
report.html, metrics.json e manifest.yaml (JSON compatível com YAML 1.2). Incluir macro-F1, acurácia balanceada, acurácia, matriz de confusão, importâncias e métricas por classe no JSON. Manifesto com checksum, versões, semente, esquema, categorias e parâmetros. Identificar todos os resultados como sintéticos. Não exportar modelos ou registros individuais.

## Casos de erro
Arquivo ausente/vazio, esquema incorreto, linha irregular, ID/alvo vazio, ID sem SYN-, diagnóstico desconhecido, ID duplicado, volume inválido, classe insuficiente, coluna vazia no treino ou saída existente. Mensagem clara e retorno não zero. Modo real é rejeitado. Prefixo SYN- é proteção operacional, não prova de anonimização; usar o gerador.

## Critérios de aceite
1. Gerar dados sem acesso ao original e preservar as 22 colunas e cinco categorias.
2. Executar a demonstração completa com 300 participantes fictícios e gerar as três saídas.
3. Rejeitar entradas inválidas e modo real.
4. Separar participantes entre partições e ajustar imputação sem usar teste.
5. Reproduzir métricas com a mesma entrada, semente e ambiente.
6. Passar testes pytest com dados sintéticos.
7. Incluir README, requirements.txt, AGENTS.md, skill, registro de IA e roteiro de 4 a 8 minutos.
Não há meta de acurácia. Aplicar a pacientes reais está fora do escopo.
