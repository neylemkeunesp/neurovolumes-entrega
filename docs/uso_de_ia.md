# Uso de IA

Em 06/12/2026, Codex auxiliou a leitura do enunciado, a especificação, o AGENTS.md, o código, os testes e a documentação. Após orientação do usuário, o projeto foi reformulado como demonstração inteiramente sintética, mantendo apenas nomes de colunas e categorias da fonte. A revisão final e a gravação cabem ao aluno. Não houve revisão independente ou validação clínica.
Como componente, utiliza árvore de decisão local: Gini, folha mínima 3, pesos balanceados, profundidade entre 2, 3 e 5, semente 42. Seleção por macro-F1 na validação, partições 60/20/20, reajuste em treino+validação e teste reservado. Mediana no pipeline. Não há LLM na execução da análise nem envio de dados para APIs.
Os resultados são gerados apenas pela base sintética. O histórico de 2023 é contexto, não evidência reproduzida. IA não foi usada para inferir distribuições de pacientes ou para fabricar conclusões científicas. Verificações realizadas constam em docs/validacao.md.
