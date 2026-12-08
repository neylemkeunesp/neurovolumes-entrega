# Validação da demonstração sintética

Data: 06/12/2026. Python 3.12.10; versões em requirements.txt.

## Testes
Comando: `python -m pytest -q`. Resultado observado: **17 passed in 5.95s**.
Testes cobrem validação numérica, duplicatas, esquema, imputação, partições disjuntas, reprodutibilidade, saídas, preservação de 22 colunas e cinco categorias, rejeição de modo real/IDs não sintéticos e geração sem acesso ao arquivo real.

## Execução completa
Base gerada do zero com semente 42: 300 participantes fictícios, 60 por classe. Partições: 180 treino, 60 validação e 60 teste. Reajuste final: 240 linhas. Profundidade escolhida: 5.
Macro-F1 da árvore: 0.478632; baseline: 0.066667. Acurácia balanceada da árvore: 0.483333. Valores exclusivamente demonstrativos; não indicam eficácia clínica.
O esquema, as categorias, os IDs SYN-, as contagens e o checksum foram conferidos nos arquivos gerados. SHA-256: `d43ecddf35c0f3b262c1de0a92871dace9fd34f352c849994c06337215725d71`.
ID, alvo, ICV e campos demográficos estão excluídos dos preditores. A seleção usa treino/validação, sem ajustar no teste. Relatório, JSON e manifesto foram regenerados.

## Limites
Não houve análise de pacientes, validação externa, revisão clínica ou medição percentual de cobertura. Há um trecho gravado de 1 min com narração do autor (docs/video/pitch_trecho_voz_ney.mp4); a versão completa ainda não foi gravada. Este repositório foi criado sem histórico e não contém a base real em nenhum commit; o repositório anterior, privado, não faz parte da entrega.
