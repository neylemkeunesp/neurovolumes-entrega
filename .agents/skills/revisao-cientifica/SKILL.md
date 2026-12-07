---
name: revisao-cientifica
description: Revisar a execução e a interpretação do projeto NeuroVolumes.
---

1. Leia docs/specs/project_spec.md e o manifesto da execução.
2. Confira tipo e checksum dos dados, semente, partições e versões.
3. Inspecione código e testes: ID e diagnóstico não podem ser preditores; imputação e seleção não podem usar o teste.
4. Compare macro-F1 e acurácia balanceada com o baseline; examine matriz de confusão e contagens por classe.
5. Se a base for sintética, trate as métricas exclusivamente como verificação do funcionamento. Não infira biomarcadores ou desempenho clínico.
6. Registre verificações realizadas, falhas e limitações. Não declare verificações que não executou.
