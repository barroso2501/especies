---
titulo: Métricas do MapBiomas Coleção 11 por hexágono — especificação
grupo: USO E COBERTURA (MapBiomas)
visao_geral: kb/especies_ameacadas.md (decisão D11)
projeto: Espécies Ameaçadas (integração ocorrências × MapBiomas)
fontes:
  - Base de conhecimento MapBiomas do Mario (pasta KB_MapBiomas no Google Drive, versão 0.11, captura 2026-10-15/2026-11-18): 03_produtos_assets.md, 04_legenda_lulc.md, 05_atbds.md, 06_metodos_col11.md, 07_pontos_de_atencao.md
  - MapBiomas, Factsheet Coleção 11 (12/08/2026)
  - MapBiomas, ATBD do Módulo de Degradação, versão 2 (beta), maio de 2026, enviado pelo Mario (25/12/2026)
criado_em: 2026-12-25
status: especificação em discussão; nada calculado ainda
---

# Métricas do MapBiomas Coleção 11 por hexágono

As marcas [D], [C], [H], [L] e [E] seguem a base de conhecimento do MapBiomas (documentado, inferido do código, hipótese, lacuna, externo não documentado). Esta especificação parafraseia aquela base; para citar em trabalho, usar os documentos originais.

## 1. Dados de entrada

| Item | Valor | Fonte |
|---|---|---|
| Produto | LULC Coleção 11, 30 m, 1985–2025 | `03_produtos_assets.md` [D]; factsheet col. 11 |
| Asset | `projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3` | `03_produtos_assets.md` [D], gerado do `user-toolkit` @ `332116ce` |
| Bandas | uma por ano; o nome `classification_AAAA` segue as coleções anteriores | [C] — [VERIFICAR] no GEE |
| Vegetação secundária | `projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_deforestation_secondary_vegetation_v5`, 1987–2025 | `03_produtos_assets.md` [D]; codificação das classes [L] |
| Limites de bioma usados pelo MapBiomas | IBGE 2025, 1:250.000, a partir da col. 10.1 | `05_atbds.md` [D] |
| Acurácia | nível 1: 93,4% (85,9%–95,9% entre biomas); nível 2: 89,5%; Cerrado nível 2: 79,9% | `05_atbds.md`, `06_metodos_col11.md` [D] |

Regra da base de conhecimento: nunca aplicar a legenda de uma coleção a dados de outra (D09). Todas as séries vêm só da Coleção 11.

## 2. Legenda: níveis 1 a 3 e grupo fisionômico

Hierarquia da col. 11 segundo a Tabela 3 do ATBD Geral (`04_legenda_lulc.md` [D]). Os níveis 1 e 2 cobrem todas as classes; o nível 3 só existe na agricultura (lavoura temporária e perene). O nível 4 (culturas) fica fora, por decisão.

| Nível 1 | Nível 2 | Nível 3 | Grupo do perfil |
|---|---|---|---|
| 1 Floresta | 3 Formação Florestal | — | **F** florestal |
| | 6 Floresta Alagável | — | F |
| | 5 Mangue | — | F |
| | 49 Restinga Arbórea | — | F |
| | 4 Formação Savânica | — | **S** savânica |
| | 7 Savana Alagada (beta) | — | S |
| 10 Vegetação Herbácea e Arbustiva | 12 Formação Campestre | — | **C** campestre e arbustiva |
| | 77 Formação Herbácea e Arbustiva (só Caatinga) | — | C |
| | 11 Campo Alagado e Área Pantanosa | — | C |
| | 84 Marisma (beta) | — | C |
| | 50 Restinga Herbácea ou Arbustiva | — | C |
| | 32 Apicum | — | C |
| | 29 Afloramento Rochoso (conceito amplo, inclui vegetação rupestre) | — | C |
| 14 Agropecuária | 15 Pastagem | — | uso |
| | 18 Agricultura | 19 Lavoura Temporária; 36 Lavoura Perene | uso |
| | 9 Silvicultura | — | uso |
| | 21 Mosaico de Usos | — | **não resolvido** |
| 22 Área não Vegetada | 23 Praia, Duna e Areal | — | natural não vegetado |
| | 24 Área Urbana; 30 Mineração; 75 Usina Fotovoltaica; 91 Parque Eólico (beta); 25 Outras Áreas não Vegetadas | — | uso |
| 26 Água | 33 Rio, Lago e Oceano | — | água |
| | 31 Aquicultura | — | uso |

