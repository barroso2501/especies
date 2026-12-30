---
titulo: Ocorrências — speciesLink, API web service v1.0
grupo: OCORRÊNCIAS (flora e fauna)
visao_geral: kb/especies_ameacadas.md
projeto: Espécies Ameaçadas (integração ocorrências × MapBiomas)
fonte_principal: https://specieslink.net/ws/1.0/
fontes_complementares:
  - https://specieslink.net/data_sharing_terms/v1
  - https://specieslink.net/search/docs/manual-busca-specieslink-pt.pdf
  - https://cria.org.br/docs/bigcria/big_202601.pdf
  - Canhos et al. 2022, Biota Neotropica 22, doi:10.1590/1676-0611-BN-2022-1394
consultado_em: 2026-12-14
atualizado_em: 2026-12-24 (partes 2 a 4 em §9.3–§9.6; cobertura nacional completa)
status: rascunho inicial — documentação lida via extração automática; itens marcados [VERIFICAR] precisam de checagem direta
---

# speciesLink — API web service v1.0

## 1. O que é

- Rede mantida pelo **CRIA** (Centro de Referência em Informação Ambiental, associação sem fins lucrativos, Campinas) que integra registros de ocorrência de **coleções biológicas** (maioria dos dados) e, em menor parte, observações.
- A API dá acesso programático a: metadados de provedores (instituições, coleções, datasets) e **registros de ocorrência** (individuais ou agregados por geohash).
- Diferencial relevante para este projeto: os registros já vêm **indexados com uso/cobertura do MapBiomas**, **variáveis bioclimáticas** e **categoria de ameaça da lista brasileira**.

## 2. Acesso

| Item | Valor |
|---|---|
| URL base | `https://specieslink.net/ws/1.0/` |
| Método | HTTP GET, parâmetros na query string |
| Resposta | JSON; buscas de ocorrência retornam **GeoJSON** (Point para registros individuais, MultiPolygon para agrupados) |
| Autenticação | `apikey=<chave>` obrigatório em toda chamada (omitido nos exemplos da documentação) |
| Obtenção da chave | Cadastro gratuito em specieslink.net (nome, e-mail, instituição, senha, motivação de uso); chaves gerenciadas no perfil |
| Nomes de parâmetro | Case-insensitive |

**Lacunas da documentação:** não há informação visível sobre limite de taxa (rate limit), formato de erros ou versão/data da documentação. [VERIFICAR]

## 3. Endpoints

| Endpoint | Função | Exemplo |
|---|---|---|
| `info` | Metadados: idiomas, tipos de instituição, tipos de coleção (hierarquia em *modified preorder tree*), redes. Aceita `lang` | `info?lang=pt-br` |
| `participants` | Todas as coleções/instituições participantes, hierarquizadas | `participants` |
| `ins/{sigla}/` ou `ins/{id}/` | Dados de uma instituição. Aceita `lang` | `ins/USP/`, `ins/393/` |
| `col/{sigla}/` ou `col/{id}/` | Dados de uma coleção. Aceita `lang` | `col/ESA/`, `col/8/` |
| `dts/{id}/` | Dados de um dataset | `dts/8/` |
| `search` | Registros de ocorrência (individuais ou agrupados) | ver §4 |

## 4. `search` — filtros

### 4.1 Filtros básicos (campos Darwin Core)

`institutionCode`, `collectionCode`, `collectionID`, `catalogNumber`, `basisOfRecord`, `kingdom`, `phylum`, `class`, `order`, `family`, `genus`, `specificEpithet`, `infraspecificEpithet`, `scientificName`, `scientificNameAuthorship`, `identifiedBy`, `yearIdentified`, `typeStatus`, `recordedBy`, `recordNumber`, `yearCollected`, `country`, `stateProvince`, `county`, `locality`, `occurrenceRemarks`, `barcode`

- Vários aceitam **múltiplos valores separados por vírgula** (ex.: `barcode=UEC180250,UEC006758`).
- `basisOfRecord`: `PreservedSpecimen`, `LivingSpecimen`, `FossilSpecimen`, `HumanObservation`, `MachineObservation`, `MaterialSample`.
- `catalogNumber` aceita também `empty` / `nonempty`.

### 4.2 Filtros especiais

| Parâmetro | Valores | Observação |
|---|---|---|
| `bbox` | `lon1+lat1+lon2+lat2` (WGS84, graus decimais; canto inferior-esquerdo → superior-direito) | Recorte espacial retangular |
| `landuse_1`, `landuse_year_1` | Código de classe MapBiomas + ano (4 dígitos) | Doc da API indica **1985–2021** — ver §7 |
| `landuse_2`, `landuse_year_2` | Idem, segundo filtro | Permite combinar duas condições (ex.: classe X em 1985 e classe Y em ano posterior) [VERIFICAR semântica: AND?] |
| `redlist` | `CR`, `PEX`, `EN`, `EW`, `EX`, `RE`, `VU` | **Lista brasileira**, não IUCN global — ver §7 |
| `coordinates` | `yes`, `no`, `original`, `suspect`, `consistent`, `automatic`, `blocked`, `absent` | ver §5 |
| `synonyms` | `algaebase`, `dsmz`, `moure`, `flora2020`, `gbif`, `mycobank` | Expansão de sinonímia por dicionário taxonômico |
| `phonetic` | `yes`/`no` (padrão `no`) | Busca fonética nos campos taxonômicos |
| `typus` | `yes`/`no` | Só material-tipo |
| `scope` | `a` animais, `p` plantas, `b` abrangente, `m` microrganismos, `f` fósseis | |
| `images` | `yes`/`no` | Só registros com imagem |

### 4.3 Paginação (somente registros individuais)

- `offset`: índice (base 0) do primeiro registro.
- `limit`: padrão **200**, máximo **5000**.
- Toda página traz `numberReturned`; a primeira também `numberMatched`.
- `limit=0` → retorna apenas a contagem (útil para dimensionar a extração antes de paginar).

### 4.4 Agrupamento espacial

- `groupby=geohash` (único modo disponível).
- `precision`: em km, padrão 500.
- `above`: inteiro positivo ou `max_limit` — só agrega se o total exceder esse valor; caso contrário devolve registros individuais.

## 5. Qualidade das coordenadas (filtro `coordinates`)

| Valor | Significado |
|---|---|
| `original` | Coordenada fornecida pelo provedor |
| `consistent` | Passou nos testes de consistência |
| `suspect` | Falhou em ≥1 teste. O manual descreve explicitamente apenas um teste: **ponto fora do município declarado** |
| `automatic` | Atribuída pelo speciesLink **a partir do município** (registro sem coordenada original), com "erro máximo" associado e tag "coordenada por município" |
| `blocked` | Bloqueada pelo curador (não transmitida) |
| `absent` | Sem descrição na documentação [VERIFICAR] |

