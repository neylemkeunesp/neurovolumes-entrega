# Roteiro do filme — NeuroAtlas Robust

**Duração-alvo: 4:20** (o enunciado exige entre 4 e 8 minutos; 4:00 é o piso, não o teto).
**Idioma:** português do Brasil, narração em voz única, ritmo de aproximadamente 150 palavras
por minuto, com pausas nas transições.
**Formato:** tela + narração + trilha instrumental. Nenhum rosto é necessário.

## Como usar este roteiro com um gerador

Bloco para colar junto com o roteiro:

> Gere um filme de 4 minutos e 20 segundos em português do Brasil, com narração em voz única e
> trilha instrumental. Use exatamente as falas deste roteiro, sem parafrasear nem resumir.
> Respeite os tempos de cada cena. A trilha deve ser instrumental, sem voz, e ficar abaixo da
> narração. Não use música com direitos autorais. Não invente números, resultados ou capturas de
> tela que não estejam descritos aqui. Não mostre nenhum dado de participante real.

## Regras do que não aparece

- Nunca mostrar `fernanda1.csv`, `conversa_neurovolumes.md`, o repositório antigo nem qualquer
  identificador `ESNA…`.
- Mostrar apenas os exemplos sintéticos, com identificadores `SYN-`.
- Não afirmar biomarcador, causalidade, diagnóstico ou validade clínica em nenhum quadro.
- Manter `NA_Psychosis` literal; ler como "N-A psychosis".
- Fechar mensagens e pastas pessoais antes de gravar.

## Cena 0 — Abertura (0:00–0:20)

**Mostrar:** tela escura. Uma árvore de decisão se desenha sozinha, com uma variável em destaque
no topo. Em seguida a mesma árvore se multiplica em trinta versões, cada uma com uma variável
diferente no topo.

**Fala:** "Uma árvore de decisão pode parecer inteligente. Uma partição, um resultado, uma
variável importante. Mas se a análise for repetida trinta vezes, com trinta partições diferentes,
a mesma pergunta começa a responder coisas diferentes. É esse o problema que este projeto trata."

**Trilha:** uma nota única de piano, sustentada, sobre um pad grave. A partir de "trinta vezes",
entra um pulso discreto e regular.

## Cena 1 — O projeto (0:20–0:50)

**Mostrar:** título "NeuroAtlas Robust" e, depois, o contrato de dados: 22 colunas, cinco classes,
identificadores `SYN-`.

**Fala:** "O NeuroAtlas Robust é um pipeline local que audita a estabilidade de sinais
neuroanatômicos em dados sintéticos. A entrada é uma tabela com identificador, quatorze volumes
regionais e as colunas originais preservadas. O identificador e o diagnóstico não entram como
preditores. As cinco categorias são mantidas literalmente, e o rótulo NA Psychosis nunca é
reinterpretado como esquizofrenia."

**Trilha:** o pulso se firma e entra um baixo leve. A nota de piano se repete a cada compasso.

## Cena 2 — A especificação (0:50–1:30)

**Mostrar:** `docs/specs/project_spec.md`, com os limiares de §9.3 destacados. Depois, os três
cenários — nulo, sinal fraco e confundido — e as trinta partições estratificadas.

**Fala:** "Antes do código vem a especificação. Ela define o que significa estável: a variável
precisa aparecer na árvore final em pelo menos sessenta por cento das trinta repetições; o modelo
precisa vencer o classificador majoritário em oitenta por cento delas, com diferença de macro-F1
de pelo menos zero vírgula zero dois; e o sinal não pode depender de uma única região. Os limiares
são fixados antes de ver os resultados. São três cenários: nulo, sinal fraco e confundido, com a
verdade do simulador registrada no manifesto."

**Trilha:** andamento estável, quase de metrônomo, para sugerir repetição. Nada de melodia nova
aqui: a repetição é o assunto da cena.

## Cena 3 — O harness (1:30–2:00)

**Mostrar:** `AGENTS.md` e `.agents/skills/revisao-cientifica/SKILL.md`, com destaque nas regras
de dados sintéticos, de não inventar resultados e no `mapping_status: unresolved` de Lpal/Rpal.

**Fala:** "O harness são as regras que o agente segue. Elas limitam o escopo, exigem dados
sintéticos, proíbem inventar resultados e cobram testes depois de cada mudança. Uma delas é
explícita: o mapeamento das colunas Lpal e Rpal continua não resolvido até a proveniência ser
verificada, e essa região fica fora de qualquer afirmação de estabilidade."

**Trilha:** a textura fica mais seca e mecânica, como uma lista de verificação. O pulso continua,
mas sem o piano.

## Cena 4 — IA e limites (2:00–2:35)

