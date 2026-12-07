# NeuroVolumes: desenvolvimento assistido por IA com dados sintéticos

## Contexto e objetivo
Projeto demonstrativo na trilha de Pesquisa. A finalidade é mostrar como ferramentas de IA apoiam a construção de um artefato científico funcional, da especificação aos testes e à apresentação. Uma exploração histórica de volumes cerebrais fornece o contexto; nenhum resultado clínico será reproduzido ou reivindicado.
O problema é transformar uma análise interativa em um fluxo explícito e verificável, documentando entradas, particionamento, avaliação e condições de reprodução.

## Dados e método
Preservar os nomes das 22 colunas e as categorias ADHD_Pure, BD, Control, NA_Psychosis, Psychotic_Depression. Identificadores, valores e frequências são artificiais. O gerador não copia registros ou estatísticas da fonte. A demonstração padrão contém 300 participantes fictícios.
O pipeline usa 14 volumes regionais para classificar Diagnosis_Main, separa treino/validação/teste, seleciona uma árvore de decisão e compara seu desempenho com um baseline. ID, ICV e campos demográficos não são preditores. As saídas são HTML, JSON e manifesto.

## IA e produtos
A IA auxilia planejamento, especificação, código, testes e documentação. A árvore supervisionada também exemplifica IA como componente local. O portfólio inclui spec, AGENTS.md, skill, CLI, gerador, testes pytest, dependências, relatório, manifesto e roteiro de 7min30s.

## Conclusão
Os critérios são execução funcional, testes aprovados e documentação transparente. O vídeo ainda deve ser gravado. Recuperar, adaptar ou analisar uma base real não é necessário para concluir a atividade.
Os resultados refletem regras artificiais e não demonstram biomarcadores, eficácia clínica ou efeitos de doenças.