**Implicação para cruzamento com MapBiomas (30 m):** registros `automatic` carregam incerteza da ordem do tamanho do município — inutilizáveis para extração por pixel. Usar, no mínimo, `coordinates=consistent`; avaliar `coordinatePrecision` quando preenchido.

## 6. Saídas (`output`)

| `output` | Campos |
|---|---|
| `dwc` (padrão) | modified, institutionCode, collectionCode, collectionID, catalogNumber, basisOfRecord, kingdom, phylum, class, order, family, genus, specificEpithet, infraspecificEpithet, scientificName, scientificNameAuthorship, identifiedBy, yearIdentified, monthIdentified, dayIdentified, typeStatus, recordedBy, recordNumber, fieldNumber, yearCollected, monthCollected, dayCollected, eventTime, continentOcean, country, stateProvince, county, locality, decimalLongitude, decimalLatitude, verbatimLatitude, verbatimLongitude, coordinatePrecision, minimumElevationInMeters, maximumElevationInMeters, minimumDepthInMeters, maximumDepthInMeters, sex, preparationType, individualCount, previousCatalogNumber, relationshipType, relatedCatalogItem, occurrenceRemarks, barcode |
| `modelling` | Subconjunto do dwc voltado a modelagem (sem dia de coleta, elevação/profundidade, sexo, etc.) |
| `coords` | genus, specificEpithet, decimalLongitude, decimalLatitude, verbatimLatitude, verbatimLongitude, coordinatePrecision |

Complementos (só com `output=dwc`):
- `withlanduse` → adiciona valores de uso/cobertura MapBiomas por registro.
- `withbioclim` → adiciona variáveis bioclimáticas por registro.

A documentação **não informa** nomes das variáveis adicionadas, fonte/resolução do bioclim, coleção MapBiomas nem método de extração (pixel no ponto? buffer?). [VERIFICAR com chamada real]

## 7. Pontos críticos para o projeto (integração com MapBiomas e espécies ameaçadas)

**7.1 Versão do MapBiomas — inconsistência entre fontes.**
- A página da API cita anos **1985–2021** para os filtros `landuse_*` (compatível com Coleção 7).
- O boletim do CRIA de jan/2026 relata atualização para **MapBiomas Brasil Coleção 10** e **Panamazônia Coleção 6**.
- Hipótese mais provável: a página da API está desatualizada e os dados indexados são da Col. 10. **Não confirmado.** Teste: consultar `landuse_year_1=2023` e ver se retorna registros.
- Consequência: a legenda/códigos de classe mudam entre coleções; o valor que vem do speciesLink pode não corresponder à coleção que usaremos (Col. 10 ou 11). **Recomendação: tratar o MapBiomas do speciesLink como conveniência de triagem e refazer a extração nós mesmos (GEE) com a coleção de referência do projeto.**

**7.2 Atribuição de uso do solo a registros antigos.** O manual indica que coletas anteriores a 1985 também recebem uso do solo "indexado para esse período" — ou seja, o ano 1985 é aplicado como proxy. Isso é extrapolação temporal: o uso em 1985 não descreve o habitat de uma coleta de 1950. Filtrar por `yearCollected` antes de interpretar.

**7.3 Filtro `redlist`: lista nacional, desatualizada.** As categorias do filtro (`CR`, `PEX`, `EN`, `EW`, `EX`, `RE`, `VU`) são da avaliação nacional, não da IUCN global. O código `PEX` e a combinação de categorias correspondem à **Portaria 148/2022**, que reunia flora e fauna. Essa portaria foi substituída em 2026:
- **Flora:** Portaria 1.783/2026 (categorias VU, EN, CR, CR (PE)).
- **Fauna:** Portarias 1.704/2026 (terrestre, usa CR (PE)) e 1.667/2026 (aquáticos, sem marcação PE).

**Regra do projeto (decisão D2 em `kb/especies_ameacadas.md`):** não usar `redlist=` para selecionar espécies nem para atribuir categoria. Baixar as ocorrências pelo nome e atribuir a categoria localmente a partir dos CSVs das listas vigentes (`kb/flora/` e `kb/fauna/`). [VERIFICAR se o speciesLink já atualizou o filtro.]

**7.4 Natureza dos dados.** Registros de coleção são **presença-only**, com viés de amostragem forte (proximidade de estradas, centros de pesquisa, UCs, taxonomistas ativos). Ausência de registro não é ausência da espécie. Qualquer métrica "espécie × classe de uso" precisa de controle de esforço amostral.

**7.5 Duplicatas.** Duplicatas de herbário (mesmo espécime distribuído em várias coleções) são comuns em plantas; o portal tem ferramenta de duplicatas, mas a API não expõe filtro equivalente na documentação lida. Deduplicar por `recordedBy` + `recordNumber` + data + coordenada. [VERIFICAR]

**7.6 Taxonomia.** Os dicionários de nomes são atualizados a cada ~6 meses com reindexação completa → o resultado de uma mesma consulta pode mudar no tempo. Para reprodutibilidade, salvar o JSON bruto com data de extração.

## 8. Termos de uso e citação

- Dados textuais: **CC BY 4.0** (uso livre, inclusive comercial, com atribuição e indicação de alterações).
- Imagens: **CC BY-SA 4.0**.
- Atribuição deve identificar os **provedores** (coleções), que são os detentores dos dados.
- O portal gera, na opção "Como citar", a lista de filtros usados, total de registros e coleções/contagens — não há um formato fixo de citação. Pela API, essa informação deve ser reconstruída a partir de `institutionCode`/`collectionCode` dos registros.
- Referência da rede: Canhos D.A.L. et al. 2022. speciesLink: rich data and novel tools for digital assessments of biodiversity. *Biota Neotropica* 22. doi:10.1590/1676-0611-BN-2022-1394.

## 9. Exemplos de chamadas

```
# contagem antes de extrair
search?scientificname=araucaria+angustifolia&limit=0&apikey=KEY

# espécie, só coordenadas consistentes, paginando
search?scientificname=araucaria+angustifolia&coordinates=consistent&offset=0&limit=5000&apikey=KEY

# ameaçadas (CR+EN+VU) em um bbox, com uso do solo e bioclim
search?redlist=CR,EN,VU&bbox=-50+-20+-45+-15&coordinates=consistent&withlanduse=yes&withbioclim=yes&apikey=KEY

# filtro por classe MapBiomas em um ano
search?landuse_1=<codigo>&landuse_year_1=2020&apikey=KEY

# agregação por geohash
search?groupby=geohash&precision=300&bbox=-71.11992+-9.35051+-49.29183+2.56214&apikey=KEY
```

