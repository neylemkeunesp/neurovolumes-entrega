# Validação da demonstração sintética

Data: 08/12/2026. Python 3.14.9; versões em requirements.txt.

## Testes
Comando: `python -m pytest -q`. Resultado observado: **93 passed in 26.13s**.
Cobertura: contrato de dados (três cenários, IDs opacos, ausências MCAR, metadados do gerador);
carga e validação de esquema, IDs, classes, volumes, ICV e demografia; 30 repetições com
`seed_r = seed_base + r`; partições disjuntas e estratificadas em todas as repetições; imputação
ajustada apenas no treino; frequência de seleção contada na árvore final; ablação
leave-one-region-out e leave-one-feature-out; variáveis derivadas de §6; os seis artefatos de
§10.4; o relatório em quatro camadas; e a CLI de §14, incluindo a execução dos três cenários.

## Execução dos três cenários
Comandos de §14, 30 repetições, 300 participantes por base, ausências MCAR de 5% nos volumes e
3% nas demográficas, semente base 42.

| Cenário | macro-F1 mediana | acurácia mediana | vitórias sobre o baseline | regiões marcadas estáveis |
|---|---|---|---|---|
| `null` | 0,216 | 0,233 | 1,00 | tálamo |
| `weak` | 0,223 | 0,258 | 1,00 | amígdala, caudado, hipocampo |
| `confounded` | 0,201 | 0,250 | 1,00 | nenhuma |

A base de referência `data/synthetic_demo.csv` (cenário `weak`, sem ausências) produz macro-F1
mediana 0,223 e está em `examples/demo/` com os seis artefatos.

## Achado: o cenário nulo não funciona como controle negativo

O cenário `null` não planta nenhum efeito de classe, mas o pipeline marca o **tálamo como
estável** (`Rthal` selecionado em 100% das repetições). A causa é dupla e mensurável:

1. **O critério de vitória sobre o baseline é satisfeito por acaso.** Nas mesmas partições do
   cenário `null`, um `DummyClassifier(strategy="stratified")` obtém macro-F1 0,195 e um
   `DummyClassifier(strategy="uniform")` obtém 0,212, contra 0,067 do baseline majoritário
   especificado em §9.2. A árvore do pipeline obtém 0,216 — ou seja, o nível de um preditor
   aleatório. Como macro-F1 pune o preditor que responde sempre a mesma classe, qualquer
   preditor que espalhe suas respostas vence o baseline majoritário por mais de 0,02.
2. **A frequência de seleção pode ser alta sem sinal.** Os 14 volumes compartilham o fator de
   tamanho do gerador (correlação média fora da diagonal 0,293), então a árvore gulosa escolhe
   repetidamente a mesma variável mesmo sem diferença entre classes.

Consequência: os limiares de §9.3, como especificados, não distinguem sinal de ruído. O cenário
`confounded`, por contraste, não marca nenhuma região como estável — o comportamento correto.
A correção depende de decisão do responsável sobre §9.2 e §9.3 e está registrada em
docs/specs/project_spec.md, seção de pendências.

## Limites
Não houve análise de pacientes, validação externa, revisão clínica ou medição percentual de
cobertura. Nenhum resultado é biomarcador, evidência clínica ou relação causal. O vídeo do
pitch, com narração do autor, está em docs/video/pitch_neurovolumes.mp4 (6min53s). Este
repositório foi criado sem histórico e não contém a base real em nenhum commit; o repositório
anterior, privado, não faz parte da entrega.
