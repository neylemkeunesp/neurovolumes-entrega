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
Escolha um diretório novo a cada execução. No Linux/macOS, use .venv/bin/python. Para gerar outra base:
```powershell
.\.venv\Scripts\python.exe neurovolumes.py generate --output data/outra_base.csv --seed 42 --per-class 60
```
O gerador funciona sem o arquivo original. A CLI aceita apenas modo synthetic, que é o padrão.

## Esquema preservado
`ID_ESNA`, `ICV`, `Laccumb`, `Lamyg`, `Lcaud`, `Lhippo`, `Lpal`, `Lput`, `Lthal`, `Ramyg`, `Raccumb`, `Rcaud`, `Rhippo`, `Rpal`, `Rput`, `Rthal`, `Age`, `Gender (1-Male)`, `Handedness (1-Right)`, `PBM_Comorbid_Control`, `Years_Education`, `Diagnosis_Main`.
Categorias: **ADHD_Pure, BD, Control, NA_Psychosis, Psychotic_Depression**. Campos vazios da fonte não são categoria; NA_Psychosis não é renomeada.
A base padrão tem 300 participantes artificiais, 60 por classe. Valores, IDs SYN-, frequências e relações entre variáveis são inventados pelo gerador, sem cópia ou ajuste aos valores reais. O equilíbrio das classes e as codificações auxiliares são escolhas didáticas.

## Análise demonstrativa
Usar os 14 volumes regionais como preditores. ID, ICV e demografia ficam fora do modelo. Partições estratificadas 60/20/20; seleção de profundidade 2, 3 ou 5 na validação; folha mínima 3; pesos balanceados; semente 42. Imputação aprendida no treino. Reajuste em treino+validação e avaliação no teste reservado contra baseline majoritário. Métricas: macro-F1, acurácia balanceada, acurácia e matriz de confusão. Nenhum resultado constitui evidência clínica.

## Portfólio
| Requisito | Arquivo |
|---|---|
| Contexto e proposta | docs/proposta.md |
| Objetivo, entradas, processamento, saídas, erros e aceite | docs/specs/project_spec.md |
| Harness e proteção de dados | AGENTS.md |
| Skill de revisão | .agents/skills/revisao-cientifica/SKILL.md |
| IA como ferramenta e componente | docs/uso_de_ia.md |
| Testes pytest | tests/test_pipeline.py |
| Dependências e reprodutibilidade | requirements.txt; examples/demo/manifest.yaml |
| Ética e limites | docs/etica.md |
| Evidência de execução | docs/validacao.md; examples/demo/ |
| Vídeo de 4 a 8 minutos | docs/roteiro_video.md (gravação pendente) |

## Dados e histórico
A versão atual contém somente CSV sintético rastreado. O arquivo real previamente enviado foi retirado da versão atual e permanece local em data/restricted, ignorado pelo Git. **Os commits antigos ainda contêm dados reais; o repositório permanece privado.** Não tornar público esse histórico. O pacote demonstrativo não inclui arquivos reais ou .git.
Fonte contextual: [Brain Data Exploration, 09/07/2023](https://chatgpt.com/c/34c89deb-3bc5-472d-bd33-cdb35c195c34). A apresentação deve mostrar o processo de construção com IA, os testes e a execução sintética. Aplicação clínica está fora do escopo.