Observações: (a) múltiplos valores em `redlist` com vírgula é suposição baseada no comportamento de outros filtros [VERIFICAR]; (b) o exemplo da documentação `yearcolledted` parece erro de digitação de `yearcollected`.

## 9.1 Download e piloto do DF (22/12/2026)

**Script:** `scripts/baixar_specieslink.py`. Roda no computador do Mario, porque o ambiente do Claude não alcança o speciesLink. Filtros: `kingdom=Plantae`, `country=Brazil`, por UF e por classe de coordenada (`consistent`, `suspect`, `automatic`).

**Comportamento da API observado:**
- As **coordenadas vêm na geometria** do GeoJSON, não nas propriedades.
- Os nomes das propriedades vêm **em minúsculas** (`catalognumber`, `institutioncode`).
- As propriedades fora do conjunto esperado aparecem como `collectionid`, `verbatimlatitude`, `verbatimlongitude`, `occurrenceremarks`, elevação, `preparationtype` e outras. O script as guarda na coluna `props_extras`.
- **Contagens de UFs grandes são lentas ou caem:** AM levou 8 minutos e BA ficou mais de uma hora até o servidor derrubar a conexão. O script baixa sem depender da contagem.
- As três classes de coordenada somam exatamente o total de `coordinates=yes`. Verificado em AC, AL, AM e AP.
- A primeira versão do script perdia coordenadas e campos. Arquivos baixados antes de 22/12/2026, 16:09, devem ser descartados.

**DF (208.061 registros):**

| Classe | Registros | No retângulo do DF | Coordenadas distintas |
|---|---|---|---|
| consistent | 149.696 | 99,8% | 16.241 |
| suspect | 20.023 | 64,0% | 4.021 |
| automatic | 38.342 | 100% | **1** (todas no mesmo ponto) |

- Campos preenchidos: instituição 97,5%, catálogo 95%, nome científico 99,5%, coletor 98%, número 97,4%, ano 98,8% (de 1814 a 2026).
- `basisOfRecord` não é padronizado: além dos valores DwC aparecem `S`, `V`, `Amost`, `Extra`, `Carpo`. Normalizar antes de usar.
- País escrito de quatro jeitos ("Brasil", "Brazil", "BR", "BRASIL").
- 27.321 repetições de instituição + coleção + catálogo.

**Sobreposição com o GBIF (DF):**
- Por **instituição + número de catálogo**, só 47,8% aparecem no GBIF. Esse valor subestima a sobreposição: IBGE e Cenargen dão 0%, porque os números de catálogo ou as siglas (CEN no GBIF) diferem.
- Por **evento de coleta** (primeira palavra do coletor + número + ano, contra o GBIF do Brasil inteiro): **91,7%** dos registros `consistent` já estão no GBIF, e 92,5% dos `suspect`. Nos `automatic`, só 31%.
- **Ganho real do speciesLink no DF:** cerca de 11 mil eventos novos com coordenada consistente, contra cerca de 19 mil novos com coordenada só de município, que não servem para a grade. Por coleção, o ganho se concentra no Cenargen/CEN (39% dos eventos no GBIF) e no IBt (62%).
- **Leitura, a confirmar em outras UFs:** o conteúdo exclusivo do speciesLink é, em boa parte, de registros sem coordenada própria. Para o diagnóstico na grade, o acréscimo no DF é de cerca de 8% em eventos. O DF tem herbários fortes que publicam nos dois sistemas, então não deve representar UFs com coleções pequenas e regionais.

## 9.2 Parte 1: AC, AL, AM, AP, BA, CE, DF (23/12/2026)

**Arquivos:** `specieslink_plantae_part1.zip`, com 1.704.287 registros. Todos foram baixados com a versão corrigida do script. AC, AL, AM e AP batem exatamente com as contagens da API.

**Preparação:** `scripts/preparar_ocorrencias_specieslink.py`, no mesmo padrão do GBIF.
- Ficam fora do filtro `usar`: coordenada do município, coordenada suspeita, tipo excluído, uma casa decimal, ponto revisado como grosseiro ou sede, e coordenada reutilizada no tempo (D6-A).
- O casamento com a FFB chega a cerca de 96% dos registros identificados até espécie. Os outros 15% do total estão só em gênero.

| UF | Registros | No filtro | Eventos utilizáveis | Eventos ausentes do GBIF | % novos |
|---|---|---|---|---|---|
| AC | 73.488 | 25.798 | 20.665 | 2.669 | 12,9 |
| AL | 80.338 | 17.989 | 14.871 | 534 | 3,6 |
| AM | 337.650 | 165.324 | 118.286 | 34.463 | 29,1 |
| AP | 38.753 | 18.391 | 13.048 | 1.303 | 10,0 |
| BA | 859.176 | 422.231 | 268.921 | 17.020 | 6,3 |
| CE | 106.821 | 38.749 | 28.784 | 5.939 | 20,6 |
| DF | 208.061 | 111.113 | 84.669 | 8.616 | 10,2 |
| **Total** | **1.704.287** | **799.595** | **549.244** | **70.544** | **12,8** |

- **Por que mais da metade sai do filtro:** 25% dos registros têm coordenada do município e 20% coordenada suspeita (em AL, 59%). O conteúdo exclusivo do speciesLink está concentrado nesses registros sem coordenada própria.
- **Onde está o ganho:** INPA (34 mil eventos novos, quase todo o ganho do AM), IBGE (11 mil), UnB, FMM, UFBA, UVA e IEPA. O INPA está no GBIF com cerca de 120 mil registros, mas o acervo no speciesLink é maior.
- **Efeito do casamento reforçado** (quatro chaves, D8): a fração de eventos novos caiu de 23% para 12,8%. No AM, de 56% para 29%.

**Efeito na grade** (hexágonos com coordenada consistente do speciesLink nessas UFs, só espécies nativas):

| Medida | Valor |
|---|---|
| Hexágonos nessas UFs | 5.103 |
| Com eventos novos | 2.546 |
| Sem nenhum evento de nativa no GBIF, que passam a ter dados | 678 |
| Passam de menos de 20 para 20 ou mais eventos | 147 |
| Pares hexágono × espécie novos | 22.976 |
| Espécies nativas sem nenhum evento utilizável no GBIF | 394 (8 ameaçadas, EN) |

## 9.3 Parte 2: ES, GO, MA, MG, MS, MT (24/12/2026)

**Arquivos:** `specieslink_plantae_part2.zip`, com 1.901.885 registros, todos da versão corrigida do script (coordenada da geometria presente em 100%). A preparação passou a rodar sobre as partes 1 e 2 juntas, para que pontos massivos e reúso de coordenada sejam avaliados entre UFs; os números da parte 1 mudaram em 2 registros (BA).

