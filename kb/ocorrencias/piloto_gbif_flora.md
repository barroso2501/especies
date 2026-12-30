---
titulo: Piloto — flora do Brasil no GBIF (diagnóstico de viés, D4/D5)
grupo: OCORRÊNCIAS (flora)
visao_geral: kb/especies_ameacadas.md
scripts: scripts/preparar_ocorrencias_gbif.py, scripts/mapa_vies_gbif.py, scripts/reconciliar_gbif_ffb.py
processado_em: 2026-12-19
status: primeira rodada; parâmetros do cenário padrão são candidatos, não decididos
---

# Piloto: flora do Brasil no GBIF

## 1. Proveniência

| Item | Valor |
|---|---|
| Download | GBIF.org (2026) GBIF Occurrence Download https://doi.org/10.15468/dl.4qrtve (chave 0010018-261214114630708) |
| Consulta | OccurrenceStatus = Detected; Country = Brazil; TaxonKey = Plantae; HasCoordinate = true; HasGeospatialIssue = false |
| Registros | 5.885.625, de 1.194 datasets e 369 publicadores; 45.072 espécies (speciesKey) |
| Formato | simples (CSV com tabulação, 50 colunas, 3,9 GB), convertido para Parquet (352 MB) |
| Integridade | SHA-256 do zip: `045fc67fe9dc570ebc4002025d3fedcba3760fa3821904b2a193654923d21c85` |
| Lista de datasets | `datasets_download_usage_0010018-261214114630708.tsv` (atribuição; soma confere com o total) |
| Data exata do download | [PREENCHER a partir da página do download] |
| Licenças | CC BY 4.0: 4,73 M; CC BY-NC 4.0: 0,60 M; CC0: 0,56 M (coluna `license` mantida) |

Termos: citar o DOI, manter o identificador de cada registro em redistribuições (`gbifID`, `occurrenceID`, `datasetKey`) e respeitar a licença de cada registro.

Dados brutos e preparados ficam fora do repositório (tamanho). Eles podem ser regenerados a partir do DOI e dos scripts.

## 2. O que o formato simples tem e não tem

- Tem: `coordinateUncertaintyInMeters`, `basisOfRecord`, `institutionCode`, `catalogNumber`, `recordedBy`, `recordNumber`, `license`, `establishmentMeans`, `issue`.
- **Não tem** `informationWithheld` nem `dataGeneralizations`. As ocultas do iNaturalist são identificadas pela combinação `datasetKey` do iNaturalist + incerteza acima de 20 km.

## 3. Achados

1. **Incerteza desconhecida na maioria dos espécimes.** 96% dos 4,99 M espécimes não têm `coordinateUncertaintyInMeters`. Quando há valor, a mediana é de 20,7 km. O critério único de incerteza da D4 não se aplica só por essa coluna e precisa de indicadores indiretos.
2. **Pontos massivos.** 256 coordenadas exatas concentram 1.000 registros ou mais cada (627.814 registros, 11%). São de três tipos, ainda sem separação:
   - georreferenciamento grosseiro: graus inteiros, como (−18,0; −44,0) e (−5,0; −63,0);
   - ponto próximo ao **centro geográfico do Brasil**, em São José do Xingu (MT), com cerca de 28 mil registros em dois pontos, de herbários estrangeiros, com registros de cerca de 200 anos diferentes;
   - coordenada de cidade ou sede (Brasília, Salvador, São Paulo, Campinas) **ou** sítio muito amostrado de verdade (Reserva Ducke em Manaus, Santa Teresa no ES, Una e Camacan na BA).

   Classificar exige revisão ponto a ponto.
3. **O centroide do polígono municipal do IBGE não detecta nada.** O número de registros perto do centroide cresce como uma distribuição uniforme (250 m: 4.206; 500 m: 10.639; 1 km: 31.518; 2 km: 120.475), sem excesso nas distâncias curtas. Os herbários não usam esse centroide. Os pontos massivos sugerem a **sede municipal**, que pede outra base do IBGE (sedes ou localidades). O marcador `f_centroide_mun` fica no arquivo, mas fora do filtro.
4. **Duplicatas.** Por coletor + número + ano + espécie, há cerca de 17% de duplicatas entre os espécimes. Por instituição + número de catálogo entre datasets, só cerca de 2% (101 mil registros). Parte dos herbários aparece duas vezes, com publicação própria e via Herbário Virtual Reflora (ex.: HUEFS, ALCB, CEN, FURB), possivelmente com códigos diferentes. A unidade do mapa é o **evento de coleta**, não o registro.
5. **Identificação automática.** "Pl@ntNet automatically identified occurrences" (58.591 registros) tem identificação feita por algoritmo, sem confirmação. Foi marcado e excluído do cenário padrão.
6. **speciesLink não aparece como publicador.** Nenhum dataset tem speciesLink ou CRIA no título. A sobreposição com o speciesLink precisa ser medida por coleção e número de catálogo, não por dataset.
7. **Composição.** Espécimes: 85%; observações humanas: 13% (iNaturalist: 290.638). 15% dos registros identificados em gênero ou acima.

