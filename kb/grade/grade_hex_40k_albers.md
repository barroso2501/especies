---
titulo: Grade de análise — hexágonos de 40.000 ha em Albers SIRGAS 2000
grupo: GRADE ESPACIAL
visao_geral: kb/especies_ameacadas.md (decisão D5)
projeto: Espécies Ameaçadas (diagnóstico de viés das ocorrências, D4)
script: scripts/gerar_grade_hex_40k_albers.py, depois scripts/classificar_bordas_grade.py
dados: dados/grade/hex_40k_albers.gpkg, dados/grade/hex_40k_albers.parquet, dados/grade/hex_40k_albers_parametros.json, dados/grade/hex_40k_albers_bordas_diagnostico.json (GitHub)
gerado_em: 2026-12-19
status: adotada para o exercício exploratório; compatibilidade com a grade do GT pendente
---

# Grade hexagonal de 40.000 ha

## 1. Especificação

| Item | Valor |
|---|---|
| Projeção | Albers cônica de área igual: `+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 +x_0=5000000 +y_0=10000000 +ellps=GRS80` (datum SIRGAS 2000; parâmetros usuais do IBGE) |
| Área da célula | 40.000 ha (400 km²) em todas as células; conferida no elipsoide em amostra de 500 células |
| Lado | 12.408,06 m |
| Orientação | flat-top |
| Origem | (x, y) = (5.000.000, 10.000.000) m, que é o centro do hexágono H0_0 |
| Identificador | `hex_id` = `H{q}_{r}` (coordenadas axiais); colunas `q` e `r` inteiras |
| Nº de células | 21.947 |
| Limite | IBGE, Malha Municipal Digital 2025, `BR_Pais_2025.shp` (8.509.361 km²), com margem de 1 km |
| Ilhas acrescentadas | Atol das Rocas (−33,80; −3,86) e Arquipélago de São Pedro e São Paulo (−29,35; 0,92): ausentes do `BR_Pais_2025`; entram como círculos de 3 km em torno de posição aproximada |
| Células de borda | inteiras, sem recorte; `frac_brasil` = fração da célula dentro do limite (com as ilhas) |

Distribuição de `frac_brasil`: 20.681 células = 1; 1.203 entre 0 e 1 (borda e costa); 63 = 0 (tocam só a margem de 1 km). A soma de `frac_brasil` × 400 km² dá 8.509.418 km²; a diferença para o IBGE são os 57 km² dos dois círculos das ilhas.

## 1.1 Composição das células de borda (19/12/2026)

Script: `scripts/classificar_bordas_grade.py`, rodado depois da geração. Ele sobrescreve os arquivos da grade e grava `hex_40k_albers_bordas_diagnostico.json`.

| Coluna | Significado |
|---|---|
| `frac_brasil` | terra no território nacional (IBGE + ilhas acrescentadas) |
| `frac_mar` | área marinha |
| `frac_exterior` | terra de outro país |
| `tipo_celula` | `interior`, `costeira`, `fronteira`, `fronteira_costeira`, `fora` |
| `area_suf_terra` | `frac_brasil` ≥ 0,25: apta a mapas de densidade de registros terrestres |
| `area_suf_mar` | `frac_mar` ≥ 0,25: apta a mapas de densidade de registros marinhos |

As três frações somam 1. Nenhuma célula é descartada; as marcações servem de filtro.

| Tipo | Células | Médias (Brasil / mar / exterior) |
|---|---|---|
| interior | 20.681 | 1 / 0 / 0 |
| fronteira | 718 | 0,51 / 0 / 0,49 |
| costeira | 460 | 0,47 / 0,53 / 0 |
| fronteira_costeira | 21 | 0,56 / 0,34 / 0,10 |
| fora | 67 | 0 / 0,48 / 0,52 |

`area_suf_terra`: 21.485 células. `area_suf_mar`: 368 células.

**Regra mar × exterior.** A terra estrangeira vem de um limite mundial simplificado (Natural Earth, via `datasets/geo-countries`). O que sobra da célula, fora do Brasil e fora da terra estrangeira, só conta como mar se tocar o oceano. Senão, é fresta entre os limites e conta como exterior. As frestas somaram cerca de 8.100 km² na fronteira seca: mediana de 1,6 km² por célula, máximo de 211 km² em Roraima. Elas mudam só a divisão entre mar e exterior, nunca `frac_brasil`, que vem só do IBGE.