| UF | Registros | Coordenada de município | No filtro | Eventos utilizáveis | Eventos ausentes do GBIF | % novos |
|---|---|---|---|---|---|---|
| ES | 246.638 | 39% | 128.681 | 95.758 | 4.266 | 4,5 |
| GO | 290.923 | 27% | 137.149 | 95.305 | 4.682 | 4,9 |
| MA | 87.149 | 19% | 51.001 | 30.872 | 4.899 | 15,9 |
| MG | 854.990 | **53%** | 275.363 | 173.731 | 20.376 | 11,7 |
| MS | 195.326 | 37% | 93.438 | 67.232 | 3.047 | 4,5 |
| MT | 226.859 | 28% | 82.320 | 51.023 | 3.964 | 7,8 |
| **Parte 2** | **1.901.885** | 41% | **767.952** | **513.921** | **41.234** | **8,0** |
| **Partes 1 + 2** | **3.606.172** | 34% | **1.567.534** | **1.063.156** | **111.778** | **10,5** |

- **Onde está o ganho na parte 2:** UnB (8,2 mil eventos novos), UFMG, UFLA, EPAMIG, IBGE, Jardim Botânico de Brasília/FJBPC, UFSJ, UFES, Unifal, PUC Minas e UFMS. Coleções regionais de Minas Gerais respondem por boa parte; 70% dos eventos novos são da era GPS (≥2000).
- **MG** tem o maior volume e a maior fração de coordenadas atribuídas pelo município, que não servem para a grade.
- O padrão da parte 1 se confirma: o conteúdo exclusivo do speciesLink está concentrado em registros sem coordenada própria, e o acréscimo com coordenada utilizável fica entre 4% e 16% por UF, com exceção do AM (29%, INPA).

**Efeito na grade, partes 1 + 2** (13 UFs, só espécies nativas):

| Medida | Parte 1 | Partes 1 + 2 |
|---|---|---|
| Hexágonos nessas UFs | 5.103 | 10.575 |
| Com eventos novos | 2.546 | 4.907 |
| Sem nenhum evento de nativa no GBIF, que passam a ter dados | 678 | 998 |
| Passam de menos de 20 para 20 ou mais eventos | 147 | 264 |
| Pares hexágono × espécie novos | 22.976 | 36.660 |
| Espécies nativas sem nenhum evento utilizável no GBIF | 394 | 654 |
| … dessas, ameaçadas (Portaria 1.783/2026) | 8 EN | 9 EN + 1 CR |

A CR é *Lavoisiera angustifolia* (3 eventos). As ameaçadas presentes só no speciesLink têm de 1 a 6 eventos cada: o ganho é de presença, não de amostra.