**Vegetação nativa** = nível 1 códigos 1 + 10 (grupos F, S e C).

Pontos da legenda que afetam o perfil:
- **No MapBiomas, a savana está dentro do nível 1 "Floresta".** O agregado de nível 1 mistura F e S; o perfil fisionômico (F/S/C) separa os dois. Os resultados trazem as duas leituras.
- **77 só existe na Caatinga** [D]. O grupo C da Caatinga inclui formações arbustivas que em outros biomas cairiam em 12 ou 4. Comparações do grupo C entre biomas precisam dessa ressalva.
- **29 voltou ao conceito amplo** na col. 11, incluindo campo e cerrado rupestre [D]. Nas serras (Espinhaço, Canastra), parte do que seria 12 ou 4 está em 29 [C]. Fica no grupo C.
- **7 e 84 são beta** [D].
- **Vegetação nativa no módulo de degradação é mais estreita.** O módulo considera nativas as formações florestal, savânica, mangue, floresta alagável, restinga arbórea, campo alagado, campestre e restinga herbácea; afloramento rochoso (29), apicum (32) e água não geram borda [D, ATBD Degradação v2, seções 2.1 e 2.4]. Nosso grupo C inclui 29 e 32. Como o 29 da col. 11 inclui vegetação rupestre, ele fica, mas os resultados saem também sem 29 e 32 (sensibilidade) para comparar com o módulo.
- **O que cada classe significa muda por bioma** [D, ATBD Degradação v2, Tabela 1]. Exemplos: na Amazônia, savana arborizada entra em formação florestal e a formação campestre inclui savanas, savana parque e campinarana; no Cerrado, a formação florestal inclui cerradão e mata seca, a savânica inclui cerrado rupestre, e a campestre inclui campo sujo, campo limpo, campo rupestre e parte do cerrado rupestre; na Caatinga, savana estépica florestada entra em formação florestal. F, S e C são categorias do mapeamento, não fitofisionomias equivalentes entre biomas.
- **21 é a classe "não resolvida", não "antrópica"** (`06`, `07` E01 [E]). Na amostragem da col. 10, 42,8% dos pontos de 21 eram vegetação natural em 2023 [D]. Toda métrica de perda é calculada com 21 como uso e como incerto (teste de sensibilidade).

## 3. Perfil de cada hexágono (primeira rodada)

Anos de referência: **1985, 2000 e 2025**, alinhados aos três cortes temporais da riqueza (D10). A série anual completa fica guardada, por classe.

| Bloco | Métrica | Detalhe |
|---|---|---|
| Composição | Área (ha) por classe de nível 2 e 3, e agregada no nível 1 | por ano; % sobre a área terrestre mapeada (sem a classe 33) |
| Perfil fisionômico | Área de F, S e C; participação de cada grupo na vegetação nativa (pF, pS, pC) | por ano |
| | Grupo dominante e tipo de perfil (florestal, savânico, campestre ou mosaico) | limiar a decidir |
| **Perfil composto** (pedido do Mario, 25/12/2026) | Código ordenado dos grupos presentes, do maior para o menor, só com os que têm pelo menos 10% da nativa (ex.: `S>C>F`, `F`, `C>S`) | mostra a mistura, não só o dominante |
| | Tipologia ternária em 7 classes: F, S ou C puros (um grupo ≥ 70%), mosaicos de dois (FS, FC, SC) e mosaico triplo (FSC) | limiares a decidir; diagrama ternário por bioma |
| | Diversidade de fisionomias: número de grupos com ≥ 10%; Shannon e equitabilidade de Pielou dos três grupos | 0 = um só grupo; 1 = três grupos iguais |
| | Diversidade de classes nativas (nível 2, até 13 classes): número de classes com ≥ 1% e Shannon | heterogeneidade de habitat, covariável da riqueza |
| | Mudança do perfil composto 1985 → 2000 → 2025 | ex.: `F>S` vira `S`; perda seletiva de uma fisionomia |
| Perda por fisionomia | Área nativa de cada grupo em 1985 que é uso em 2025, com o destino (pastagem, agricultura, silvicultura, urbano e mineração, 21) | também 1985→2000 e 2000→2025; em ha e em % da área do grupo no início |
| Estabilidade | Nativa estável: pixel no mesmo grupo F, S ou C em todos os anos | por grupo |
| | Troca entre grupos nativos sem passar por uso (F↔S↔C) | dinâmica natural ou ruído de classificação |
| | Número de transições por pixel, média no hexágono | |
| Incerteza | Área de 21 por ano | sinaliza hexágonos de perfil pouco resolvido |

