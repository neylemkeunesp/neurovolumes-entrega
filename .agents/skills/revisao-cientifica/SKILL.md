---
name: revisao-cientifica
description: Revisar a execução, a robustez e a interpretação do NeuroAtlas Robust.
---

1. Leia `docs/proposta.md`, `docs/specs/project_spec.md` e `knowledge/regions.yaml`.
2. Confira tipo de dados, cenário, checksum SHA-256, seed, partições, versões e parâmetros no manifesto.
3. Inspecione código e testes: ID, target e campos demográficos não podem entrar no modelo principal; imputação, normalização e seleção não podem usar o conjunto de teste.
4. Confirme que as repetições são estratificadas, disjuntas dentro de cada repetição e que o baseline foi avaliado em todas.
5. Verifique distribuição das métricas, frequência de seleção, variabilidade dos ranks e resultados de leave-one-region-out, e confira os limiares de `docs/specs/project_spec.md` §9.3 (0,60; 80% das repetições; Δ ≥ 0,02); não avalie pela melhor árvore.
6. Confirme a separação explícita entre verdade do simulador, observação computacional, contexto da literatura e conclusão permitida.
7. Para toda função, condição ou afirmação neuroanatômica, verifique a referência e o status do mapeamento canônico. `Lpal`/`Rpal` devem permanecer com `mapping_status: unresolved`.
8. Se a base for sintética, trate métricas e efeitos plantados exclusivamente como verificação do software. Não infira biomarcadores, causalidade, diagnóstico ou desempenho clínico.
9. Registre verificações realmente executadas, falhas e limitações. Não declare testes ou validações que não executou.
