---
title: Critério de estabilidade
created: 2026-12-07
updated: 2026-12-07
type: concept
tags: [auditoria, estabilidade, metodo]
sources: [../../specs/project_spec.md]
---

# Critério de estabilidade

Trecho literal de `docs/specs/project_spec.md` §9.3 — a fonte da verdade é a spec; esta página não a reinterpreta.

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

## Ligações

- [Sistemas funcionais](sistemas-funcionais.md)
- [Mapeamento canônico](mapeamento-canonico.md)
- [Proteção de dados](protecao-de-dados.md)
