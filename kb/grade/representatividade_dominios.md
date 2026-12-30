---
titulo: Representatividade dos hexágonos padronizáveis entre os domínios naturais do IBGE (teste exploratório)
grupo: GRADE ESPACIAL
visao_geral: kb/especies_ameacadas.md (D10)
scripts: scripts/representatividade_dominios.py, scripts/mapa_representatividade.py
dados: representatividade/dados/ nos arquivos do projeto
gerado_em: 2026-12-28
atualizado_em: 2026-12-29 (base _6)
status: exploratório; os domínios NÃO foram adotados como unidade de análise
---

# Representatividade dos hexágonos padronizáveis

**Pergunta:** dentro de cada bioma, os hexágonos padronizáveis (D10, cobertura 0,7) se distribuem entre os domínios naturais do IBGE na mesma proporção que os hexágonos do bioma? Teste pedido pelo Mario em 28/12/2026.

## 0. Resultado válido: base _6 (29/12/2026)

A base _5 tinha cópias da mesma coleta (D12). O teste foi refeito com a _6, com o mesmo método, semente e script. Saídas em `d10_base6/representatividade/`. **As seções 2 e 3 são da _5 e ficam como histórico.**

| Bioma | Padronizáveis | D, todos os anos | p95 do nulo | p | D, desde 2000 | p | Configurações com p < 0,05 | Leitura |
|---|---|---|---|---|---|---|---|---|
| Amazônia | 829 | 0,18 | 0,17 | 0,012 | 0,24 | 0,020 | 10 de 11 | Não representa; evidência mais fraca que na _5 |
| Mata Atlântica | 867 | 0,22 | 0,12 | 0,001 | 0,23 | 0,003 | 11 de 11 | Não representa; desvio maior que na _5 (0,15) |
| Pampa | 71 | 0,20 | 0,15 | 0,009 | 0,24 | 0,010 | 11 de 11 | **Mudou:** não representa (na _5, inconclusivo) |
| Pantanal | 55 | 0,22 | 0,27 | 0,14 | 0,26 | 0,07 | 1 de 11 | **Mudou:** inconclusivo também desde 2000 |
| Caatinga | 641 | 0,13 | 0,18 | 0,29 | 0,14 | 0,25 | 0 de 11 | Dentro do acaso |
| Cerrado | 719 | 0,13 | 0,15 | 0,13 | 0,13 | 0,39 | 0 de 11 | Dentro do acaso |

Extremos (% de padronizáveis; razão sobre a média do bioma):
- **Mata Atlântica, faltam:** Semidecidual do Sudeste Central (14%; 0,45) e do Oeste Meridional (19%; 0,62). **Sobram:** Densa do Sudeste Oriental (63%; 2,10) e o litoral.
- **Amazônia, faltam:** Aberta Sul-Oriental (2,2%; 0,29), Densa Setentrional (4,1%; 0,54), Aberta Ocidental (4,2%; 0,55). **Sobram:** Litoral Equatorial Norte (1,93), Densa Oriental (1,75), Densa Central (1,64).
- **Pampa, falta:** Estepes da Bacia Sedimentar do Paraná (8,7%; 0,65), que tem 300 dos 534 hexágonos. **Sobram:** Áreas de Transição (40%; 3,01).
- **Cerrado:** Campos Rupestres do Espinhaço (44%; 3,11) contra Planícies do Bananal (6%; 0,42).

Cuidados: o Pampa se apoia em 71 hexágonos e quatro domínios, e parte do desvio vem de um domínio com só 35 hexágonos. Os testes não provam representatividade na Caatinga, no Cerrado e no Pantanal. O sorteio simples, na _6, dá p < 0,03 em todas as configurações menos uma (Pantanal, 0,8 desde 1985).

## 1. Método

- **Universo:** 21.864 hexágonos, bioma dominante IBGE 2025; cada um no domínio de maior área entre os do seu bioma (52 menos ilhas = 51 domínios).
- **D (dissimilaridade):** metade da soma das diferenças absolutas de proporção. É a parte dos padronizáveis que teria de estar em outro domínio para reproduzir o bioma.
- **Nulo espacial:** 999 mapas aleatórios tão agregados quanto o real (299 nas sensibilidades). Mistura de ruído puro e suavizado, ajustada ao número de pares de padronizáveis a 1, 2, 4, 8 e 16 hexágonos. Hexágonos vizinhos não são independentes; o sorteio simples daria p < 0,02 em todas as 66 configurações e exageraria a evidência.
- **Primeira versão do nulo descartada:** um núcleo único, ajustado só aos vizinhos imediatos, gerava mapas menos agregados que o real a partir de 3 hexágonos e apontava desvio em quase todos os biomas. O nulo atual reproduz os pares com erro de até cerca de 15%, com os maiores desvios no Pampa (8 e 16 hexágonos) e nos vizinhos imediatos do Cerrado.
- **Sensibilidade:** cobertura 0,6, 0,7 e 0,8 × três janelas; só hexágonos com 25% ou mais de terra; só hexágonos com 75% ou mais num domínio (11 configurações por bioma).