**Águas interiores seguem o IBGE, que não é uniforme.** A Lagoa dos Patos, a Lagoa Mirim, a Baía de Todos os Santos, a Baía de Paranaguá e a foz do Amazonas estão dentro do polígono do IBGE e contam como terra no Brasil. A Baía de Guanabara está fora do polígono e conta como mar. Nas células dessas águas, a "terra" inclui superfície de água.

**Regra de uso nas métricas.**
- Registros terrestres: densidade normalizada por `frac_brasil` × área, só em células com `area_suf_terra`.
- Registros marinhos: densidade normalizada por `frac_mar` × área, só em células com `area_suf_mar`.
- Nas fronteiras secas, vale só a fração no território nacional.
- Em análises estatísticas, preferir a área como termo de ajuste (*offset*) a dividir por ela.
- **Pré-requisito ainda não resolvido:** classificar cada registro como terrestre ou marinho.

## 2. Atribuição de registros à grade

A grade é determinística. A função `ponto_para_hex(lon, lat)` do script devolve (q, r) a partir de coordenadas SIRGAS 2000, **sem cruzamento espacial**. Teste em 19/12/2026: concordância de 100% com o cruzamento espacial (200 mil pontos no interior das células e 20 mil pontos em posições quaisquer).

**Regra:** usar a mesma função, com os mesmos parâmetros, para todas as fontes (speciesLink, GBIF, iNaturalist). Mudar a projeção, o lado ou a origem muda todos os IDs, e grades com parâmetros diferentes não são compatíveis.

## 3. Formatos

| Formato | Tamanho | Uso |
|---|---|---|
| GeoParquet (`.parquet`, zstd) | 0,3 MB | Python, QGIS, cruzamentos em lote |
| GeoPackage (`.gpkg`) | 6,0 MB | ArcGIS Pro, mapas, uso geral |
| Parâmetros (`.json`) | < 1 KB | Reprodutibilidade; reconstruir IDs por fórmula |

Leitura de GeoParquet no ArcGIS Pro: [VERIFICAR]. A agregação do MapBiomas por hexágono no GEE por fórmula, sem subir polígonos, parece viável, mas não foi testada.

## 4. Grade anterior (ArcGIS Pro, `hex_40k.shp`), substituída

- Gerada em SIRGAS 2000 geográfico (EPSG:4674) com o parâmetro de área de 40.000 ha. Os hexágonos ficaram regulares **em graus** (0,0476 grau²), não no terreno.
- Área real (Albers): de 48.902 a 58.572 ha, mediana de 57.791 ha. Variação de cerca de 17% entre norte e sul, e razão largura/altura de 0,89 a 1,27.
- **Consequência:** contagens e riqueza por célula ficariam confundidas com a latitude, na mesma direção do gradiente latitudinal de riqueza.
- Topologia correta (15.426 células, sem sobreposição nem buracos, IDs únicos `CX-167`). **Incompatível** com a grade nova: IDs e células não coincidem.
- Causa provável: a ferramenta converte a área para graus² com um fator único quando o sistema é geográfico. Inferência a partir do resultado, não verificada na documentação da ESRI.

## 5. Pendências

- [ ] Avaliar se as ilhas acrescentadas (Rocas, São Pedro e São Paulo) ficam ou saem, nas próximas etapas (decisão D5, item 2).
- [x] Tratamento das células de borda e costa → §1.1 (19/12/2026).
- [ ] Classificar cada registro como terrestre ou marinho: pela posição do ponto, pelo hábitat do táxon (FFB para flora e funga; fauna a definir) ou combinando os dois. Pré-requisito da regra do §1.1.
- [ ] Decidir se o limiar de 0,25 em `area_suf_terra` e `area_suf_mar` se mantém, depois de ver os mapas.
- [ ] Verificar a compatibilidade com a grade que o GT usar para os hotspots com polígonos da IUCN.
- [ ] Verificar a leitura de GeoParquet no ArcGIS Pro.
