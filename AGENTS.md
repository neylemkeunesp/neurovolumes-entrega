# Instruções para agentes

Leia docs/specs/project_spec.md antes de alterar o código. Este projeto é uma ferramenta de pesquisa e ensino, sem uso diagnóstico individual.

- Use somente dados sintéticos nos testes, exemplos e demonstrações públicas.
- Escopo atual: apenas dados sintéticos em análises, testes, exemplos, relatórios e vídeos. Preservar somente nomes das 22 colunas e cinco categorias da fonte. Não copiar registros nem estimar distribuições da base real. data/restricted é local e ignorado; não adicionar ao Git. O histórico privado contém o arquivo previamente autorizado e não deve ser tornado público.
- Não invente resultados, tamanho amostral, aprovação ética, origem da base ou desempenho clínico. Identifique os resultados sintéticos em todos os relatórios.
- Separe treino, validação e teste por participante; rejeite identificadores repetidos. Ajuste imputação e modelo apenas no treino durante a seleção. O teste não participa da escolha dos hiperparâmetros.
- Registre configuração, semente, versões, checksum da entrada e distribuição das classes. Não registre linhas individuais nos relatórios.
- Preserve o escopo: CSV tabular, classificação multiclasse, árvore de decisão, baseline e relatório agregado. Não adicione APIs remotas, diagnóstico clínico ou publicação automática.
- Execute `python -m pytest -q` e a demonstração documentada antes de considerar uma alteração validada.
- Consulte `.agents/skills/revisao-cientifica/SKILL.md` para revisar resultados.