## 2. Resultado com a base _5 (histórico)

| Bioma | D, todos os anos | p95 do nulo | p | D, desde 2000 | p | Leitura |
|---|---|---|---|---|---|---|
| Amazônia | 0,19 | 0,13 | 0,001 | 0,24 | 0,003 | Não representa; vale nas 11 configurações |
| Mata Atlântica | 0,15 | 0,11 | 0,001 | 0,17 | 0,003 | Não representa; vale nas 11 configurações |
| Pantanal | 0,12 | 0,15 | 0,12 | 0,27 | 0,003 | Inconclusivo com todos os anos; não representa desde 2000 |
| Caatinga | 0,10 | 0,12 | 0,15 | 0,09 | 0,24 | Desvio pequeno, dentro do acaso |
| Cerrado | 0,12 | 0,22 | 0,64 | 0,15 | 0,60 | Dentro do acaso, mas ver os extremos abaixo |
| Pampa | 0,16 | 0,22 | 0,17 | 0,17 | 0,18 | Inconclusivo, só 147 padronizáveis |

Nenhum domínio fica sem hexágono padronizável com todos os anos. Os extremos (% de hexágonos padronizáveis no domínio; razão sobre a média do bioma):

- **Amazônia, faltam:** Floresta Aberta Sul-Oriental (3,2%; 0,27), Densa Setentrional (5,1%; 0,43), Densa Centro-Meridional (6,7%; 0,57), Densa Centro-Ocidental (7,4%; 0,62). **Sobram:** Estacional Sul-Ocidental (1,93), Densa Oriental (1,61), Litoral Equatorial Norte (1,47), Transição (1,43).
- **Mata Atlântica, faltam:** as florestas semideciduais do interior, Sudeste Central (28%; 0,56) e Oeste Meridional (33%; 0,66). **Sobram:** Densa do Sudeste Oriental (84%; 1,66) e o litoral.
- **Cerrado, faltam:** Chapadões Ocidentais (12,5%; 0,39). **Sobram:** Campos Rupestres do Espinhaço (72%; 2,25) e Planaltos do Brasil Central (48%; 1,50).
- **Caatinga, sobra:** Chapada Diamantina (71%; 1,62). **Falta:** Áreas de Transição (29%; 0,67).
- **Pantanal desde 2000:** a planície (601) tem 8% de padronizáveis e as Áreas de Transição (602), 27%.

Esses extremos são descritivos; nenhum domínio foi testado isoladamente.

## 3. O que a _5 permitia dizer (histórico)

1. **Amazônia e Mata Atlântica:** riqueza padronizada resumida para o bioma inteiro refletiria mais, na Amazônia, o leste, a calha central, o litoral e o sudoeste do que o centro-sul, o escudo das Guianas e as florestas abertas do sudeste; e, na Mata Atlântica, a costa mais do que o interior semidecidual. Apresentar por domínio ou ponderar. A ponderação por domínio é viável (tamanho efetivo de 77% e 88% da amostra com todos os anos).
2. **Pantanal desde 2000:** não resumir o bioma por essa janela.
3. **Caatinga, Cerrado e Pampa:** "dentro do acaso" **não** quer dizer representativo. No Cerrado, a agregação é tão ampla que o teste só detectaria desvios muito grandes.

## 4. Teste crítico

1. **Representar domínios não é representar espécies.** O teste não usa composição. Um domínio com proporção certa ainda pode ter as coletas junto a estradas, cidades e unidades de conservação.
2. **O teste não vê o que ocorre dentro do domínio.** O passo seguinte é comparar uso e cobertura (Coleção 11), acesso e unidades de conservação entre padronizáveis e não padronizáveis no mesmo domínio.
3. **O nulo é conservador.** Se a agregação larga vier dos próprios domínios, ela também entra no nulo e o teste perde poder, sobretudo no Cerrado.
4. **Poder desigual.** O Pantanal só tem dois domínios e o Pampa quatro. Três domínios têm menos de 30 hexágonos (310, 406, 409) e as suas razões são instáveis.
5. **66 configurações testadas,** correlacionadas entre si. A conclusão se apoia na consistência entre elas, não em um p isolado.
6. **As "Áreas de Transição" são faixas heterogêneas,** não domínios ecológicos.

## 5. Reprodutibilidade

Semente fixa (20261228), hashes das entradas e versões em `proveniencia.json`; ajuste do nulo em `ajuste_nulo_espacial.csv`. Os totais de padronizáveis por bioma são iguais aos da D10. Versionado no GitHub (pull request de 30/12/2026).
