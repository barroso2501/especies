"""
preparar_ocorrencias_gbif.py

Prepara o download do GBIF (formato simples, convertido para Parquet) para o diagnóstico de viés
(decisões D4 e D5): marca cada registro com indicadores de qualidade, atribui o hexágono da grade
de 40.000 ha e define um identificador de evento de coleta para deduplicação.

NENHUM registro é apagado. Cada critério vira uma coluna lógica (f_*), e a coluna `usar` combina
os critérios do cenário padrão. Assim, o mesmo arquivo serve para testar outros limiares e para
contar o que foi excluído, por táxon (D4, teste crítico 1).

Uso:
    python preparar_ocorrencias_gbif.py <gbif.parquet> <BR_Municipios_2025.shp> <datasets_download_usage.tsv> <saida.parquet> [pontos_massivos_revisados.csv]
O último argumento (opcional) traz a revisão manual dos pontos massivos (lat_txt, lon_txt, classe_revisada).

Requer: duckdb, geopandas, numpy, scipy, pyarrow; e gerar_grade_hex_40k_albers.py na mesma pasta.
"""
import sys
import json
import numpy as np
import duckdb
import geopandas as gpd
from scipy.spatial import cKDTree

sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
import gerar_grade_hex_40k_albers as G

# ----------------------------------------------------------------------------
# Parâmetros do cenário padrão (candidatos; a decisão final é registrada na KB)
# ----------------------------------------------------------------------------
INAT = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"            # iNaturalist Research-grade Observations
ID_AUTOMATICA = {"14d5676a-2c54-4f94-9023-1e8dcd822aa0"}  # Pl@ntNet automatically identified occurrences
TIPOS_EXCLUIDOS = {"LIVING_SPECIMEN", "FOSSIL_SPECIMEN", "MATERIAL_CITATION"}
LIMIAR_OCULTA_M = 20_000          # iNaturalist: incerteza acima disso = coordenada oculta (D4)
LIMIAR_INCERTEZA_M = 5_000        # incerteza declarada acima disso = imprecisa para a grade de 40 mil ha
TOL_CENTROIDE_M = 500             # distância máxima ao centroide do município para marcar como "centroide"
PONTO_MASSIVO_N = 1_000           # nº de registros na mesma coordenada exata para marcar como "ponto massivo"
# Períodos (decisão D6, 19/12/2026): histórico até 1940 (marco da biogeografia moderna no Brasil);
# pré-GPS 1941-1988; transição 1989-1999; GPS de 2000 em diante (sinal sem degradação proposital)
FIM_HISTORICO, FIM_PRE_GPS, FIM_TRANSICAO = 1940, 1988, 1999
AMPLITUDE_REUSO_ANOS = 50         # variante B do marcador de coordenada reutilizada no tempo


# Revisão manual dos pontos massivos: classes que excluem do mapa e classes que mantêm (e prevalecem sobre a regra D6)
CLASSES_EXCLUEM = {"grosseiro", "sede ou cidade", "herbário"}
CLASSES_MANTEM = {"sítio real", "projeto pontual"}