### 3.1 Estado e dinâmica da vegetação nativa (a partir do módulo de degradação)

> **Pendente:** esta seção se baseia no ATBD v2 (maio de 2026), que o Mario considera desatualizado. Ele vai buscar a versão correspondente à col. 11; revisar a seção e o plano de cada vetor quando chegar.

O módulo de degradação do MapBiomas (ATBD v2, beta) mapeia **vetores de degradação** sobre a vegetação nativa, ano a ano, de 1986 a 2024 [D]. Eles descrevem estado (configuração) e dinâmica (exposição ao longo do tempo) e podem ser resumidos por hexágono como fração da vegetação nativa do hexágono.

| Vetor | O que é (paráfrase do ATBD) | Resumo por hexágono proposto | Base no módulo | Plano |
|---|---|---|---|---|
| Identificação de fragmentos | Fragmentos de nativa contíguos, conectividade de 8 vizinhos | número de fragmentos; densidade de fragmentos | LULC 10.1 | recalcular com a col. 11 (fora do GEE: componentes conexos grandes) |
| Tamanho do fragmento | Cada pixel recebe a área do fragmento inteiro; limiares de 5 a 5.000 ha | % da nativa em fragmentos < 25, 25–100, 100–1.000 e ≥ 1.000 ha | LULC 10.1 | recalcular; resumir pelo pixel evita cortar fragmentos na borda do hexágono |
| Área de borda | Nativa a até 30, 60, 90, 120, 150, 300, 600 ou 1.000 m de um uso antrópico; entre classes nativas não há borda | % da nativa a até 90 m e a até 300 m (a escolher) | LULC 10.1 | recalcular no GEE (distância euclidiana) |
| Idade da borda | Anos seguidos como borda, zerando quando deixa de ser | % da borda com ≥ 10 anos; idade média | LULC 10.1 | recalcular |
| Isolamento | Fragmentos pequenos (≤ 25, 50 ou 100 ha) longe (≥ 5, 10 ou 20 km) de fragmentos-fonte (≥ 100, 500 ou 1.000 ha); separa vegetação "florestal" (inclui savana) e "não florestal"; feito a 100 m | % da nativa em fragmentos isolados (uma combinação de limiares) | LULC 10.1 | recalcular ou usar o do módulo |
| Morfologia (MSPA) | Núcleo, borda, corredor, ramo, trampolim, perfuração | % da nativa em cada classe morfológica | LULC 10.1 | recalcular (fora do GEE) ou usar o do módulo |
| Frequência de fogo | Vezes que o pixel queimou | % da nativa por classe de frequência, separando F de S e C | Fogo 4.1 | usar Fogo col. 5 (cicatriz independe da LULC; cruzar com a col. 11) |
| Tempo desde o último fogo | Anos desde a última queima | mediana na nativa queimada | Fogo (col. 2 ou 4.1, o texto diverge) | usar Fogo col. 5 |
| Idade da vegetação secundária | Anos de regeneração após desmatamento | área por classe de idade (< 5, 5–15, ≥ 15 anos) | produto de desmatamento e vegetação secundária sobre LULC 10.1 | usar o asset da col. 11 (`..._deforestation_secondary_vegetation_v5`) |
| Distúrbio de dossel e corte seletivo | Queda de NDFI em formação florestal e floresta alagável; corte seletivo como subconjunto | % da floresta com distúrbio desde 2000; área com corte seletivo | Landsat, só Amazônia Legal, 1988–2024 | usar o do módulo, com máscara da col. 11 |

