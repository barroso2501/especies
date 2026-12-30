---
titulo: Métricas do MapBiomas Coleção 11 por hexágono — especificação
grupo: USO E COBERTURA (MapBiomas)
visao_geral: kb/especies_ameacadas.md (decisão D11)
projeto: Espécies Ameaçadas (integração ocorrências × MapBiomas)
fontes:
  - Base de conhecimento MapBiomas do Mario (pasta KB_MapBiomas no Google Drive, versão 0.11, captura 2026-10-15/2026-11-18): 03_produtos_assets.md, 04_legenda_lulc.md, 05_atbds.md, 06_metodos_col11.md, 07_pontos_de_atencao.md
  - MapBiomas, Factsheet Coleção 11 (12/08/2026)
  - MapBiomas, ATBD do Módulo de Degradação, versão 2 (beta), maio de 2026, enviado pelo Mario (25/12/2026)
  - MapBiomas, Factsheet do Módulo de Degradação, versão 2.1 (29/10/2026)
criado_em: 2026-12-25
status: especificação em discussão; nada calculado ainda
---

# Métricas do MapBiomas Coleção 11 por hexágono

As marcas [D], [C], [H], [L] e [E] seguem a base de conhecimento do MapBiomas (documentado, inferido do código, hipótese, lacuna, externo não documentado). Esta especificação parafraseia aquela base; para citar em trabalho, usar os documentos originais.

## 1. Dados de entrada

| Item | Valor | Fonte |
|---|---|---|
| Produto | LULC Coleção 11, 30 m, 1985–2025 | `03_produtos_assets.md` [D]; factsheet col. 11 |
| Asset | `projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3` | `03_produtos_assets.md` [D], gerado do `user-toolkit` @ `332116ce`; reconferido em 28/12/2026 no commit `2dfb446a` (17/12/2026), sem mudança |
| Bandas | uma por ano, `classification_AAAA`, 1985 a 2025 | [D] script oficial `mapbiomas-user-toolkit-calculate-area-using-vector.js`, que usa a col. 11 com esse nome (conferido em 28/12/2026) |
| Legenda | 33 códigos, iguais aos da seção 2 e às culturas do nível 4; não há código para "sem dado" | [D] CSV oficial da col. 11 (`legend_code_mapbiomas_brazil_collection_11.csv`), conferido em 28/12/2026 |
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
- **Vegetação nativa no módulo de degradação é mais estreita.** O módulo considera nativas as formações florestal, savânica, mangue, floresta alagável, restinga arbórea, campo alagado, campestre e restinga herbácea; afloramento rochoso (29), apicum (32) e água não geram borda [D, ATBD Degradação v2, seções 2.1 e 2.4]. Na máscara de fragmentos, porém, o código inclui 29 e 32 [C] (§3.1). Nosso grupo C inclui 29 e 32. Como o 29 da col. 11 inclui vegetação rupestre, ele fica, mas os resultados saem também sem 29 e 32 (sensibilidade) para comparar com o módulo.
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