**Mostrar:** `docs/uso_de_ia.md`; depois `docs/wiki/concepts/limites-de-medicao.md`, com os ICCs em
destaque: amígdala 0,6; tálamo e caudado 0,9.

**Fala:** "A IA foi usada como ferramenta: especificar, implementar, testar e documentar. Como
componente, há uma árvore de decisão local; nenhuma chamada a API durante a análise. E aqui está o
limite que mais importa: accumbens e amígdala, duas das sete regiões, estão entre as estruturas de
pior confiabilidade em segmentação automática. O ruído de medição e os efeitos de grupo são da
mesma ordem de grandeza."

**Trilha:** a música abre e fica mais quente, sem perder o pulso. É a cena mais densa do filme.

## Cena 5 — Conhecimento e referências (2:35–3:10)

**Mostrar:** `knowledge/regions.yaml` com uma ficha de região; depois `docs/wiki/raw/verified-sources.md`,
com a coluna do que foi conferido e a seção do que não foi.

**Fala:** "Cada região tem uma ficha com nome canônico, sistema funcional, funções e condições, e
cada afirmação está ligada a uma referência verificada. Quando a referência não foi conferida, isso
fica escrito no próprio registro. O projeto também anota o que a literatura não mostra: o putâmen
não aparece entre as estruturas que diferenciaram pacientes de controles na esquizofrenia, e o
globo pálido não mostrou diferença no transtorno bipolar."

**Trilha:** a textura fica mais limpa e silenciosa, quase documental. O pulso recua para dar lugar
à leitura.

## Cena 6 — Demonstração e testes (3:10–3:50)

**Mostrar:** terminal executando o programa com um diretório de saída novo, o `report.html`
gerado, depois o `pytest` e o manifesto com semente, versões e checksum.

```bash
python neurovolumes.py run --input data/synthetic_demo.csv --output outputs/filme-01 --data-kind synthetic
python -m pytest -q
```

**Fala:** "Na demonstração, o programa gera a base sintética, escolhe a profundidade na validação
e avalia no teste reservado, produzindo relatório, métricas e manifesto. Os testes verificam
participantes repetidos, valores inválidos, colunas extras, imputação aprendida só no treino e a
reprodutibilidade de duas execuções. O manifesto registra semente, versões, parâmetros e o
checksum da entrada. A especificação pede trinta repetições e ablação; a versão atual executa uma
partição, e isso está registrado como próximo passo."

**Trilha:** o pulso volta com resolução, mais leve, e a nota de piano reaparece.

## Cena 7 — Encerramento (3:50–4:25)

**Mostrar:** as quatro camadas do relatório — verdade do simulador, observação computacional,
contexto da literatura, conclusão permitida — e, por fim, o cartão final com o nome do projeto.

**Fala:** "Nenhum dado real de participante está nos materiais, e o processamento é local. O
relatório separa quatro coisas: a verdade do simulador, o que o cálculo observou, o que a
literatura diz e o que é permitido concluir. O resultado não é um biomarcador nem evidência
clínica. É um procedimento auditável, que mostra onde a evidência começa e onde ela para."

**Trilha:** resolve para um acorde sustentado. Um segundo de silêncio antes da última frase. No
cartão final, a música fica sozinha por três segundos.

## Plano de trilha

| Cena | Andamento | Textura | Papel |
|---|---|---|---|
| 0 | livre, ~60 bpm | uma nota de piano + pad grave | pergunta |
| 1 | pulso entra | piano repetido + baixo leve | apresentação |
| 2 | metrônomo, ~90 bpm | pulso seco | repetição |
| 3 | mantém o pulso | sem piano, mais mecânica | regras |
| 4 | abre | mais quente, com harmonia | densidade |
| 5 | recua | limpa, quase documental | leitura |
| 6 | pulso com resolução | piano de volta | verificação |
| 7 | desacelera | acorde sustentado | encerramento |

A trilha deve ser instrumental, sem voz, sem direitos autorais, e ficar cerca de 18 dB abaixo da
narração. A única exceção é o cartão final, onde a música sobe.

## Checklist antes de gravar

- [ ] Duração final entre 4:00 e 8:00 — confirmar no arquivo gravado, não na estimativa.
- [ ] Nenhum arquivo real na tela; apenas exemplos sintéticos e o repositório de entrega.
- [ ] Comandos ensaiados e diretório de saída inexistente.
- [ ] `pytest` passando na máquina da gravação.
- [ ] Narração sem parafrasear os limiares: 60%, 80%, diferença de 0,02.
- [ ] Se a versão gerada ficar abaixo de 4:00, dar mais respiro às cenas — deixar a execução
      rodar na tela — em vez de acelerar a narração.