**Pontos massivos próprios do speciesLink** (≥1.000 registros na mesma coordenada, fora da revisão do GBIF) com registros no filtro: 9 pontos, cerca de 14 mil registros. O maior está em Lavras, MG (−21,2453, −44,9994; 4,4 mil registros, UFLA/ESAL; localidade mais frequente: Parque Ecológico Quedas do Rio Bonito). Os outros ficam em Igrapiúna (BA, dois pontos: Trilha das Andorinhas e Reserva Ecológica da Michelin), Rio Pardo de Minas (MG), Chapada dos Guimarães (MT, coleta de Malme, 1894–1903), Brasília (DF, Estação Ecológica do Jardim Botânico), Tefé e Manaus (AM, campus do INPA) e Reserva Ducke (AM, só 11 registros no filtro). Revisão manual na planilha "Revisão dos pontos massivos — speciesLink flora" (https://claude.ai/artifact/PBGNjcNnAKuaoNV6o4pgZi), no mesmo formato da revisão do GBIF; tabela de origem em `pontos_massivos_specieslink_revisao.csv`.

**Revisão aplicada (Mario, planilha rev 12, 24/12/2026):** sede ou cidade: Lavras (MG) e Chapada dos Guimarães (MT, coleta de Malme); grosseiro: Reserva Ducke (AM, coordenada com 2 casas); sítio real: os dois de Igrapiúna (BA), Rio Pardo de Minas (MG), Brasília (DF), Tefé (AM) e Manaus/campus do INPA (AM). Resultado em `pontos_massivos_revisados_specieslink.csv`; o script lê `pontos_massivos_revisados_todos.csv` (os 256 do GBIF + os 9 do speciesLink). As tabelas acima já estão com a revisão aplicada: saem cerca de 5,7 mil registros do filtro (Lavras e Chapada), e o acréscimo da parte 2 cai de 8,3% para 8,0%.
- "Sítio real" também libera a coordenada da regra de reúso D6-A. Em Tefé (1819–1996) e Manaus (1955–2025) isso não muda nada agora, porque nenhum dos dois tem registros dos dois lados do corte (≤1940 e ≥2000).
- Sete das 9 coordenadas também têm registros no GBIF (cerca de 4,4 mil). O GBIF foi reprocessado com o arquivo combinado: saem 1.793 registros do seu filtro, e o cenário padrão passa a 3.835.116 eventos únicos (ver `kb/ocorrencias/piloto_gbif_flora.md` §5.2). Nas coordenadas do speciesLink com mais casas decimais que no GBIF (Rio Pardo de Minas, Manaus e Tefé), o arquivo traz as duas grafias.

## 9.4 Parte 3: PA, PB, PE, PI, PR, RJ, RN (24/12/2026)

**Arquivos:** `specieslink_plantae_part3.zip`, com 1.516.977 registros, todos da versão corrigida do script (coordenada da geometria presente em 100%). Preparação rodada sobre as três partes juntas, com `pontos_massivos_revisados_todos.csv`. Os números das partes 1 e 2 mudam em poucas dezenas de registros (AC, AM, BA, DF, ES, MG, MT), porque coordenadas das novas UFs entram na regra de reúso D6-A e na contagem de pontos massivos.

| UF | Registros | Coordenada de município | No filtro | Eventos utilizáveis | Eventos ausentes do GBIF | % novos |
|---|---|---|---|---|---|---|
| PA | 256.742 | 30% | 117.413 | 77.845 | 11.704 | 15,0 |
| PB | 88.616 | 36% | 33.289 | 25.255 | 6.822 | 27,0 |
| PE | 211.724 | **51%** | 68.997 | 45.619 | 8.154 | 17,9 |
| PI | 53.242 | 47% | 20.881 | 14.696 | 3.985 | 27,1 |
| PR | 580.701 | **61%** | 174.537 | 125.471 | 11.200 | 8,9 |
| RJ | 277.161 | **55%** | 84.792 | 61.456 | 15.070 | 24,5 |
| RN | 48.791 | 24% | 31.106 | 21.552 | 6.594 | 30,6 |
| **Parte 3** | **1.516.977** | 50% | **531.015** | **371.894** | **63.529** | **17,1** |
| **Partes 1 a 3 (20 UFs)** | **5.123.149** | 38% | **2.098.489** | **1.435.011** | **175.306** | **12,2** |

- **O acréscimo é maior que nas partes 1 e 2,** sobretudo no Nordeste (PB, PI, RN entre 27% e 31%) e no RJ (24,5%). 78% dos eventos novos são da era GPS (≥2000).
- **Onde está o ganho:** PEDN (4,7 mil), UFOPA, UFRJ, UFPI, UFPA, Embrapa Florestas (CNPF), UnB, INPA, UFCG, UENF e PUCPR.
- **Registros sem sigla de instituição nem de coleção.** Em todas as partes há 354 mil registros sem `institutionCode` e `collectionCode`. Quase todos têm código de barras (HUEFS, SPF) e casam com o GBIF. O problema são 41,5 mil registros que também não têm código de barras: a coleção só aparece no `collectionid` dentro de `props_extras`. A maior é a coleção **719** (32,5 mil registros, 2010–2026, sobretudo PE, com localidades em parcelas, como "RAS, PF05 Q4"). Esses registros respondem por cerca de 17 mil eventos novos (PE, PB, CE, BA, RN), porque a chave de instituição + catálogo não funciona para eles e porque parecem não estar no GBIF. [VERIFICAR] qual coleção é a 719 (endpoint `col/719/`) e se ela publica no GBIF com outro nome; se for monitoramento de parcelas de um único projeto, avaliar como projeto pontual.

**Efeito na grade, partes 1 a 3** (20 UFs, só espécies nativas):

| Medida | Partes 1 + 2 | Partes 1 a 3 |
|---|---|---|
| Hexágonos nessas UFs | 10.575 | 14.149 |
| Com eventos novos | 4.907 | 6.777 |
| Sem nenhum evento de nativa no GBIF, que passam a ter dados | 998 | 1.446 |
| Passam de menos de 20 para 20 ou mais eventos | 264 | 342 |
| Pares hexágono × espécie novos | 36.660 | 52.461 |
| Espécies nativas sem nenhum evento utilizável no GBIF | 654 | 907 |
| … dessas, ameaçadas (Portaria 1.783/2026) | 9 EN + 1 CR | 18 EN + 3 CR + 3 VU |

**Pontos massivos novos** com registros no filtro: 8, cerca de 9,8 mil registros. Cachoeiras de Macacu (RJ, Glaziou, 1801–1973), Patos (PB, UFCG), Londrina (PR, Fazenda Figueira, 2002–2004), Oriximiná (PA, viveiro da Mineração Rio do Norte, coordenada com 2 casas), Itupiranga (PA, Eletronorte, 1994–1999), Colombo (PR, Embrapa Florestas), Ilha de Itamaracá (PE) e Reserva Biológica União (RJ, só 23 no filtro). Acrescentados às linhas 11–18 da mesma planilha de revisão; tabela de origem em `pontos_massivos_specieslink_revisao_part3.csv`.

## 9.5 Coleção 719 = HRSN (UNIVASF) e revisão dos pontos da parte 3 (24/12/2026)

**Coleção 719.** Os 32,5 mil registros que só trazem `collectionid` = 719 são do **HRSN, Herbário de Referência do Sertão Nordestino (UNIVASF)**. A identificação se apoia em dois indícios independentes:
- **Dados:** 19.160 desses registros casam com `UNIVASF / HRSN` no GBIF por número de catálogo + binômio. No GBIF, os registros de Fontana em PE estão sobretudo em UNIVASF/HRSN (4,6 mil, 2014–2022).
- **Pesquisa do Mario** (texto de fonte secundária, não conferido): A.P. Fontana é André Paviotti Fontana, que trabalha no monitoramento de vegetação do Projeto de Integração do São Francisco; as coletas conjuntas com J.M. dos Santos estão depositadas sobretudo no HRSN.
- [VERIFICAR] com o endpoint `col/719/` da API.

**Correção no script** (`preparar_ocorrencias_specieslink.py`): constante `COLECAO_POR_ID = {"719": "UNIVASF"}`. Quando o registro não tem `institutionCode`, a sigla vem do `collectionid` e passa a valer na chave 3 (instituição + catálogo). Nova coluna `inst_atribuida_por_id`. Dos 32,5 mil registros do HRSN, sobram 1.926 eventos novos, provavelmente coletas posteriores a 2022 que o GBIF ainda não tem.

**Revisão da parte 3 (planilha, rev 22):** sítio real para Cachoeiras de Macacu (Glaziou), Londrina, Itupiranga e Reserva Biológica União; projeto pontual para Oriximiná; sede ou cidade para Patos, Colombo e Ilha de Itamaracá. Aplicada ao speciesLink e ao GBIF (o arquivo `pontos_massivos_revisados_todos.csv` passa a ter os 256 + 17 pontos). No GBIF saem mais 121 registros; o cenário padrão fica com **3.835.001 eventos únicos**.

**Situação atual, 20 UFs** (substitui os números das tabelas de §9.2–§9.4 onde diferirem; as mudanças estão em PE, PB, CE, BA, RN e AL, pelo HRSN, e no PR e PB, pela revisão):

| UF | Registros | No filtro | Eventos utilizáveis | Eventos ausentes do GBIF | % novos |
|---|---|---|---|---|---|
| AC | 73.488 | 25.798 | 20.665 | 2.669 | 12,9 |
| AL | 80.338 | 17.989 | 14.871 | 418 | 2,8 |
| AM | 337.650 | 165.313 | 118.278 | 34.463 | 29,1 |
| AP | 38.753 | 18.391 | 13.048 | 1.303 | 10,0 |
| BA | 859.176 | 422.228 | 268.919 | 15.166 | 5,6 |
| CE | 106.821 | 38.749 | 28.784 | 3.531 | 12,3 |
| DF | 208.061 | 111.113 | 84.669 | 8.616 | 10,2 |
| ES | 246.638 | 128.675 | 95.754 | 4.265 | 4,5 |
| GO | 290.923 | 137.149 | 95.305 | 4.682 | 4,9 |
| MA | 87.149 | 51.001 | 30.872 | 4.899 | 15,9 |
| MG | 854.990 | 275.347 | 173.722 | 20.376 | 11,7 |
| MS | 195.326 | 93.438 | 67.232 | 3.047 | 4,5 |
| MT | 226.859 | 82.283 | 50.998 | 3.964 | 7,8 |
| PA | 256.742 | 117.413 | 77.845 | 11.704 | 15,0 |
| PB | 88.616 | 31.612 | 24.288 | 2.453 | 10,1 |
| PE | 211.724 | 68.025 | 45.541 | 2.055 | 4,5 |
| PI | 53.242 | 20.881 | 14.696 | 3.980 | 27,1 |
| PR | 580.701 | 173.413 | 124.506 | 10.466 | 8,4 |
| RJ | 277.161 | 84.792 | 61.456 | 15.070 | 24,5 |
| RN | 48.791 | 31.106 | 21.552 | 5.911 | 27,4 |
| **Total** | **5.123.149** | **2.094.716** | **1.433.001** | **159.038** | **11,1** |

| Medida (20 UFs, só nativas) | Antes da correção | Atual |
|---|---|---|
| Eventos do speciesLink ausentes do GBIF | 175.306 | 159.038 |
| Hexágonos com eventos novos | 6.777 | 6.706 |
| Sem nenhum evento de nativa no GBIF, que passam a ter dados | 1.446 | 1.446 |
| Passam de menos de 20 para 20 ou mais eventos | 342 | 342 |
| Pares hexágono × espécie novos | 52.461 | 51.207 |
| Espécies nativas sem nenhum evento utilizável no GBIF | 907 | 865 |
| … dessas, ameaçadas (Portaria 1.783/2026) | 18 EN + 3 CR + 3 VU | 18 EN + 3 CR + 3 VU |

**Leitura:** com o HRSN corrigido, PE cai de 18% para 4,5% de eventos novos e PB de 27% para 10%. O Nordeste deixa de ser exceção; os maiores acréscimos ficam no AM (29%, INPA), RN e PI (27%) e RJ (24,5%). A correção mostra que a fração de eventos novos é sensível a falhas de metadado de coleção. Os casos com 0% de registros no GBIF por coleção merecem a mesma checagem antes de interpretar o acréscimo como conteúdo exclusivo.

## 9.6 Parte 4: RO, RR, RS, SC, SE, SP, TO — cobertura nacional completa (24/12/2026)

**Arquivos:** `specieslink_plantae_part4.zip`, com 1.798.128 registros, todos da versão corrigida do script. O SP tem 707 mil registros, quase o dobro do GBIF para o estado (369 mil), com os grandes herbários paulistas presentes (IBt, ESALQ, UNICAMP, SPSF). Não há contagem da API para conferir o total do SP. [VERIFICAR] no log do download.

**Nova chave de casamento (3b): sigla da coleção + catálogo.** Algumas coleções estão no GBIF com a mesma sigla de coleção e outra sigla de instituição (RON, HSTM, HUENF, IAN). A chave 3b tirou cerca de 3,8 mil eventos da conta de novos (sobretudo no ES, pelo HUENF). Em RON e HSTM quase nada mudou: os números de catálogo também diferem entre as duas redes.

| UF | Registros | Coordenada de município | No filtro | Eventos utilizáveis | Eventos ausentes do GBIF | % novos |
|---|---|---|---|---|---|---|
| RO | 88.047 | 16% | 50.235 | 34.068 | 9.192 | 27,0 |
| RR | 67.975 | 18% | 36.149 | 26.334 | 7.939 | 30,1 |
| RS | 499.608 | 70% | 106.240 | 61.232 | 8.412 | 13,7 |
| SC | 319.146 | 48% | 138.908 | 91.200 | 5.810 | 6,4 |
| SE | 53.847 | 18% | 23.174 | 15.724 | 287 | 1,8 |
| SP | 707.137 | 54% | 207.013 | 137.883 | 36.085 | 26,2 |
| TO | 62.368 | 14% | 40.558 | 27.000 | 3.380 | 12,5 |
| **Parte 4** | **1.798.128** | 52% | **602.277** | **393.441** | **71.105** | **18,1** |
| **Brasil (27 UFs)** | **6.921.277** | 42% | **2.696.975** | **1.826.430** | **228.273** | **12,5** |

**Checagem por coleção** (todas as UFs; tabela completa em `specieslink_colecoes_acrescimo.csv`, coleções com 1.000 ou mais eventos novos). As que respondem pelo acréscimo caem em três grupos:

1. **Coleções que não publicam no GBIF** (nenhum registro no GBIF com a sigla da instituição nem a da coleção). Exemplos: PEDN, UFPI/HDELTA, EPAMIG/PAMG, FEMACT/MIRR, Embrapa Florestas (CNPF/HFC), UFT/HTO, FJBPC/AFR, FEPAGRO/BLA, UFCG, UFSJ, UFLA/ESAL, UVA, CETI/HJBOP, PUC Minas, Unifal, UFPA/HATM. Para essas, o casamento parcial vem só das duplicatas em outros herbários. **É conteúdo exclusivo de fato**, sem indício de falha de metadado.
2. **Coleções grandes que publicam nas duas redes, com acervo maior no speciesLink:** INPA (42 mil eventos novos; 60% casam), UnB (13 mil; 85%), IBGE/HRB e IBGE (15 mil), UNIR/RON e UFOPA/HSTM. O acréscimo é plausível, mas parte pode ser duplicata com catálogo e número de coleta escritos de outro jeito. A amostra conferida à mão (pendência de D8) deve começar por essas.
3. **Registros que não são espécimes de herbário ou estão fora do escopo terrestre:**
   - **FAPESP/SinBiota:** 24,4 mil eventos novos, quase todos no SP, `basisOfRecord` = Occurrence, sem número de coleta (casam só pela chave 4). É a base de dados do programa BIOTA/FAPESP, com registros de inventários de projetos (coletor mais frequente: Giselda Durigan). Explica a maior parte do acréscimo do SP (26%).
   - **UnB/HbVirtFlBras:** 4,8 mil eventos, observações de 1825 a 1840 sem número de catálogo, derivadas do Herbário Virtual da Flora do Brasil. Repetem espécimes históricos de herbários europeus, georreferenciados depois. Já caem no período histórico (D6).
   - **FMM/FMM:** 2,7 mil eventos, MachineObservation sem coletor, 2009–2023, no DF.
   - **Algas, cianobactérias e coleções OBIS_BR:** MCN-FZBRS/HAS-Algae-Cyanobacteria, IBt/SP-Algae e as coleções OBIS_BR (algas marinhas e mangue, muitas sem coletor). Entre as espécies nativas que só o speciesLink tem, **725 de 1.288 são algas**.

**Peso dos grupos na base integrada** (só nativas):

| Grupo (FFB) | Eventos GBIF | Eventos speciesLink novos | Espécies speciesLink |
|---|---|---|---|
| Angiospermas | 2.627.698 | 131.964 | 15.594 |
| Samambaias e licófitas | 153.162 | 4.896 | 663 |
| Briófitas | 74.633 | 4.950 | 711 |
| Algas | 42.818 | 7.965 | 1.111 |
| Gimnospermas | 4.295 | 114 | 13 |

**Efeito na grade, Brasil (27 UFs, só nativas):**

| Medida | 20 UFs | 27 UFs |
|---|---|---|
| Eventos do speciesLink ausentes do GBIF | 159.038 | 228.273 |
| Hexágonos com eventos novos | 6.706 | 8.316 |
| Sem nenhum evento de nativa no GBIF, que passam a ter dados | 1.446 | 1.697 (1.625 deles com espécime de planta terrestre) |
| Passam de menos de 20 para 20 ou mais eventos | 342 | 412 |
| Pares hexágono × espécie novos | 51.207 | 63.739 |
| Espécies nativas sem nenhum evento utilizável no GBIF | 865 | 1.288 (725 algas) |
| … dessas, ameaçadas (Portaria 1.783/2026) | 18 EN + 3 CR + 3 VU | 20 EN + 4 CR + 4 VU |

**Pontos massivos novos** com registros no filtro: 11, cerca de 12 mil registros, nas linhas 19–29 da planilha de revisão. Quatro são pontos de coleta de algas do MCN-FZBRS em lagoas e rios do RS; os outros são Viruá (RR, INPA, coordenada com 2 casas), Uruguaiana e Guaíba (RS, PUCRS), Reserva da FAB em Porto Nacional (TO), Jardim Botânico de Porto Alegre, Ilha de Maracá (RR) e o campus da UPF em Passo Fundo (RS). Tabela de origem em `pontos_massivos_specieslink_revisao_part4.csv`.

**Revisão da parte 4 aplicada (planilha, rev 35, 24/12/2026):** sede ou cidade: Sapucaia do Sul, Uruguaiana, Guaíba, Porto Nacional (Reserva da FAB) e Passo Fundo; grosseiro: Viruá (Caracaraí) e Ilha de Maracá (Amajari); sítio real: os dois pontos de Viamão, o Jardim Botânico de Porto Alegre e Eldorado do Sul. O arquivo combinado tem agora 256 pontos do GBIF + 28 do speciesLink. Sete dessas coordenadas também estão no GBIF: saem 2.793 registros do filtro do GBIF, e o cenário padrão do GBIF fica com **4.949.069 registros e 3.832.706 eventos únicos**. O speciesLink fica com **226.380 eventos novos** (12,4%); RR cai para 27,6% e TO para 10,5%. Efeito na grade: 1.697 hexágonos ganham dados e 412 passam a suficientes (sem mudança); 63.170 pares hexágono × espécie novos; 1.270 espécies nativas só no speciesLink.

**Situação por UF, 27 UFs** (antes da revisão da parte 4; RR, RS e TO mudaram depois dela) (substitui as tabelas de §9.2–§9.5 onde diferirem):

| UF | Eventos utilizáveis | Eventos ausentes do GBIF | % novos |
|---|---|---|---|
| AC | 20.665 | 2.663 | 12,9 |
| AL | 14.871 | 409 | 2,8 |
| AM | 118.278 | 34.425 | 29,1 |
| AP | 13.048 | 1.299 | 10,0 |
| BA | 268.919 | 15.079 | 5,6 |
| CE | 28.784 | 3.456 | 12,0 |
| DF | 84.669 | 8.614 | 10,2 |
| ES | 95.754 | 3.270 | 3,4 |
| GO | 95.305 | 4.674 | 4,9 |
| MA | 30.872 | 4.837 | 15,7 |
| MG | 173.722 | 20.246 | 11,7 |
| MS | 67.232 | 3.026 | 4,5 |
| MT | 50.998 | 3.960 | 7,8 |
| PA | 77.845 | 11.683 | 15,0 |
| PB | 24.288 | 2.326 | 9,6 |
| PE | 45.541 | 2.003 | 4,4 |
| PI | 14.696 | 3.977 | 27,1 |
| PR | 124.506 | 10.366 | 8,3 |
| RJ | 61.444 | 15.006 | 24,4 |
| RN | 21.552 | 5.849 | 27,1 |
| RO | 34.068 | 9.192 | 27,0 |
| RR | 26.334 | 7.939 | 30,1 |
| RS | 61.232 | 8.412 | 13,7 |
| SC | 91.200 | 5.810 | 6,4 |
| SE | 15.724 | 287 | 1,8 |
| SP | 137.883 | 36.085 | 26,2 |
| TO | 27.000 | 3.380 | 12,5 |

**Decisões tomadas em D9 (24/12/2026), em `kb/especies_ameacadas.md`:** algas fora das análises, mantidas como registro; SinBiota, HbVirtFlBras e FMM mantidos. Com isso, o speciesLink fica com 217.820 eventos em análise; 1.659 hexágonos ganham dados, 395 passam a suficientes, 562 espécies nativas só no speciesLink (28 ameaçadas). As duas questões eram:
- **Escopo taxonômico:** manter as algas nas análises de viés e riqueza ou restringir às plantas terrestres (angiospermas, gimnospermas, samambaias e licófitas, briófitas). Vale para as duas fontes.
- **Tipo de evidência:** como tratar SinBiota (inventários), HbVirtFlBras (observações históricas derivadas) e FMM (MachineObservation sem coletor).

## 9.7 Teste de duplicação do SinBiota no SP (24/12/2026)

**Pergunta (D9, teste crítico, item 1):** os eventos do SinBiota, que não têm número de coleta e só casam com o GBIF pela chave 4, repetem eventos do GBIF? Script: `scripts/teste_duplicacao_sinbiota_sp.py`. Universo: hexágonos com coordenada consistente do speciesLink do SP (787 hexágonos), só nativas em análise, base antes da chave 4 tolerante. Referência: os outros eventos novos do speciesLink no SP que são espécimes.

**Correção:** a primeira rodada deste teste tinha um erro no cálculo de proximidade: eventos sem nenhum vizinho no GBIF ficavam fora do denominador, o que inflava as porcentagens (93% e 70% a menos de 100 m). A tabela abaixo é a corrigida. As medidas de pares novos e de rarefação não tinham o erro.

| Grupo | Eventos | GBIF com a mesma espécie e ano a < 100 m | a < 1 km | a < 5 km | Pares hexágono × espécie novos por evento | Espécie já presente no hexágono |
|---|---|---|---|---|---|---|
| SinBiota | 17.327 | 60,8% | 62,1% | 64,9% | 0,015 | 97,9% |
| Outros espécimes do speciesLink (referência) | 5.977 | 6,6% | 7,5% | 9,0% | 0,443 | 44,6% |

**Rarefação** (espécies esperadas em 50 e 100 eventos, nos mesmos hexágonos com e sem os eventos do SinBiota): com o SinBiota, a mediana fica 0,4 espécie abaixo a 50 eventos (155 hexágonos) e 1,0 abaixo a 100 eventos (136 hexágonos). Tirar o SinBiota não reduz as espécies por evento.

**Leitura:**
- Cerca de 60% dos eventos do SinBiota têm um par no GBIF com a mesma espécie, no mesmo ano, a menos de 100 m, contra 7% na referência. É duplicação que a chave 4 não pegava, porque ela exige a mesma coordenada em 3 casas decimais e o nome igual ao publicado.
- Os outros cerca de 40% têm a espécie já presente no hexágono, mas em outro ano ou mais longe: são ocorrências repetidas, não duplicatas demonstráveis. Ficam na base (D9).
- Em conjunto, o SinBiota soma esforço sem somar informação nova: 0,015 par hexágono × espécie novo por evento, contra 0,44 na referência.
- **Peso no SP:** o SinBiota está em 162 hexágonos, com mediana de 11% dos eventos do hexágono; é maioria em só 2.

**Regra aplicada (aceita pelo Mario em 24/12/2026): chave 4 tolerante,** em `scripts/integrar_ocorrencias_flora.py`. Um registro do speciesLink sem número de coleta sai como duplicata quando o GBIF tem evento com o mesmo nome aceito na FFB, no mesmo ano, a até 1 km. Vale para todos os registros sem número (constante `APENAS_SINBIOTA = False`), mas quase só atinge o SinBiota:

| | Retirados pela regra |
|---|---|
| SinBiota | 11.422 |
| Outros registros sem número de coleta (25,5 mil candidatos) | 739 |

Efeito na base: o speciesLink passa de 226.380 para **214.219 eventos** (206.132 em análise). Os pares hexágono × espécie novos ficam praticamente iguais (59.969, eram 59.970), os 1.659 hexágonos que ganham dados e os 395 que passam a suficientes não mudam. A regra tira redundância sem tirar informação.

## 9.8 Correção: pontos fora da grade e mapas da base integrada (24/12/2026)

**Erro encontrado ao refazer os mapas.** A integração não descartava eventos cujo hexágono não tem área no Brasil. Isso afetou as duas fontes: 18.181 eventos do GBIF e 10.050 do speciesLink. São dois casos:
- pontos de litoral um pouco mar adentro (Camaçari, Coruripe, Salvador, Tamandaré);
- coordenadas com sinal trocado ou latitude e longitude invertidas, como 29°N 50°E para Torres (RS) ou −46°, −23° para Jacareí (SP). No speciesLink, esses pontos vinham classificados como `consistent`.

Os mapas nunca usaram esses pontos, porque a junção com a grade já os descartava. Mas as métricas de efeito do speciesLink os contavam: cada hexágono fora da grade aparecia como "hexágono sem GBIF que passa a ter dados". **Os valores dessa métrica em §9.2–§9.7 estão inflados** e ficam substituídos pelos daqui. A integração agora recebe a grade e descarta esses eventos (`removidos_fora_da_grade` no JSON).

**Efeito do speciesLink, valores corrigidos** (27 UFs, só nativas em análise):

| Medida | Antes da correção | Corrigido |
|---|---|---|
| Eventos do speciesLink na base | 214.219 | 204.169 (196.913 em análise) |
| Eventos do GBIF na base | 3.832.706 | 3.814.525 (3.765.710 em análise) |
| Hexágonos sem nenhum evento de nativa no GBIF, que passam a ter dados | 1.659 | **320** |
| Passam de menos de 20 para 20 ou mais eventos | 395 | 338 |
| Pares hexágono × espécie novos | 59.969 | 54.682 |
| Espécies nativas sem nenhum evento utilizável no GBIF | 562 | 549 (27 ameaçadas: 20 EN, 4 CR, 3 VU) |

**Mapas** (`scripts/mapa_esforco_completude_integrada.py`; saídas `mapa_flora_integrada_esforco.png`, `_completude.png`, `_por_hex.parquet`, `_resumo.json`):
- **Esforço:** 3.962.623 eventos em análise em 17.545 dos 21.880 hexágonos com área no Brasil. Espécimes: 3.489.343 eventos em 17.335 hexágonos. Observações, inventários e registros sem tipo: 473.280 eventos em 8.805 hexágonos, concentrados no Sudeste, no Sul e nas capitais.
- **Completude** (nativas, Chao & Jost 2012, n ≥ 20 e S ≥ 10): cobertura estimada em 8.964 hexágonos; 1.417 com cobertura ≥ 0,8 (6,5% do país), contra 1.416 só com o GBIF.
- **O que o speciesLink muda:** 320 hexágonos passam a ter dados, 333 passam a ter cobertura estimável e 40 sobem para ≥ 0,8, sobretudo na Amazônia, no Maranhão e no interior do Sudeste. Ao mesmo tempo, 50 hexágonos caem para menos de 0,8: o speciesLink traz espécies com um só registro (singletons), que baixam a cobertura estimada. O saldo nacional é praticamente nulo (+1). **O ganho do speciesLink é de alcance (onde há dados), não de completude.**

## 10. Pendências para a próxima rodada

- [x] Processar as 27 UFs do speciesLink e regerar a base integrada (D8), §9.2–§9.6.
- [x] Classificar os 11 pontos massivos da parte 4 e reaplicar a preparação (§9.6).
- [x] Escopo decidido em D9 (24/12/2026): algas ficam como registros, fora das análises; SinBiota, HbVirtFlBras e FMM ficam, porque o diagnóstico é sobre ocorrências.
- [x] Classificar os 8 pontos massivos da parte 3 e reaplicar a preparação (§9.5).
- [x] Coleção 719 identificada como HRSN/UNIVASF pelos dados e tratada no script (§9.5). [VERIFICAR] na API (`col/719/`).
- [x] Coleções com acréscimo alto checadas (§9.6): sem nova falha de metadado do tipo HRSN; chave 3b acrescentada.
- [ ] Conferir à mão uma amostra do casamento por evento (cerca de 100 casos por UF) para estimar os erros nos dois sentidos.
- [x] Classificar os 9 pontos massivos próprios do speciesLink e reaplicar a preparação (§9.3, 24/12/2026).
- [x] GBIF reprocessado com `pontos_massivos_revisados_todos.csv` (24/12/2026).
- [ ] Verificar com o CRIA o significado dos `basisOfRecord` não padronizados (S, V, Amost, Extra, Carpo).
- [x] Baixar UFs de perfis diferentes e medir a sobreposição → §9.2.
- [ ] Obter apikey e fazer chamadas-teste para resolver todos os [VERIFICAR].
- [ ] Confirmar coleção MapBiomas e anos disponíveis em `landuse_*` / `withlanduse`.
- [ ] Identificar fonte e resolução das variáveis de `withbioclim`.
- [ ] Confirmar qual versão da lista o filtro `redlist` usa (presumido: 148/2022).
- [x] Status de ameaça: só as listas nacionais, atribuídas localmente (decisões D1 e D2 em `kb/especies_ameacadas.md`).
- [x] Comparar cobertura com GBIF → §9.1 (DF, 22/12/2026); estender a outras UFs.