**Leitura ecológica do ATBD** [D, paráfrase]: fragmentos menores perdem espécies por falta de área e de recolonização; a borda altera microclima e favorece espécies de distúrbio, e o efeito cresce com a idade da borda; fragmentos pequenos e longe de fontes têm maior risco de extinção local; fogo é vetor de degradação em florestas, mas em savanas e campos depende do regime (frequência acima da natural degrada).

**Conflito com a D11 (só col. 11):** os vetores de paisagem do módulo foram calculados sobre a LULC **col. 10.1** e os de fogo sobre o **Fogo col. 4.1** [D]. Usá-los junto com a col. 11 mistura coleções. Duas saídas: (a) recalcular os vetores com a col. 11, usando o código aberto do módulo (`github.com/mapbiomas/brazil-degradation`) e o pacote `lsmetrics`; (b) usar os produtos do módulo como exceção documentada, só como indicadores de estado, sem cruzar classe a classe com a col. 11. Borda, idade da borda e vegetação secundária são simples de refazer no GEE; fragmentos, tamanho e morfologia pedem processamento fora do GEE, porque os componentes conexos do GEE vão até 1.024 pixels (cerca de 92 ha).

**Inconsistências do ATBD v2:** o período aparece como 1986–2023 na introdução e 1986–2024 na seção de métodos; a frequência de fogo é descrita para 1986–2023 com 38 classes; o tempo desde o último fogo cita o Fogo col. 2, enquanto a introdução cita o Fogo 4.1. IDs dos assets da versão 2 não estão no documento [L]; a base de conhecimento só tem os da versão 1 (`*_col9_v1`, `projects/mapbiomas-workspace`, acesso a verificar).

## 4. Cuidados de interpretação (da base de conhecimento)

1. **Pastagem e savana se confundem**, sobretudo no Cerrado. Na col. 11, a omissão de pastagem é de cerca de 25% no início da série e 12% nos anos recentes, confundida principalmente com formação florestal e savânica [D, apêndice Pastagem]. A perda de S e C tem mais incerteza que a de F.
2. **Regeneração curta é suprimida por desenho:** o filtro de falsa regeneração transforma em 21 de 1 a 3 anos de vegetação nativa entre períodos de uso, e de 2023 em diante classes nativas não substituem 21 no Cerrado [D]. Vegetação secundária jovem fica subestimada [C].
3. **A série incorpora o MapBiomas Alerta** (vegetação com alerta confirmado vira 15 ou 21) [D]. Validar transições com o Alerta é circular [C].
4. **Transições lentas** (campo↔savana, degradação, regeneração) não devem ser justificadas pela acurácia oficial por classe; a referência de validação é frágil em bordas e transições (`07`, E04 [E]).
5. **Biomas:** o MapBiomas usa o mapa do IBGE de 2025 [D]. Desde 28/12/2026 a grade tem os biomas de 2025 (`kb/grade/biomas_2025_hexagonos.md`); usar as colunas `_2025`. Totais por bioma somados por hexágono dominante ainda diferem da plataforma nas bordas; para comparar, ponderar pelas frações de bioma ou recortar pelo limite no GEE.
6. **1985 não é o início da perda.** Na Mata Atlântica, a maior parte já tinha ocorrido; perda desde 1985 sempre acompanhada do estado (% de nativa).

## 5. Execução prevista

- Grade: os hexágonos com área no Brasil (`frac_brasil > 0`) sobem como asset no GEE, em SIRGAS 2000 geográfico.
- Uma exportação por hexágono e por ano, com a área de cada classe (`ee.Image.pixelArea` agrupada por classe). Os níveis 1 a 3, os grupos F/S/C e as porcentagens são calculados depois, em Python, a partir dessa tabela.
- Uma exportação de transições por grupo (grupo em 1985 × classe em 2025, e os pares 1985→2000 e 2000→2025) e uma de estabilidade.
- Script a escrever depois das decisões em aberto (`kb/especies_ameacadas.md`, D11).