> **Estado em 28/12/2026 (corrigido no mesmo dia, após aviso do Mario):** o produto vigente é a **versão 2.1, lançada em 29/10/2026, sobre a LULC col. 11 e o Fogo col. 5**, período oficial 1986–2024 [D, factsheet v2.1]. O ATBD publicado (v2, beta, maio de 2026) descreve a versão anterior (col. 10.1 e Fogo 4.1) e ainda não foi atualizado. Usá-lo para conceitos, não para citar dados, anos ou classes. Avaliação completa e perguntas para a equipe: [Módulo de degradação do MapBiomas nos hexágonos](https://claude.ai/artifact/KbjinNKkb651ssbiCreJXd).
>
> **Proposta de 28/12/2026, superada pela decisão de 29/12/2026 (ver "País", abaixo):** usar o produto 2.1 pronto, sem recalcular, em quatro métricas: (1) % da nativa em fragmentos ≤ 50, ≤ 100 e > 1.000 ha; (2) % da nativa a até 150 m de uso antrópico (30 e 300 m como sensibilidade); (3) % de F queimada e, à parte, frequência média de fogo em S e C; (4) % da nativa que é secundária (produto v5 da col. 11). Anos: 1986, 2000 e 2024. Recalcular só a borda numa amostra, para testar a classe 21 e a reprodutibilidade, ou tudo, se os rasters não forem liberados. Fora: isolamento, morfologia, número de fragmentos e corte seletivo. Dossel só como complemento da Amazônia; idade da borda e tempo desde o fogo, adiados. A tabela de vetores abaixo (25/12/2026) descreve a v2; suas colunas "Base no módulo" e "Plano" estão superadas.

**Conferido nas tabelas 11.1a da versão nova** (`github.com/dh-conciani/forest-exposure-brazil`, `data/raw/col11/`, 18/12/2026; vão de 1985 a 2025):
- A soma da borda em 2024 reproduz o factsheet: 37 Mha a até 30 m e 102 Mha a até 150 m.
- 29 e 32 entram nos fragmentos e ficam fora da borda, do fogo e da vegetação secundária.
- A idade da borda é calculada por distância, como diz o ATBD. A suspeita de idade única até 7 km, levantada pelo código, não se confirma nas estatísticas; no raster, [VERIFICAR].
- **77 e 84:** o factsheet diz que 77 é somada à savana e 84 à área úmida [D]. **As tabelas 11.1a não trazem 7, 77 nem 84, nem somadas a outra classe** (conferido em 29/12/2026: as demais classes batem isoladamente); os rasters cobrem 77. Na D11, 77 está em C: não comparar por fisionomia com o módulo na Caatinga.

**Lido só no código** ([C], commit `b45a9c8`):
- Borda calculada por bioma em separado (uso do outro lado do limite não conta). Praia, duna e areal (23) gera borda.
- Rios separam fragmentos fora do Pantanal.
- Dossel e corte seletivo ainda usam a col. 10.1. Isolamento: o script do módulo está na 10.1; há versão col. 11 no repositório do artigo da equipe.
- Corte seletivo só é mapeado em áreas com referência do Imazon ou do INPE [D, ATBD v2, p. 15 do PDF]: zero não é ausência.

**Assets:** os rasters da col. 11 estão em `projects/mapbiomas-brazil/assets/DEGRADATION/COLLECTION-11/` (`public/degradation_edge_area_col11_v1`, `area/degradation_patch_size_col11_<ano>_v1` e outros), usados em scripts da equipe; **leitura confirmada na conta do Mario em 29/12/2026**: distância à borda, idade da borda, frequência de fogo e tamanho do fragmento com 41 anos (1985–2025); tempo desde o fogo, 40 (1986–2025); desmatamento e vegetação secundária, 39 (1987–2025). O raster de idade da borda tem uma banda por ano, sem dimensão de distância; a que distância ela se refere [VERIFICAR]. Script de extração: `degradacao/scripts/degradacao_por_hexagono.js` (país rodado e conferido em 29/12/2026). As fisionomias F/S/C saem da cobertura da col. 11, não das classes do módulo, o que contorna a diferença da classe 77. A lista pública oficial (`mapbiomas/user-toolkit`, 17/12/2026) e as páginas do site só trazem a col. 10.1.

**Teste de 14 hexágonos (29/12/2026; 1985, 2000, 2024 e 2025):** a nativa por fisionomia bate com a tabela de áreas da col. 11 nos 42 pares hexágono-ano comuns (diferença máxima 0,009 ha; 2024 não tem par). Nenhuma violação de ordem ou de soma entre as métricas; nenhuma nativa sem dado de fogo.
- **Fragmentos < 0,5 ha ficam sem valor de tamanho** (`semfrag_*`): o módulo grava hectares inteiros, e o valor zero é mascarado [C, nota da equipe em `forest-exposure-brazil`, `gee/col11/revision_runs/revision_runs.py`, commit `4f367f8`; a ligação com o nosso resíduo é inferência, não vista no raster]. No teste somam 0,03% da nativa, no máximo 0,4% num hexágono, mas 5,4% do grupo C em H-17_-34 (2024). **Somar `semfrag` a `frag50` e `frag100`.** O corte em 50 ha equivale, na prática, a 50,5 ha.

**País (29/12/2026; `degradacao_hexagonos.csv`, 21.884 hexágonos × 1985, 2000, 2024 e 2025): extração validada.**
- Nenhum hexágono faltando ou repetido, nenhuma violação entre métricas, nenhuma nativa sem dado de fogo. A nativa bate com a tabela de áreas da col. 11 (diferença máxima 0,014 ha; 2024 sem par).
- Contra as tabelas 11.1a, soma do Brasil: F difere no máximo 0,025% em todas as métricas. S e C passam disso (até 3,5% na borda de C) porque as tabelas omitem as classes 7, 77 e 84. Em 2025: 0,17, 0,63 e 0,01 Mha.
- Por bioma, a % da nativa difere em até 0,6 ponto (fogo no Pantanal: até 1,2). Aqui o hexágono foi repartido pela fração de área de cada bioma; as somas nacionais batem, logo a diferença é atribuída à divisa [inferência].
- `semfrag`: 0,02% da nativa do país em 2024; passa de 1% em 77 hexágonos-ano (com nativa ≥ 400 ha), máximo 4,0%.
- **77 é cerca de 60% do grupo C da Caatinga em 2024** (0,60 de 0,99 Mha). A decisão sobre 77 define o que C significa ali.
- **Redundância (2024, dentro do bioma, 21.260 hexágonos com ≥ 50% no Brasil e ≥ 400 ha de nativa):** Spearman com a % de nativa, em módulo: fragmento ≤ 100 ha 0,74–0,97; borda 150 m 0,68–0,89; secundária 0,54–0,85; fogo em F 0,04–0,78 (Amazônia a mais alta); fogo em S e C 0,23–0,54. Parte é mecânica, pois a nativa é o denominador. Limiares são quase intercambiáveis na ordenação: 50 × 100 ha e 30 × 150 × 300 m, ≥ 0,97. Na Mata Atlântica, 28% dos hexágonos têm mais de 90% da nativa a até 150 m da borda (saturação).
- **Decidido pelo Mario (29/12/2026, D11):** fogo e vegetação secundária entram; fragmento só como descrição; borda não entra; 77 em C e separada na Caatinga; **ano: 2024**, com 2025 como sensibilidade (teste crítico 11 da D11). O custo de excluir a borda está no teste crítico da D11 (`degradacao/teste/perda_sem_borda.py`).
- **Definições:** secundária = `sec` ÷ (`nat_F`+`nat_S`+`nat_C`), sem 29 e 32, que o CSV não extrai para essa métrica. Fogo = `fogo1_F` ÷ `nat_F` e, à parte, `fogosoma` ÷ `nat` em S e C. A covariável nativa é outra: as 13 classes, com 77, 29 e 32, ÷ `terrestre_ha` (`colecao11/dados/perfil_hexagonos.csv`).
- **77 separada:** a área já está na tabela de áreas. fogo e secundária só da 77 vêm de `degradacao/scripts/degradacao_classe77_caatinga.js` (rodado e conferido em 29/12/2026: área igual à da tabela de cobertura, dif. máx. 0,005 ha; nenhuma métrica passa do grupo C). C sem 77 sai por subtração. A 77 ocorre em 160 hexágonos, todos com Caatinga dominante; em 2024, 95 têm ao menos 400 ha dela, e 20 concentram 57% da área.
- **A 77 se comporta de outro modo na Caatinga (2024):** queimada ao menos uma vez, 1,5% contra 29,6% no restante do campo (savana 15,6%; floresta 6,3%); secundária, 2,2% contra 21,2%. Somada ao campo, ela esconde a diferença.
- **Área da 77: 0,37 Mha em 1985 e 0,60 em 2024**, com só 2,2% de secundária em 2024. O aumento, portanto, não aparece como regeneração. Pode ser troca com outra classe nativa ou efeito de classificação [H]; a tabela de transições, ainda não rodada, pode separar a origem.
- **Tabela final da D11:** `degradacao/dados/metricas_degradacao_d11.csv` (87.536 linhas; 1985, 2000, 2024 e 2025) e o recorte do ano decidido, `metricas_degradacao_d11_2024.csv`, gerados por `degradacao/scripts/montar_metricas_d11.py`, com proveniência ao lado. No recorte de 2024, as porcentagens ficam vazias onde o grupo tem menos de 400 ha (D11, item 9); o arquivo completo não tem corte.
- Scripts e tabela de comparação: `degradacao/teste/`.

**Recorte:** os rasters são calculados no país inteiro e cada pixel leva o tamanho do fragmento completo; basta resumir por hexágono.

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

**Conflito com a D11 (só col. 11): resolvido pela versão 2.1,** feita com a col. 11 e o Fogo 5. Resta a documentação: até sair o ATBD novo, citar o produto (versão 2.1), a data de acesso e o commit do código, e informar que o ATBD publicado é da versão anterior.

**Inconsistências do ATBD v2:** o período aparece como 1986–2023 na introdução e 1986–2024 na seção de métodos; a frequência de fogo é descrita para 1986–2023 com 38 classes; o tempo desde o último fogo cita o Fogo col. 2, enquanto a introdução cita o Fogo 4.1. IDs dos assets da versão 2 não estão no documento; foram localizados em 28/12/2026 na lista do `user-toolkit` (ver acima).

## 4. Cuidados de interpretação (da base de conhecimento)

1. **Pastagem e savana se confundem**, sobretudo no Cerrado. Na col. 11, a omissão de pastagem é de cerca de 25% no início da série e 12% nos anos recentes, confundida principalmente com formação florestal e savânica [D, apêndice Pastagem]. A perda de S e C tem mais incerteza que a de F.
2. **Regeneração curta é suprimida por desenho:** o filtro de falsa regeneração transforma em 21 de 1 a 3 anos de vegetação nativa entre períodos de uso, e de 2023 em diante classes nativas não substituem 21 no Cerrado [D]. Vegetação secundária jovem fica subestimada [C].
3. **A série incorpora o MapBiomas Alerta** (vegetação com alerta confirmado vira 15 ou 21) [D]. Validar transições com o Alerta é circular [C].
4. **Transições lentas** (campo↔savana, degradação, regeneração) não devem ser justificadas pela acurácia oficial por classe; a referência de validação é frágil em bordas e transições (`07`, E04 [E]).
5. **Biomas:** o MapBiomas usa o mapa do IBGE de 2025 [D]. Desde 28/12/2026 a grade tem os biomas de 2025 (`kb/grade/biomas_2025_hexagonos.md`); usar as colunas `_2025`. Totais por bioma somados por hexágono dominante ainda diferem da plataforma nas bordas; para comparar, ponderar pelas frações de bioma ou recortar pelo limite no GEE.
6. **1985 não é o início da perda.** Na Mata Atlântica, a maior parte já tinha ocorrido; perda desde 1985 sempre acompanhada do estado (% de nativa).

## 5. Execução

**Estado em 29/12/2026:** a tabela de áreas rodou no GEE no teste de 14 hexágonos (1985, 2000 e 2025) e passou: soma das classes a menos de 0,003% de 40.000 ha, nenhuma classe fora da legenda, área mapeada compatível com `frac_brasil`. No mesmo dia rodou para o país e passou, com totais iguais aos divulgados pelo MapBiomas (`kb/grade/vies_cobertura_nativa.md`, seção 1). Transições, trajetória e pontos do IFN ainda não rodaram no GEE. **Cuidado visto no teste:** no Pantanal a água muda o denominador terrestre (H-17_-26: 9.106 ha de água em 1985, 1.204 em 2000); comparar anos com `nativa_pct_da_mapeada`. Passo a passo em `colecao11/LEIA-ME.md` (arquivos do projeto).

| Etapa | Arquivo | Saída |
|---|---|---|
| Entradas | `colecao11/scripts/preparar_entradas_gee.py` | grade (21.884 hexágonos) e pontos do IFN (22.605) em shapefile zipado, EPSG:4326 |
| GEE, hexágonos | `colecao11/gee/colecao11_por_hexagono.js` | área por classe e ano; transições classe a classe nos três pares; trajetória 1985–2025 |
| GEE, IFN | `colecao11/gee/colecao11_pontos_ifn.js` | classe no pixel e num círculo de 100 m, 2010–2025 |
| Perfil | `colecao11/scripts/perfil_hexagonos.py` | conferência, nativa, F/S/C, perfil composto, perda por grupo, estabilidade |

- **Nenhum corte é aplicado no GEE.** Os cortes de 10% (presente) e 70% (puro) são provisórios e ficam no script Python.
- **A trajetória guarda os grupos visitados por pixel** com C separado em seco (12, 77, 50), úmido (11, 84), 29 e 32. As decisões em aberto sobre o grupo C e sobre 29 e 32 não exigem rodar o GEE de novo.
- **Limite dessa separação:** se 29 ou 32 saírem da nativa, a contagem de mudanças por pixel continua válida, porque é feita por classe, não por grupo.
- **Sem mapeamento (0):** mar e país vizinho entram como classe própria, para a soma fechar com a área do hexágono.
- **Mudanças por pixel** são contadas com as culturas unidas em temporária e perene: soja para milho não conta.
- **Métricas novas** (borda, fogo, vegetação secundária) entram como uma função e um item na lista da seção 5 do script.
- **Biomas:** usar `bioma_2025` da grade.

### 5.1 Indício para as falhas da malha do IFN

Usar as classes nos pontos como indício, nunca como prova de ausência de árvores: pastagem pode ter árvores isoladas, campo natural é nativa sem árvore, e há confusão entre pastagem e savana no Cerrado. Dos 13.519 nós indefinidos do país, só 132 têm ano de visita; por isso saem todos os anos. Antes de aplicar, calibrar com os nós de situação conhecida (7.619 com árvore, 628 zero e 124 regeneração), lembrando que eles não são uma amostra ao acaso dos indefinidos.