def main(caminho_gbif, caminho_mun, caminho_datasets, caminho_saida, caminho_revisao=None):
    # 0. Centroides dos municípios (IBGE 2025) em Albers, ANTES de carregar os registros (poupa memória)
    mun = gpd.read_file(caminho_mun, columns=[]).to_crs(G.CRS_ALBERS)
    cent = np.column_stack([mun.geometry.centroid.x, mun.geometry.centroid.y])
    del mun
    arvore = cKDTree(cent)

    # Banco em disco: as tabelas intermediárias não precisam caber na memória
    caminho_db = caminho_saida.replace(".parquet", "_tmp.duckdb")
    con = duckdb.connect(caminho_db)
    con.execute("SET threads=2; SET memory_limit='2500MB'; SET preserve_insertion_order=true")

    # 1. Leitura das colunas necessárias, com tipos numéricos
    con.execute(f"""
        CREATE TABLE g AS SELECT
            gbifID, datasetKey, occurrenceID, basisOfRecord, institutionCode, catalogNumber,
            family, genus, species, taxonRank, speciesKey, taxonKey, scientificName,
            TRY_CAST(decimalLatitude AS DOUBLE)  AS lat,
            TRY_CAST(decimalLongitude AS DOUBLE) AS lon,
            decimalLatitude AS lat_txt, decimalLongitude AS lon_txt,
            TRY_CAST(coordinateUncertaintyInMeters AS DOUBLE) AS incerteza_m,
            TRY_CAST(year AS INTEGER) AS ano, eventDate, recordedBy, recordNumber,
            license, establishmentMeans, issue
        FROM '{caminho_gbif}'
    """)
    n_total = con.execute("SELECT count(*) FROM g").fetchone()[0]

    # 2. Hexágono por fórmula (sem cruzamento espacial)
    xy = con.execute("SELECT lon, lat FROM g").fetchnumpy()
    q, r = G.ponto_para_hex(xy["lon"], xy["lat"])
    hexid = G.hex_id(q, r)

    # 3. Distância de cada coordenada ao centroide de município mais próximo
    x, y = G.PARA_ALBERS.transform(xy["lon"], xy["lat"])
    dist_cent, _ = arvore.query(np.column_stack([x, y]), k=1)

    con.register("aux", __import__("pandas").DataFrame({
        "hex_id": hexid, "q": q, "r": r, "dist_centroide_m": np.round(dist_cent, 0)}))
    con.execute("CREATE TABLE g2 AS SELECT * FROM g POSITIONAL JOIN aux")
    con.execute("DROP TABLE g"); con.unregister("aux"); del xy, q, r, hexid, x, y, dist_cent

    # 4. Marcadores de qualidade e identificador de evento
    ids_auto = ",".join(f"'{k}'" for k in ID_AUTOMATICA)
    tipos_exc = ",".join(f"'{t}'" for t in TIPOS_EXCLUIDOS)
    con.execute(f"""
        CREATE TABLE p AS
        WITH pts AS (SELECT lat_txt, lon_txt, count(*) AS n_mesmo_ponto,
                            min(ano) AS ano_min_ponto, max(ano) AS ano_max_ponto FROM g2 GROUP BY 1, 2)
        SELECT g2.*,
            datasetKey = '{INAT}' AS inat,
            CASE WHEN basisOfRecord IN ('PRESERVED_SPECIMEN','MATERIAL_SAMPLE') THEN 'especime'
                 WHEN basisOfRecord IN ('HUMAN_OBSERVATION','OBSERVATION','MACHINE_OBSERVATION') THEN 'observacao'
                 WHEN basisOfRecord = 'OCCURRENCE' THEN 'nao_especificado'
                 ELSE 'outro' END AS tipo_evidencia,
            -- decimais publicadas: maior número entre as duas coordenadas (exigir as duas com poucas casas evita
            -- marcar zeros finais cortados, ex.: -15.50 publicado como -15.5)
            greatest(length(split_part(lat_txt, '.', 2)), length(split_part(lon_txt, '.', 2))) AS casas_decimais,
            pts.n_mesmo_ponto, pts.ano_min_ponto, pts.ano_max_ponto,
            CASE WHEN ano IS NULL THEN 'sem_ano'
                 WHEN ano <= {FIM_HISTORICO} THEN 'historico'
                 WHEN ano <= {FIM_PRE_GPS} THEN 'pre_gps'
                 WHEN ano <= {FIM_TRANSICAO} THEN 'transicao'
                 ELSE 'gps' END AS periodo,
            -- coordenada reutilizada no tempo: mesma coordenada exata em épocas incompatíveis com medição direta
            coalesce(pts.ano_min_ponto <= {FIM_HISTORICO} AND pts.ano_max_ponto > {FIM_TRANSICAO}, FALSE) AS f_reuso_hist_gps,
            coalesce(pts.ano_max_ponto - pts.ano_min_ponto >= {AMPLITUDE_REUSO_ANOS}, FALSE)             AS f_reuso_amp50,
            -- marcadores (TRUE = problema)
            basisOfRecord IN ({tipos_exc})                                AS f_tipo_excluido,
            datasetKey IN ({ids_auto})                                    AS f_id_automatica,
            (datasetKey = '{INAT}' AND incerteza_m > {LIMIAR_OCULTA_M})   AS f_oculta_inat,
            coalesce(incerteza_m > {LIMIAR_INCERTEZA_M}, FALSE)           AS f_incerteza_alta,
            greatest(length(split_part(lat_txt, '.', 2)), length(split_part(lon_txt, '.', 2))) <= 1 AS f_uma_casa,
            greatest(length(split_part(lat_txt, '.', 2)), length(split_part(lon_txt, '.', 2))) = 2  AS f_duas_casas,
            dist_centroide_m <= {TOL_CENTROIDE_M}                         AS f_centroide_mun,
            pts.n_mesmo_ponto >= {PONTO_MASSIVO_N}                        AS f_ponto_massivo,
            taxonRank NOT IN ('SPECIES','SUBSPECIES','VARIETY','FORM')    AS f_acima_especie,
            -- evento de coleta: coletor + número + ano + espécie; sem número, coordenada (3 casas) + data + espécie
            CASE WHEN recordNumber IS NOT NULL AND recordedBy IS NOT NULL AND basisOfRecord IN ('PRESERVED_SPECIMEN','MATERIAL_SAMPLE')
                 THEN 'C|' || regexp_replace(lower(recordedBy), '[^a-z]', '', 'g') || '|' || regexp_replace(upper(recordNumber), '[^0-9A-Z]', '', 'g')
                      || '|' || coalesce(CAST(ano AS VARCHAR), '') || '|' || coalesce(speciesKey, taxonKey)
                 ELSE 'P|' || CAST(round(lat, 3) AS VARCHAR) || '|' || CAST(round(lon, 3) AS VARCHAR) || '|'
                      || coalesce(eventDate, '') || '|' || coalesce(speciesKey, taxonKey) || '|' || basisOfRecord
            END AS evento_id
        FROM g2 LEFT JOIN pts USING (lat_txt, lon_txt)
    """)
    con.execute("DROP TABLE g2")

    # 4b. Revisão manual dos pontos massivos (se fornecida)
    if caminho_revisao:
        con.execute(f"""CREATE TABLE rev AS SELECT lat_txt, lon_txt, classe_revisada
                        FROM read_csv('{caminho_revisao}', header=true, all_varchar=true)""")
    else:
        con.execute("CREATE TABLE rev (lat_txt VARCHAR, lon_txt VARCHAR, classe_revisada VARCHAR)")
    exc = ",".join(f"'{c}'" for c in CLASSES_EXCLUEM); man = ",".join(f"'{c}'" for c in CLASSES_MANTEM)
    con.execute(f"""CREATE TABLE p2 AS SELECT p.*, rev.classe_revisada,
                        coalesce(rev.classe_revisada IN ({exc}), FALSE) AS f_revisao_exclui,
                        coalesce(rev.classe_revisada IN ({man}), FALSE) AS revisao_mantem
                    FROM p LEFT JOIN rev USING (lat_txt, lon_txt)""")
    con.execute("DROP TABLE p")

    # 5. Cenário padrão: o que entra no mapa de viés. Pontos massivos, duas casas decimais e proximidade do
    #    centroide ficam MARCADOS, mas não excluídos. O centroide do polígono do IBGE não mostrou excesso de
    #    registros (19/12/2026): os herbários não parecem usar esse centroide; a sede municipal seria o teste certo.
    con.execute("""
        CREATE TABLE s AS SELECT *,
            -- D6, variante A: coordenada reutilizada (histórico + era GPS) vai para "localização incerta",
            -- exceto onde a revisão manual manteve o ponto (a revisão prevalece)
            (f_reuso_hist_gps AND NOT revisao_mantem) AS f_reuso_efetivo,
            NOT (f_tipo_excluido OR f_id_automatica OR f_oculta_inat OR f_incerteza_alta
                 OR f_uma_casa OR f_revisao_exclui OR (f_reuso_hist_gps AND NOT revisao_mantem)) AS usar,
            row_number() OVER (PARTITION BY evento_id ORDER BY (incerteza_m IS NULL), incerteza_m, gbifID) = 1 AS primeiro_do_evento
        FROM p2
    """)
    con.execute("DROP TABLE p2")

    # 6. Atribuição aos publicadores (título do dataset)
    con.execute(f"""CREATE TABLE ds AS SELECT dataset_key AS datasetKey, dataset_title, dataset_doi
                    FROM read_csv('{caminho_datasets}', delim='\t', header=true, all_varchar=true, quote='"')""")
    con.execute(f"COPY (SELECT s.*, ds.dataset_title, ds.dataset_doi FROM s LEFT JOIN ds USING (datasetKey)) "
                f"TO '{caminho_saida}' (FORMAT parquet, COMPRESSION zstd)")

    # 7. Resumo do funil e sensibilidade
    R = lambda sql: con.execute(sql).df()
    funil = R("""SELECT
        count(*) total,
        sum(f_tipo_excluido::int) tipo_excluido, sum(f_id_automatica::int) id_automatica,
        sum(f_oculta_inat::int) oculta_inat, sum(f_incerteza_alta::int) incerteza_alta,
        sum(f_uma_casa::int) uma_casa, sum(f_centroide_mun::int) centroide_mun,
        sum(f_ponto_massivo::int) ponto_massivo_marcado, sum(f_duas_casas::int) duas_casas_marcado,
        sum(f_reuso_hist_gps::int) reuso_hist_gps_marcado, sum(f_reuso_amp50::int) reuso_amp50_marcado,
        sum(f_reuso_efetivo::int) reuso_hist_gps_excluido, sum(f_revisao_exclui::int) revisao_exclui,
        sum(revisao_mantem::int) revisao_mantem,
        sum(usar::int) usar, sum((usar AND primeiro_do_evento)::int) usar_eventos_unicos,
        count(DISTINCT CASE WHEN usar THEN hex_id END) hex_com_registro
        FROM s""").iloc[0].to_dict()
    sens = {}
    for tol in (250, 500, 1000, 2000):
        sens[f"centroide_{tol}m"] = int(con.execute(f"SELECT sum((dist_centroide_m <= {tol})::int) FROM s").fetchone()[0])
    for lim in (1000, 5000, 10000):
        sens[f"incerteza_gt_{lim}m"] = int(con.execute(f"SELECT sum(coalesce(incerteza_m > {lim}, FALSE)::int) FROM s").fetchone()[0])
    resumo = {"total_lido": int(n_total), "funil": {k: int(v) for k, v in funil.items()}, "sensibilidade": sens,
              "parametros": {"limiar_oculta_m": LIMIAR_OCULTA_M, "limiar_incerteza_m": LIMIAR_INCERTEZA_M,
                             "tol_centroide_m": TOL_CENTROIDE_M, "ponto_massivo_n": PONTO_MASSIVO_N,
                             "periodos": {"historico": f"<= {FIM_HISTORICO}", "pre_gps": f"{FIM_HISTORICO+1}-{FIM_PRE_GPS}",
                                          "transicao": f"{FIM_PRE_GPS+1}-{FIM_TRANSICAO}", "gps": f">= {FIM_TRANSICAO+1}"},
                             "amplitude_reuso_anos": AMPLITUDE_REUSO_ANOS,
                             "tipos_excluidos": sorted(TIPOS_EXCLUIDOS), "datasets_id_automatica": sorted(ID_AUTOMATICA)}}
    with open(caminho_saida.replace(".parquet", "_resumo.json"), "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=2)
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


    con.close()
    __import__("os").remove(caminho_db)


if __name__ == "__main__":
    main(*sys.argv[1:6])

# O que pode quebrar / como perceber:
# - Memória: o banco intermediário fica em disco (_tmp.duckdb, apagado no fim); o pico de memória vem do vetor de
#   coordenadas e do shapefile de municípios. Se o processo for morto por falta de memória, reduza memory_limit.
# - Centroide: só detecta coordenadas iguais ao centroide do POLÍGONO do IBGE. Registros georreferenciados pela
#   sede municipal ou por outro gazetteer não são marcados (subestima). Municípios pequenos têm registros reais
#   perto do centroide (superestima). Veja a sensibilidade no _resumo.json.
# - Casas decimais: o GBIF pode reformatar coordenadas; zeros finais removidos fazem 15.50 virar 15.5 (uma casa).
# - Evento de coleta: grafias diferentes do coletor geram eventos distintos (duplicatas não detectadas).
# - Se o datasets_download_usage.tsv tiver outro cabeçalho, a junção falha com erro de coluna inexistente.
