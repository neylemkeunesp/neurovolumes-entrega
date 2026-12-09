# NeuroVolumes - demonstração de desenvolvimento assistido por IA

Projeto final na trilha de Pesquisa. O objetivo é demonstrar como ferramentas de IA ajudam a construir um pipeline que analisaria volumes cerebrais: especificação, instruções para agentes, código funcional, testes e documentação.
**Todas as análises e demonstrações usam dados sintéticos. Não é necessário analisar a base real para concluir a atividade.**

## Executar
Python 3.12, PowerShell, dentro desta pasta:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe neurovolumes.py run --input data/synthetic_demo.csv --output outputs/minha-execucao
Start-Process outputs/minha-execucao/report.html
```
Escolha um diretório novo a cada execução, ou use `--force` para substituir o destino indicado. No Linux/macOS, use .venv/bin/python.

Os três cenários sintéticos, com ausências MCAR:
```powershell
.\.venv\Scripts\python.exe neurovolumes.py generate --scenario null --output data/null.csv --seed 42 --missing-vol 0.05 --missing-demo 0.03
.\.venv\Scripts\python.exe neurovolumes.py run --input data/null.csv --scenario null --output outputs/null-run
```
Cenários aceitos: `null`, `weak` (padrão do gerador) e `confounded`. O gerador funciona sem o arquivo original e grava `data/<nome>.csv.meta.json` com os efeitos plantados e a declaração de que não são achados clínicos. A CLI aceita apenas modo synthetic, que é o padrão.

## Esquema preservado
`ID_ESNA`, `ICV`, `Laccumb`, `Lamyg`, `Lcaud`, `Lhippo`, `Lpal`, `Lput`, `Lthal`, `Ramyg`, `Raccumb`, `Rcaud`, `Rhippo`, `Rpal`, `Rput`, `Rthal`, `Age`, `Gender (1-Male)`, `Handedness (1-Right)`, `PBM_Comorbid_Control`, `Years_Education`, `Diagnosis_Main`.
Categorias: **ADHD_Pure, BD, Control, NA_Psychosis, Psychotic_Depression**. Campos vazios da fonte não são categoria; NA_Psychosis não é renomeada.
A base padrão tem 300 participantes artificiais, 60 por classe. Valores, IDs SYN-, frequências e relações entre variáveis são inventados pelo gerador, sem cópia ou ajuste aos valores reais. O equilíbrio das classes e as codificações auxiliares são escolhas didáticas.

## Análise demonstrativa
Usar os 14 volumes regionais como preditores. ID, ICV e demografia ficam fora do modelo. 30 repetições com partições estratificadas 60/20/20 e `seed_r = seed_base + r`; seleção de profundidade 2, 3 ou 5 na validação; folha mínima 3; pesos balanceados; semente base 42. Imputação, padronização e seleção ajustadas apenas no treino. Reajuste em treino+validação e avaliação no teste reservado contra um preditor de chance (`DummyClassifier(strategy="uniform")`).

O resultado é reportado como distribuição, nunca como a melhor partição: mediana, quartis, extremos e desvio padrão de macro-F1, acurácia balanceada e acurácia. A estabilidade de seleção conta as variáveis que aparecem como nó de divisão na árvore final de cada repetição, e uma região só é marcada como estável quando cumpre simultaneamente os quatro critérios de §9.3. Cada execução compara essas frequências com um nulo por permutação de rótulos (`--permutations`, padrão 20), que preserva as variáveis e as marginais de classe; ver §16.3 da spec. A ablação leave-one-region-out e leave-one-feature-out testa se o sinal depende de uma única região. As configurações secundárias de §6 (`icv_norm`, `asymmetry`, `systems`) são reportadas com `config=<nome>` e não entram nos limiares.

Artefatos: `report.html`, `metrics.json`, `stability.csv`, `ablation.csv`, `confusion_matrix.csv` e `manifest.yaml`. Nenhum resultado constitui evidência clínica.

## Portfólio
| Requisito | Arquivo |
|---|---|
| Contexto e proposta | docs/proposta.md |
| Objetivo, entradas, processamento, saídas, erros e aceite | docs/specs/project_spec.md |
| Harness e proteção de dados | AGENTS.md |
| Skill de revisão | .agents/skills/revisao-cientifica/SKILL.md |
| IA como ferramenta e componente | docs/uso_de_ia.md |
| Testes pytest | tests/ |
| Dependências e reprodutibilidade | requirements.txt; examples/demo/manifest.yaml |
| Ética e limites | docs/etica.md |
| Evidência de execução | docs/validacao.md; examples/demo/ |
| Base de conhecimento e wiki | knowledge/regions.yaml; docs/wiki/index.md |
| Artefatos de uma execução | examples/demo/ (metrics.json, stability.csv, ablation.csv, confusion_matrix.csv, manifest.yaml, report.html) |
| Vídeo de 4 a 8 minutos | docs/video/pitch_neurovolumes.mp4 (6min53s, narração do autor); roteiro em docs/roteiro_video.md |
| Licença | LICENSE (GNU GPL v3) |

## Dados e histórico
A versão atual contém somente CSV sintético rastreado. **Este repositório foi criado sem histórico: nenhum commit contém dados reais.** O repositório anterior, privado, contém a base real e não deve ser tornado público. O pacote demonstrativo não inclui arquivos reais.

## Licença
Copyright (C) 2026 Ney Lemke. Distribuído sob a **GNU General Public License v3** (GPL-3.0-only);
o texto completo está em `LICENSE`. A licença cobre código, documentação, base de conhecimento,
wiki e os CSV sintéticos gerados por este repositório.
