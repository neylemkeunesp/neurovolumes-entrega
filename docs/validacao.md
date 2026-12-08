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
3% nas demográficas, semente base 42. Baseline de chance, conforme §9.2 e §16.1.

| Cenário | macro-F1 da árvore | baseline de chance | Δ mediano | vitórias | LORO mínimo | regiões estáveis |
|---|---|---|---|---|---|---|
| `null` | 0,216 | 0,212 | +0,003 | 0,40 | 0,30 | nenhuma |
| `weak` | 0,223 | 0,212 | +0,011 | 0,40 | 0,30 | nenhuma |
| `confounded` | 0,201 | 0,212 | −0,004 | 0,30 | 0,27 | nenhuma |

A base de referência `data/synthetic_demo.csv` (cenário `weak`, sem ausências) está em
`examples/demo/` com os seis artefatos; os três cenários estão em `examples/{null,weak,confounded}/`.

## Leitura dos resultados

O cenário `null` deixou de marcar qualquer região como estável, que era o objetivo da mudança de
baseline registrada em §16.1: com o classificador majoritário, o `null` marcava o tálamo.

Nenhum cenário marca região estável, inclusive o `weak`, onde há efeitos plantados. A macro-F1 da
árvore no `weak` (0,223) está 0,007 acima da do `null` (0,216): os efeitos plantados de 3% a 8%,
com ruído de 12% e 60 participantes por classe, não são detectáveis de forma reproduzível nesta
amostra. Isso é um resultado honesto do método, não um defeito de implementação, e está
registrado como pendência em §16.2.

A frequência de seleção continua alta sem sinal: `Rthal` tem frequência 1,00 no `null`, porque os
14 volumes compartilham o fator de tamanho do gerador (correlação média 0,293). Os rótulos
`partially_stable` dos três cenários não correspondem às regiões plantadas. Pendência em §16.3.

## Limites
Não houve análise de pacientes, validação externa, revisão clínica ou medição percentual de
cobertura. Nenhum resultado é biomarcador, evidência clínica ou relação causal. O vídeo do
pitch, com narração do autor, está em docs/video/pitch_neurovolumes.mp4 (6min53s). Este
repositório foi criado sem histórico e não contém a base real em nenhum commit; o repositório
anterior, privado, não faz parte da entrega.
