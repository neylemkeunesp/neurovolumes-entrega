# Roteiro do pitch - duração planejada: 7min30s


Os tempos sugeridos por seção no enunciado somam 8 minutos. Este roteiro reserva 7min30s para cobrir todos os pontos sem ultrapassar o limite. Ensaiar e ajustar ao ritmo da fala.

## 0:00-0:50 - Contexto e problema

Mostrar: título e docs/proposta.md.

Fala: "Este projeto transforma uma exploração anterior de volumes cerebrais em um procedimento científico reproduzível. A análise original discutia a predição de categorias diagnósticas e a elaboração de um texto científico. O desafio agora é registrar os passos, evitar vazamento entre treino e teste e verificar o comportamento do código. A entrega se enquadra na trilha de Pesquisa. O objetivo é demonstrar desenvolvimento assistido por IA: preservamos os nomes das colunas e categorias, mas todos os valores são gerados artificialmente."

## 0:50-2:00 - Especificação

Mostrar: docs/specs/project_spec.md, com entradas, saídas e critérios de aceite.

Fala: "Antes do código, definimos o contrato. A entrada é um CSV com identificador, diagnóstico e 14 volumes regionais e as demais colunas originais. O identificador e o diagnóstico não entram como preditores. O programa rejeita participantes repetidos, volumes inválidos e colunas inesperadas. As saídas são um relatório HTML, métricas em JSON e um manifesto. Os critérios de aceite incluem execução completa, partições sem sobreposição, reprodutibilidade e rejeição de entradas inválidas."

## 2:00-3:00 - Harness: AGENTS.md e skill

Mostrar: AGENTS.md e .agents/skills/revisao-cientifica/SKILL.md.

Fala: "As instruções para o agente limitam o escopo a um pipeline local de pesquisa. Determinam o uso de dados sintéticos nos exemplos, proíbem invenção de resultados e impedem envio de dados reais a serviços externos. Também exigem testes após mudanças e a separação correta dos conjuntos. A skill de revisão orienta a conferência do manifesto, da comparação com o baseline e dos limites de interpretação. Esses arquivos tornam as regras explícitas e reutilizáveis."

## 3:00-4:00 - IA como ferramenta e componente

Mostrar: docs/uso_de_ia.md e trechos de analyze/make_model.

Fala: "A IA foi usada para elaborar a especificação, gerar a implementação, propor testes e documentar o trabalho. Como componente, há uma árvore de decisão supervisionada. Foram comparadas profundidades 2, 3 e 5, escolhidas pela macro-F1 de validação. A divisão é 60/20/20. A imputação aprende apenas no treino durante a seleção; o modelo final usa treino e validação e é avaliado no teste reservado. Não há chamada a uma API de IA durante a análise."

## 4:00-5:20 - Demonstração funcional

Mostrar: terminal e relatório HTML. Usar um diretório de saída novo.

```powershell
.\.venv\Scripts\python.exe neurovolumes.py run --input data/synthetic_demo.csv --output outputs/video-01 --data-kind synthetic
Start-Process outputs/video-01/report.html
```

Fala: "A base demonstrativa contém 300 participantes artificiais em cinco classes. A execução produz o relatório, que identifica claramente a natureza sintética. Aqui vemos a comparação com o baseline, a matriz de confusão e a importância das variáveis. Estes números verificam o funcionamento do software; não são evidência sobre doenças ou anatomia. O manifesto registra semente, versões, parâmetros, contagens e o checksum da entrada."

## 5:20-6:20 - Qualidade e reprodutibilidade

Mostrar: execução do pytest, requirements.txt e examples/demo/manifest.yaml.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Fala: "Os testes utilizam bases sintéticas pequenas. Verificam participantes repetidos, valores inválidos, colunas extras, ausência de observações, separação dos conjuntos e imputação aprendida no treino. Um teste executa o fluxo duas vezes e compara os resultados. As dependências estão fixadas e o README contém os comandos. O relatório de validação registra o que foi de fato executado."

## 6:20-7:30 - Ética, limites e fechamento

Mostrar: docs/etica.md e lista de próximos passos.

Fala: "Nenhum dado real de participante está incluído nos materiais desta demonstração. O processamento é local e as saídas são agregadas. Preservamos apenas nomes de colunas e categorias. O gerador não lê valores da base real e a execução é exclusivamente sintética. O repositório anterior, privado, contém o arquivo enviado antes da reformulação; o repositório de entrega foi criado sem histórico e não o inclui. Este protótipo não controla idade, sexo, volume intracraniano ou centro de aquisição, e ainda não tem validação externa. Sua contribuição é oferecer um procedimento funcional e auditável para a pesquisa. A atividade se conclui com o artefato funcional, seus testes e esta demonstração sintética; aplicar a dados reais está fora do escopo."

## Antes da gravação

- Fechar mensagens e pastas pessoais; exibir somente os exemplos sintéticos.
- Ensaiar os comandos e escolher uma pasta de saída inexistente.
- Confirmar duração final entre 4 e 8 minutos.
- Conferir a plataforma, o prazo e a forma de envio com a disciplina: não constam no PDF fornecido.
