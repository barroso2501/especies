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
atualizado_em: 2026-12-22 (download por script e piloto do DF em §9.1)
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

## 10. Pendências para a próxima rodada

- [ ] Processar as demais partes do speciesLink e regerar a base integrada (D8).
- [ ] Conferir à mão uma amostra do casamento por evento (cerca de 100 casos por UF) para estimar os erros nos dois sentidos.
- [ ] Classificar os pontos massivos próprios do speciesLink que não coincidem com os revisados no GBIF.
- [ ] Verificar com o CRIA o significado dos `basisOfRecord` não padronizados (S, V, Amost, Extra, Carpo).
- [x] Baixar UFs de perfis diferentes e medir a sobreposição → §9.2.
- [ ] Obter apikey e fazer chamadas-teste para resolver todos os [VERIFICAR].
- [ ] Confirmar coleção MapBiomas e anos disponíveis em `landuse_*` / `withlanduse`.
- [ ] Identificar fonte e resolução das variáveis de `withbioclim`.
- [ ] Confirmar qual versão da lista o filtro `redlist` usa (presumido: 148/2022).
- [x] Status de ameaça: só as listas nacionais, atribuídas localmente (decisões D1 e D2 em `kb/especies_ameacadas.md`).
- [x] Comparar cobertura com GBIF → §9.1 (DF, 22/12/2026); estender a outras UFs.