## 4. Cenário padrão (candidato)

| Marcador | Critério | Registros | No filtro `usar`? |
|---|---|---|---|
| `f_tipo_excluido` | planta viva cultivada, fóssil, citação de material | 9.284 | sim |
| `f_id_automatica` | Pl@ntNet com identificação automática | 58.591 | sim |
| `f_oculta_inat` | iNaturalist com incerteza > 20 km | 19.022 (3.934 espécies) | sim |
| `f_incerteza_alta` | incerteza declarada > 5 km | 181.051 | sim |
| `f_uma_casa` | as duas coordenadas com ≤ 1 casa decimal (cerca de 11 km) | 148.212 | sim |
| `f_duas_casas` | as duas com 2 casas (cerca de 1,1 km) | 454.111 | não (marcado) |
| `f_ponto_massivo` | ≥ 1.000 registros na mesma coordenada exata | 627.814 | não (marcado) |
| `f_centroide_mun` | ≤ 500 m do centroide do polígono municipal | 10.639 | não (sem sinal, §3.3) |
| `f_acima_especie` | identificado acima de espécie | — | não (filtrar por métrica) |
| `f_reuso_hist_gps` | mesma coordenada com registro ≤ 1940 e ≥ 2000 (D6, variante A) | 449.448 | pendente |
| `f_reuso_amp50` | mesma coordenada com amplitude ≥ 50 anos (D6, variante B) | 761.639 | pendente |

Coluna `periodo` (D6): `historico`, `pre_gps`, `transicao`, `gps` e `sem_ano`. Em eventos únicos do cenário padrão: histórico 56.620 (1,4%); pré-GPS 631.866 (15,1%); transição 511.786 (12,2%); GPS 2.771.661 (66,3%); sem ano 211.003 (5,0%).

Resultado: 5.421.988 registros no filtro, que somam **4.182.936 eventos únicos**.

Sensibilidade do limiar de incerteza: > 1 km: 239.809; > 5 km: 181.051; > 10 km: 150.236.

## 5. Primeiro mapa de viés

Eventos únicos por hexágono, com os pontos massivos ainda incluídos:

| Recorte | Eventos | Hexágonos com registro |
|---|---|---|
| Todos | 4.164.650 | 17.244 de 21.880 |
| Espécimes | 3.673.360 | 17.014 |
| Observações | 423.139 | 6.412 |

O total do mapa é menor que o do §4 porque exclui as células com `frac_brasil` = 0.

Arquivos gerados: `mapa_vies_gbif_plantae.png` e `..._por_hex.parquet`.

**Leitura visual, ainda não quantificada:**
- As observações se concentram no Sul, no Sudeste, na costa e ao longo de rios e estradas da Amazônia.
- Os espécimes cobrem bem mais o interior.
- O oeste da Amazônia (AM, AC) tem muitos hexágonos sem nenhum registro nas duas fontes.

## 5.1 Reconciliação com a FFB (19/12/2026)

Script: `scripts/reconciliar_gbif_ffb.py`. O casamento é por binômio: primeiro o nome interpretado pelo GBIF (`species`); se falhar, o nome publicado (`verbatimScientificName`), porque o backbone do GBIF às vezes converte para um nome que a FFB não reconhece (ex.: *Vismia guianensis* convertida para *Psorospermum guineense*).

| Casamento | Eventos | % |
|---|---|---|
| nome aceito (`species`) | 3.201.002 | 92,4 |
| via sinônimo (`species`) | 135.154 | 3,9 |
| nome aceito (verbatim) | 76.393 | 2,2 |
| via sinônimo (verbatim) | 6.638 | 0,2 |
| sinônimo ambíguo | 2.945 | 0,1 |
| sem casamento | 41.870 | 1,2 |

37.353 espécies da FFB casadas. Origem pelos eventos: nativa 91,9%; exótica 4,2% (ex.: *Lantana camara*, *Hedychium coronarium*, *Psidium guajava*); sem informação de origem na FFB 2,6%; fora da FFB 1,3%.

- "Sem informação" quer dizer que a FFB não lista UF nativa nem exótica para a espécie. Não é o mesmo que exótica.
- "Fora da FFB" mistura exóticas não listadas, grafias diferentes e erros de identificação.
- O casamento ignora o autor, então homônimos não são detectados.

## 5.2 Revisão dos pontos massivos e regra D6 aplicadas (20/12/2026)

