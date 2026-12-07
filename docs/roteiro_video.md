# Roteiro do pitch - versão básica, duração planejada: 6min30s

**Duração planejada:** cerca de 6min30s (o enunciado pede de 4 a 8 minutos).
**Narração:** cerca de 740 palavras (uns 5min a 145 palavras por minuto). O resto do tempo fica para pausas e telas da demonstração.
**Público:** quem não é da área. Nenhum termo técnico aparece sem explicação.
**Regra:** só afirmar o que o código atual faz (uma divisão treino/validação/teste, árvore de decisão, comparação com um "chute fixo"). Nada de repetições, cenários ou ablação.

---

## 1. O problema (0:00–1:00)

**Mostrar:** título "NeuroVolumes"; depois uma figura simples de um cérebro com as estruturas profundas destacadas. Usar imagem de domínio público ou desenho próprio.

**Fala:**
"Exames de ressonância magnética permitem medir o volume de pequenas estruturas no interior do cérebro, como o hipocampo, a amígdala e o tálamo. Uma pergunta que aparece na pesquisa é: será que essas medidas, juntas, carregam alguma informação sobre o diagnóstico psiquiátrico de uma pessoa?

Na pesquisa que motivou este projeto, temos, para cada participante, catorze volumes cerebrais, sete de cada lado do cérebro, e uma categoria diagnóstica entre cinco: controle, TDAH, transtorno bipolar, depressão psicótica e um grupo de psicose sem outra especificação.

O desafio não é só fazer uma conta. É fazer uma análise que outra pessoa consiga repetir, conferir e entender, sem tirar conclusões além do que os dados permitem."

---

## 2. O que é Machine Learning (1:00–2:30)

**Mostrar:** um desenho de árvore de decisão com duas ou três perguntas; depois três caixas: "treino", "validação", "teste".

**Fala:**
"Para responder a essa pergunta, usamos aprendizado de máquina, ou machine learning. A ideia é simples: em vez de escrevermos as regras à mão, mostramos exemplos ao computador e ele encontra as regras sozinho.

O modelo que usamos chama-se árvore de decisão. Ela funciona como um jogo de perguntas: o volume do hipocampo é maior que tal valor? Se sim, segue por um lado; se não, pelo outro. No fim de algumas perguntas, a árvore dá um palpite sobre a categoria. A vantagem é que dá para ler as perguntas que ela fez.

Mas existe uma armadilha. Um modelo pode decorar os exemplos em vez de aprender. É como um aluno que decora as respostas da lista de exercícios e vai mal na prova. Para evitar isso, dividimos os participantes em três grupos que não se misturam. Com o primeiro, o treino, a árvore aprende. Com o segundo, a validação, escolhemos o tamanho da árvore, como num simulado. O terceiro, o teste, fica guardado até o final e só é usado uma vez, como a prova de verdade.

Por fim, precisamos de uma régua. Comparamos a árvore com um chute fixo: responder sempre a mesma categoria. Se o modelo não ganha desse chute, ele não aprendeu nada útil."

---

## 3. A solução (2:30–3:45)

**Mostrar:** terminal rodando o comando abaixo; depois o relatório HTML aberto no navegador.

```powershell
.\.venv\Scripts\python.exe neurovolumes.py run --input data/synthetic_demo.csv --output outputs/video-01
Start-Process outputs/video-01/report.html
```

**Fala:**
"O resultado do projeto é um programa em Python que faz esse processo de ponta a ponta. Ele lê uma planilha, verifica se ela está correta, separa treino, validação e teste, treina a árvore, compara com o chute fixo e gera um relatório.

Um ponto importante: todos os dados aqui são inventados por computador. Mantivemos apenas os nomes das colunas e das categorias. São trezentos participantes artificiais, sessenta por categoria.

No relatório, vemos que a árvore acertou bem mais do que o chute fixo: uma nota de 0,48 contra 0,07, numa escala de zero a um. Mas isso não diz nada sobre doenças. O próprio gerador de dados criou pequenas diferenças entre os grupos, e a árvore as encontrou. Isso mostra que o programa funciona, não que o cérebro funciona assim."

Na fala, "nota" é a macro-F1 no teste reservado; o nome técnico pode aparecer só na legenda.

---

## 4. Como a IA ajudou a construir o projeto (3:45–5:00)

**Mostrar:** `docs/specs/project_spec.md` (rolando), depois `AGENTS.md`.

**Fala:**
"A inteligência artificial aparece aqui de duas formas. A primeira é a própria árvore de decisão, que roda localmente, no computador, sem enviar dados para nenhum serviço externo.

A segunda é o uso de assistentes de IA para escrever o programa. Para isso funcionar bem, não basta pedir 'faça um programa'. Primeiro escrevemos uma especificação: um documento que diz o que entra, o que sai, quais erros devem ser recusados e como saber se o trabalho ficou pronto.

Depois, escrevemos um arquivo de regras para o assistente, o AGENTS.md. Ele diz, por exemplo: use somente dados sintéticos; não invente resultados nem referências; não misture os grupos de treino e de teste; e rode os testes antes de dizer que algo está pronto. A IA planejou, escreveu código, sugeriu testes e documentação. Mas cada resultado foi conferido rodando o programa de verdade."

A especificação descreve funções ainda não implementadas (cenários, repetições, ablação). Não dar zoom nas seções 7, 9.3 e 10.3 durante a gravação.

---

## 5. Testes e reprodutibilidade (5:00–5:40)

**Mostrar:** terminal com `.\.venv\Scripts\python.exe -m pytest -q` terminando em "17 passed"; depois `requirements.txt` e o `manifest.yaml`.

**Fala:**
"Para confiar no código, escrevemos dezessete testes automáticos. Eles verificam, por exemplo, que o programa recusa participantes repetidos e valores impossíveis, que os grupos de treino e teste nunca se misturam e que rodar duas vezes dá o mesmo resultado. As versões das bibliotecas ficam registradas, e cada execução gera um manifesto com tudo o que é preciso para repeti-la."

---

## 6. Ética e limites (5:40–6:20)

**Mostrar:** `docs/etica.md`.

**Fala:**
"Dados de saúde são sensíveis. Por isso, nenhum dado real de participante está neste repositório: tudo o que aparece no vídeo foi gerado artificialmente, e o programa recusa rodar com dados que não sejam sintéticos.

Também é importante dizer o que este trabalho não é. Ele não é uma ferramenta de diagnóstico, não prova que uma região do cérebro causa uma doença e não foi validado em pacientes."

---

## 7. Fechamento (6:20–6:30)

**Mostrar:** título e link do repositório.

**Fala:**
"Em resumo: partimos de uma pergunta de pesquisa, explicamos como o aprendizado de máquina pode abordá-la e construímos, com ajuda da IA, um programa testado, reproduzível e honesto sobre seus limites. Obrigado."

---

## Antes de gravar

- Confirmar que `outputs/video-01` não existe (o programa recusa sobrescrever).
- Fechar janelas pessoais e mostrar apenas dados com IDs `SYN-`.
- Cronometrar a leitura; se passar de 7 minutos, encurtar a seção 2.
- Ler `NA_Psychosis` como "psicose sem outra especificação" na fala. O rótulo literal continua igual no código e no relatório.
- Conferir a plataforma, o prazo e a forma de envio com a disciplina: não constam no PDF fornecido.