- **Revisão manual** dos 256 pontos ([planilha](https://claude.ai/artifact/MnZCarcsUVvTvXmzQUSU35), revisão 279). As classes ficaram gravadas em `dados/ocorrencias/gbif_plantae_br/pontos_massivos_revisados.csv`.

| Classe | Pontos | Registros | Efeito |
|---|---|---|---|
| grosseiro | 95 | 280.295 | sai do mapa |
| sede ou cidade | 64 | 145.593 | sai do mapa (inclui as coordenadas de herbário) |
| sítio real | 92 | 194.064 | fica; prevalece sobre a regra D6 |
| projeto pontual | 5 | 7.862 | fica; prevalece sobre a regra D6 |

- **D6, variante A:** 415.505 registros saem por coordenada reutilizada no tempo, já descontados os pontos que a revisão manteve.
- **Novo funil:** 4.953.776 registros no filtro, que somam **3.836.175 eventos únicos** (antes, 4.182.936).
- **Atualização de 24/12/2026:** a preparação passou a ler `pontos_massivos_revisados_todos.csv`, que soma aos 256 pontos do GBIF os 9 pontos massivos do speciesLink revisados pelo Mario (ver `kb/ocorrencias/specieslink_api.md` §9.3). Sete dessas coordenadas também têm registros no GBIF (cerca de 4,4 mil). Com isso, saem do filtro 1.793 registros (Reserva Ducke, grosseiro; Chapada dos Guimarães e Lavras, sede ou cidade), e o cenário padrão fica com **4.951.983 registros e 3.835.116 eventos únicos**. Os mapas de viés e de completude ainda usam a versão anterior; a diferença é de 0,03% dos eventos.
- **Atualização de 24/12/2026 (2):** com os 8 pontos da parte 3 do speciesLink revisados (o arquivo combinado tem agora 256 + 17 pontos), saem mais 121 registros do GBIF (Colombo e Ilha de Itamaracá, sede ou cidade). Cenário padrão: **4.951.862 registros e 3.835.001 eventos únicos**.
- **Atualização de 24/12/2026 (3):** com os 11 pontos da parte 4 do speciesLink (arquivo combinado: 256 + 28 pontos), saem mais 2.793 registros do GBIF: Ilha de Maracá e Viruá (grosseiro) e Uruguaiana, Guaíba, Passo Fundo, Porto Nacional e Sapucaia do Sul (sede ou cidade). O ponto do Jardim Botânico de Porto Alegre, classificado como sítio real, continua no filtro. Cenário padrão: **4.949.069 registros e 3.832.706 eventos únicos**.

## 5.3 Completude do inventário de flora nativa (20/12/2026)

Script: `scripts/mapa_completude.py`. Mapa: `mapa_completude_flora_nativa.png`. Tabela por hexágono: `..._por_hex.parquet`.

- **Base:** eventos únicos do cenário padrão, identificados até espécie, de espécies nativas segundo a FFB. São 2.891.446 eventos em 16.628 hexágonos.
- **Métrica:** cobertura amostral de Chao & Jost (2012), estimada só em hexágonos com pelo menos 20 eventos **e** pelo menos 10 espécies. O mínimo de espécies foi acrescentado porque 62 hexágonos com menos de 10 espécies apareciam com cobertura ≥ 0,8. Eram projetos concentrados em poucas espécies, não inventários de flora.

| Cobertura | Hexágonos | % dos 21.880 |
|---|---|---|
| estimada | 8.631 | 39,4 |
| ≥ 0,5 | 5.529 | 25,3 |
| ≥ 0,7 | 2.831 | 12,9 |
| ≥ 0,8 | 1.430 | 6,5 |
| ≥ 0,9 | 366 | 1,7 |

**Leitura**
- A completude alta se concentra na Mata Atlântica do Sul e do Sudeste (com destaque para o nordeste do RS e a serra catarinense), no Distrito Federal e entorno, e no sul da Bahia.
- Na Amazônia, há hexágonos isolados com cobertura alta, provavelmente parcelas de inventário (ex.: PPBio), dentro de grandes áreas sem dados.

**Ressalvas**
1. A cobertura mede a completude da **amostra** do hexágono, não da flora inteira dos seus 40 mil ha. Uma parcela de 1 ha bem inventariada tem cobertura alta e representa um só hábitat.
2. Eventos são tratados como unidades de amostra. Duplicatas não detectadas, como grafias diferentes do coletor, inflam f1 e **subestimam** a cobertura.
3. Correlação entre log(eventos) e cobertura (hexágonos com pelo menos 20 eventos): r = 0,55. A cobertura acrescenta informação ao esforço bruto, mas não é independente dele.

## 6. Pendências

- [x] Revisão dos 256 pontos massivos → §5.2 (20/12/2026).
- [x] Reconciliação com a FFB → §5.1 (19/12/2026).
- [x] Mapa de completude → §5.3 (20/12/2026).
- [ ] Riqueza padronizada por cobertura (rarefação até cobertura 0,8; Chao & Jost 2012) nos hexágonos bem amostrados. É um passo em direção à inferência, fora do escopo estrito da D4: decidir antes.
- [ ] Refazer o mapa de viés (§5) com o cenário padrão novo e a camada de "localização incerta".
- [ ] Obter as sedes municipais do IBGE e testar a coincidência com os pontos massivos e com as coordenadas de duas casas.
- [ ] Decidir os limiares do cenário padrão (incerteza de 5 km; ponto massivo com 1.000 registros) e se Pl@ntNet fica fora.
- [ ] Registrar a data exata do download.
- [ ] Medir a sobreposição com o speciesLink por coleção e número de catálogo (pendência da chave de API).
- [ ] Quantificar o viés: densidade por hexágono contra distância a estradas, cidades e Unidades de Conservação, por fonte.
