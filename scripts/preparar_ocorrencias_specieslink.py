"""
preparar_ocorrencias_specieslink.py

Prepara os registros de flora baixados do speciesLink (scripts/baixar_specieslink.py) no mesmo padrão do
piloto GBIF (D4, D5, D6), e mede o que eles acrescentam ao GBIF:
  - marcadores de qualidade (f_*) e um filtro `usar` equivalente ao cenário padrão do GBIF;
  - período (D6), hexágono da grade de 40.000 ha (D5), revisão manual dos pontos massivos;
  - casamento do nome com a Flora e Funga do Brasil (nome aceito, via sinônimo) e origem (nativa/exótica);
  - sobreposição com o GBIF por quatro chaves (basta uma): (1) primeira palavra do coletor + número + ano;
    (2) sobrenome do coletor (antes da vírgula, ou última palavra) + número, com ano igual ou ausente;
    (3) instituição + dígitos do catálogo; (4) sem número de coleta: coordenada (3 casas) + ano + binômio.
    Motivo: o INPA publica no GBIF sem ano e com "Nome Sobrenome", e no speciesLink com "Sobrenome, N.".
  - chave 3b: sigla da coleção + catálogo, para coleções publicadas no GBIF com outra sigla de instituição;
  - registros sem institutionCode recebem a sigla pelo collectionid (COLECAO_POR_ID), para valer na chave 3;
    caso do HRSN/UNIVASF (collectionid 719), corrigido em 24/12/2026.
Nenhum registro é apagado: tudo vira coluna, e os filtros ficam para a análise.

Uso:
    python preparar_ocorrencias_specieslink.py <pasta_csv_gz> <gbif_bruto.parquet> <ffb_aceitos.csv>
           <ffb_sinonimos.csv> <pontos_massivos_revisados.csv> <saida.parquet>
Requer: duckdb, pandas, numpy, pyarrow; gerar_grade_hex_40k_albers.py na mesma pasta.
"""
import sys
import json
import numpy as np
import pandas as pd
import duckdb

sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
import gerar_grade_hex_40k_albers as G

# Parâmetros alinhados ao piloto GBIF (kb/ocorrencias/piloto_gbif_flora.md e decisões D4-D6)
FIM_HISTORICO, FIM_PRE_GPS, FIM_TRANSICAO = 1940, 1988, 1999
PONTO_MASSIVO_N = 1_000
CLASSES_EXCLUEM = {"grosseiro", "sede ou cidade", "herbário"}
CLASSES_MANTEM = {"sítio real", "projeto pontual"}
# basisOfRecord do speciesLink não é padronizado: valores observados e o tipo de evidência atribuído
TIPO_EVIDENCIA = {
    "preservedspecimen": "especime", "preserved_specimen": "especime", "materialsample": "especime",
    "material_sample": "especime", "s": "especime", "amost": "especime", "extra": "especime", "carpo": "especime",
    "humanobservation": "observacao", "human_observation": "observacao", "machineobservation": "observacao",
    "machine_observation": "observacao", "photo": "observacao",
    "livingspecimen": "excluido", "living_specimen": "excluido", "fossilspecimen": "excluido",
    "fossil_specimen": "excluido", "v": "nao_padronizado", "occurrence": "nao_especificado",
}
# Observação: 'S', 'Amost', 'Extra' e 'Carpo' tratados como espécime (exsicata, amostra, duplicata, carpoteca)
# por inferência a partir dos nomes; 'V' sem significado claro -> 'nao_padronizado'. [VERIFICAR com o CRIA]


# Registros sem institutionCode, collectionCode e barcode: a coleção só vem no collectionid (props_extras).
# Mapeamento collectionid -> sigla da instituição como publicada no GBIF, usado só na chave 3 (instituição + catálogo).
# 719 = HRSN (UNIVASF): 19.160 de 32,5 mil registros casam com UNIVASF/HRSN no GBIF por catálogo + espécie
# (verificado em 24/12/2026; o endpoint col/719/ não foi consultado). [VERIFICAR] na API.
COLECAO_POR_ID = {"719": "UNIVASF"}


# Sobrenome do coletor (primeiro coletor): texto antes da vírgula se houver ("Hopkins, M."), senão a última
# palavra ("Mike Hopkins"). Em minúsculas e só letras.
SOBRENOME = ("lower(regexp_replace(CASE WHEN strpos({col}, ',') > 0 THEN split_part({col}, ',', 1) "
             "ELSE regexp_extract(trim(split_part(split_part({col}, ';', 1), '&', 1)), '([A-Za-zÀ-ÿ-]+)\\s*$', 1) END, "
             "'[^A-Za-zÀ-ÿ]', '', 'g'))")


def binomio_sql(col):
    """Expressão SQL: duas primeiras palavras do nome, sem sinal de híbrido."""
    return (f"array_to_string(list_slice(string_split(regexp_replace(trim({col}), ' [x×] ', ' ', 'g'), ' '), 1, 2), ' ')")


def main(pasta, gbif_bruto, ffb_aceitos, ffb_sin, revisao, saida):
    con = duckdb.connect(); con.execute("SET threads=2; SET memory_limit='4GB'")
    # 1. Leitura de todos os estados
    con.execute(f"""CREATE TABLE s AS SELECT *, regexp_extract(filename, '_([A-Z]{{2}})\\.csv', 1) AS uf_arquivo
                    FROM read_csv('{pasta}/specieslink_plantae_*.csv.gz', header=true, all_varchar=true,
                                  filename=true, union_by_name=true)""")
    # 2. Tipos, período, binômio, chaves de evento
    mapa_tipo = " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in TIPO_EVIDENCIA.items())
    # Sigla da instituição para registros que só trazem o collectionid (ver COLECAO_POR_ID)
    sigla_por_id = ("CASE colecao_id " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in COLECAO_POR_ID.items())
                    + " END")
    con.execute(f"""CREATE TABLE s2 AS SELECT
        row_number() OVER () AS id_sl, uf_arquivo, coord_classe,
        institutionCode, collectionCode, catalogNumber, barcode, basisOfRecord,
        CASE lower(trim(basisOfRecord)) {mapa_tipo} ELSE 'nao_padronizado' END AS tipo_evidencia,
        family, genus, specificEpithet, infraspecificEpithet, scientificName,
        coalesce(nullif(trim(coalesce(genus,'') || ' ' || coalesce(specificEpithet,'')), ''), {binomio_sql('scientificName')}) AS binomio_sl,
        recordedBy, recordNumber, TRY_CAST(yearCollected AS INTEGER) AS ano, county, locality,
        TRY_CAST(lon_geom AS DOUBLE) AS lon, TRY_CAST(lat_geom AS DOUBLE) AS lat,
        decimalLatitude AS lat_txt, decimalLongitude AS lon_txt,
        lower(regexp_extract(recordedBy, '([A-Za-zÀ-ÿ]+)')) AS coletor_1,
        regexp_replace(upper(recordNumber), '[^0-9A-Z]', '', 'g') AS numero_norm,
        {SOBRENOME.format(col='recordedBy')} AS sobrenome,
        upper(regexp_replace(coalesce(institutionCode, {sigla_por_id}, ''), '[^0-9A-Za-z]', '', 'g')) AS inst_norm,
        regexp_replace(coalesce(catalogNumber, ''), '[^0-9]', '', 'g') AS catalogo_dig,
        upper(regexp_replace(coalesce(collectionCode, ''), '[^0-9A-Za-z]', '', 'g')) AS col_norm,
        colecao_id,
        (institutionCode IS NULL AND {sigla_por_id} IS NOT NULL) AS inst_atribuida_por_id
      FROM (SELECT *, json_extract_string(props_extras, '$.collectionid') AS colecao_id FROM s)""")
    con.execute("DROP TABLE s")
    con.execute(f"""ALTER TABLE s2 ADD COLUMN periodo VARCHAR;
        UPDATE s2 SET periodo = CASE WHEN ano IS NULL THEN 'sem_ano' WHEN ano <= {FIM_HISTORICO} THEN 'historico'
            WHEN ano <= {FIM_PRE_GPS} THEN 'pre_gps' WHEN ano <= {FIM_TRANSICAO} THEN 'transicao' ELSE 'gps' END""")

    # 3. Hexágono por fórmula
    xy = con.execute("SELECT lon, lat FROM s2 ORDER BY id_sl").fetchnumpy()
    ok = ~(np.isnan(xy["lon"]) | np.isnan(xy["lat"]))
    hexid = np.full(len(ok), None, dtype=object)
    q, r = G.ponto_para_hex(xy["lon"][ok], xy["lat"][ok]); hexid[ok] = G.hex_id(q, r)
    con.register("hx", pd.DataFrame({"id_sl": np.arange(1, len(ok) + 1), "hex_id": hexid}))

    # 4. Revisão manual dos pontos massivos do GBIF, por coordenada arredondada a 6 casas
    con.execute(f"""CREATE TABLE rev AS SELECT round(TRY_CAST(lat_txt AS DOUBLE), 6) la, round(TRY_CAST(lon_txt AS DOUBLE), 6) lo,
                    any_value(classe_revisada) classe_revisada FROM read_csv('{revisao}', header=true, all_varchar=true) GROUP BY 1, 2""")

    # 5. Eventos do GBIF (Brasil inteiro) para medir sobreposição
    con.execute(f"""CREATE TABLE gev AS SELECT DISTINCT lower(regexp_extract(recordedBy, '([A-Za-zÀ-ÿ]+)')) coletor_1,
                    regexp_replace(upper(recordNumber), '[^0-9A-Z]', '', 'g') numero_norm, TRY_CAST(year AS INTEGER) ano
                    FROM '{gbif_bruto}' WHERE recordNumber IS NOT NULL AND recordedBy IS NOT NULL""")
    # chave 2: sobrenome + número; ano igual ou ausente em um dos lados
    con.execute(f"""CREATE TABLE gev_sob AS SELECT DISTINCT {SOBRENOME.format(col='recordedBy')} sobrenome,
                    regexp_replace(upper(recordNumber), '[^0-9A-Z]', '', 'g') numero_norm, TRY_CAST(year AS INTEGER) ano
                    FROM '{gbif_bruto}' WHERE recordNumber IS NOT NULL AND recordedBy IS NOT NULL""")
    # chave 3: instituição + dígitos do número de catálogo
    con.execute(f"""CREATE TABLE gcat AS SELECT DISTINCT upper(regexp_replace(coalesce(institutionCode, ''), '[^0-9A-Za-z]', '', 'g')) inst_norm,
                    regexp_replace(coalesce(catalogNumber, ''), '[^0-9]', '', 'g') catalogo_dig
                    FROM '{gbif_bruto}' WHERE catalogNumber IS NOT NULL""")
    # chave 3b: sigla da coleção + dígitos do catálogo (a mesma coleção publicada com outra sigla de instituição,
    # como RON, HSTM, HUENF e IAN; verificado em 24/12/2026)
    con.execute(f"""CREATE TABLE gcol AS SELECT DISTINCT upper(regexp_replace(coalesce(collectionCode, ''), '[^0-9A-Za-z]', '', 'g')) col_norm,
                    regexp_replace(coalesce(catalogNumber, ''), '[^0-9]', '', 'g') catalogo_dig
                    FROM '{gbif_bruto}' WHERE catalogNumber IS NOT NULL AND collectionCode IS NOT NULL""")
    # chave 4 (registro sem número de coleta): coordenada (3 casas) + ano + binômio
    con.execute(f"""CREATE TABLE gev2 AS SELECT DISTINCT round(TRY_CAST(decimalLatitude AS DOUBLE), 3) la3,
                    round(TRY_CAST(decimalLongitude AS DOUBLE), 3) lo3, TRY_CAST(year AS INTEGER) ano, lower({binomio_sql('species')}) bin
                    FROM '{gbif_bruto}' WHERE species IS NOT NULL""")

    # 6. FFB: nome aceito em nível de espécie, sinônimos e origem
    a = pd.read_csv(ffb_aceitos, dtype=str); esp = a[a["rank"] == "ESPECIE"].copy()
    esp["bin"] = esp.nome_cientifico.str.split().str[:2].str.join(" ")
    esp["origem"] = "sem_info"
    esp.loc[esp.ufs_exotica.notna() & esp.ufs_nativa.isna(), "origem"] = "exotica"
    esp.loc[esp.ufs_nativa.notna(), "origem"] = "nativa"
    esp = esp.drop_duplicates("bin")[["bin", "origem", "ameacada", "categoria_ameaca"]]
    sn = pd.read_csv(ffb_sin, dtype=str)
    sn["bs"] = sn.sinonimo.str.split().str[:2].str.join(" "); sn["ba"] = sn.nome_aceito.str.split().str[:2].str.join(" ")
    sn = sn[(sn.bs != sn.ba) & ~sn.bs.isin(set(esp.bin))]
    alvos = sn.groupby("bs").ba.nunique(); sn = sn[sn.bs.isin(alvos[alvos == 1].index)].drop_duplicates("bs")[["bs", "ba"]]
    con.register("ffb", esp); con.register("ffbsin", sn)

    # 7. Montagem com marcadores
    con.execute(f"""CREATE TABLE p AS
        WITH pts AS (SELECT lat_txt, lon_txt, count(*) n_mesmo_ponto, min(ano) ano_min_ponto, max(ano) ano_max_ponto
                     FROM s2 GROUP BY 1, 2)
        SELECT s2.*, hx.hex_id, pts.n_mesmo_ponto, rev.classe_revisada,
            coalesce(f1.bin, sn.ba) AS nome_aceito_ffb,
            CASE WHEN f1.bin IS NOT NULL THEN 'nome_aceito' WHEN sn.ba IS NOT NULL THEN 'via_sinonimo' ELSE 'sem_casamento' END AS casamento_ffb,
            coalesce(f1.origem, f2.origem, 'fora_da_ffb') AS origem,
            greatest(length(split_part(s2.lat_txt, '.', 2)), length(split_part(s2.lon_txt, '.', 2))) AS casas_decimais,
            -- marcadores (TRUE = problema)
            s2.coord_classe = 'automatic'                                  AS f_coord_municipio,
            s2.coord_classe = 'suspect'                                    AS f_coord_suspeita,
            s2.tipo_evidencia = 'excluido'                                 AS f_tipo_excluido,
            greatest(length(split_part(s2.lat_txt, '.', 2)), length(split_part(s2.lon_txt, '.', 2))) <= 1 AS f_uma_casa,
            pts.n_mesmo_ponto >= {PONTO_MASSIVO_N}                         AS f_ponto_massivo,
            coalesce(rev.classe_revisada IN ({",".join(f"'{c}'" for c in CLASSES_EXCLUEM)}), FALSE) AS f_revisao_exclui,
            coalesce(rev.classe_revisada IN ({",".join(f"'{c}'" for c in CLASSES_MANTEM)}), FALSE)  AS revisao_mantem,
            coalesce(pts.ano_min_ponto <= {FIM_HISTORICO} AND pts.ano_max_ponto > {FIM_TRANSICAO}, FALSE) AS f_reuso_hist_gps,
            -- sobreposição com o GBIF por evento de coleta
            (g1.numero_norm IS NOT NULL)  AS casa_coletor_numero_ano,
            (gs.numero_norm IS NOT NULL)  AS casa_sobrenome_numero,
            (gc.catalogo_dig IS NOT NULL) AS casa_instituicao_catalogo,
            (gk.catalogo_dig IS NOT NULL) AS casa_colecao_catalogo,
            (g2.bin IS NOT NULL)          AS casa_coord_ano_nome,
            (g1.numero_norm IS NOT NULL OR gs.numero_norm IS NOT NULL OR gc.catalogo_dig IS NOT NULL
             OR gk.catalogo_dig IS NOT NULL OR g2.bin IS NOT NULL) AS evento_no_gbif
        FROM s2
        JOIN hx USING (id_sl)
        LEFT JOIN pts USING (lat_txt, lon_txt)
        LEFT JOIN rev ON rev.la = round(s2.lat, 6) AND rev.lo = round(s2.lon, 6)
        LEFT JOIN ffb f1 ON f1.bin = s2.binomio_sl
        LEFT JOIN ffbsin sn ON sn.bs = s2.binomio_sl
        LEFT JOIN ffb f2 ON f2.bin = sn.ba
        LEFT JOIN gev g1 ON g1.coletor_1 = s2.coletor_1 AND g1.numero_norm = s2.numero_norm AND g1.ano = s2.ano
                         AND s2.numero_norm <> ''
        LEFT JOIN gev_sob gs ON gs.sobrenome = s2.sobrenome AND gs.numero_norm = s2.numero_norm
                         AND s2.numero_norm NOT IN ('', 'SN') AND length(s2.sobrenome) >= 3
                         AND (gs.ano = s2.ano OR gs.ano IS NULL OR s2.ano IS NULL)
        LEFT JOIN gcat gc ON gc.inst_norm = s2.inst_norm AND gc.catalogo_dig = s2.catalogo_dig
                         AND s2.catalogo_dig <> '' AND s2.inst_norm <> ''
        LEFT JOIN gcol gk ON gk.col_norm = s2.col_norm AND gk.catalogo_dig = s2.catalogo_dig
                         AND s2.catalogo_dig <> '' AND length(s2.col_norm) >= 2
        LEFT JOIN gev2 g2 ON (s2.numero_norm IS NULL OR s2.numero_norm = '')
                         AND g2.la3 = round(s2.lat, 3) AND g2.lo3 = round(s2.lon, 3) AND g2.ano = s2.ano
                         AND g2.bin = lower(s2.binomio_sl)""")
    # Junções podem duplicar linhas se uma chave casar mais de uma vez: garante uma linha por registro
    con.execute("CREATE TABLE p1 AS SELECT * FROM p QUALIFY row_number() OVER (PARTITION BY id_sl) = 1")
    con.execute("""CREATE TABLE f AS SELECT *,
            (f_reuso_hist_gps AND NOT revisao_mantem) AS f_reuso_efetivo,
            NOT (f_coord_municipio OR f_coord_suspeita OR f_tipo_excluido OR f_uma_casa OR f_revisao_exclui
                 OR (f_reuso_hist_gps AND NOT revisao_mantem)) AS usar,
            CASE WHEN numero_norm <> '' AND coletor_1 IS NOT NULL
                 THEN 'C|' || coletor_1 || '|' || numero_norm || '|' || coalesce(CAST(ano AS VARCHAR), '')
                 ELSE 'P|' || CAST(round(lat, 3) AS VARCHAR) || '|' || CAST(round(lon, 3) AS VARCHAR) || '|'
                      || coalesce(CAST(ano AS VARCHAR), '') || '|' || coalesce(lower(binomio_sl), '') END AS evento_id
        FROM p1""")
    con.execute("""CREATE TABLE final AS SELECT *,
            row_number() OVER (PARTITION BY evento_id ORDER BY id_sl) = 1 AS primeiro_do_evento FROM f""")
    con.execute(f"COPY final TO '{saida}' (FORMAT parquet, COMPRESSION zstd)")

    # 8. Resumo por UF
    r = con.execute("""SELECT uf_arquivo uf, count(*) registros,
            sum(usar::int) usar, sum((usar AND primeiro_do_evento)::int) eventos_usar,
            sum((usar AND primeiro_do_evento AND NOT evento_no_gbif)::int) eventos_novos_vs_gbif,
            sum(f_coord_municipio::int) coord_municipio, sum(f_coord_suspeita::int) coord_suspeita,
            sum(f_revisao_exclui::int) revisao_exclui, sum(f_reuso_efetivo::int) reuso_excluido,
            round(100*avg((casamento_ffb <> 'sem_casamento')::int) FILTER (WHERE coalesce(specificEpithet, '') <> ''), 1) pct_casa_ffb_ate_especie
        FROM final GROUP BY ROLLUP(1) ORDER BY 1""").df()
    r["pct_novos"] = (100 * r.eventos_novos_vs_gbif / r.eventos_usar).round(1)
    print(r.to_string(index=False))
    r.to_csv(saida.replace(".parquet", "_resumo_uf.csv"), index=False)


if __name__ == "__main__":
    main(*sys.argv[1:7])

# O que pode quebrar / como perceber:
# - Memória: ~1,7 milhão de registros por parte cabem em 4 GB; com todos os estados, processar por partes.
# - Casamento por evento: grafias diferentes do coletor (ex.: "Silva" x "da Silva") escapam -> superestima o "novo".
#   Coletores com sobrenome muito comum + número baixo podem casar por acaso -> subestima o "novo".
# - Pontos massivos: a revisão manual veio do GBIF; pontos massivos próprios do speciesLink (f_ponto_massivo)
#   que não coincidem com nenhum ponto revisado ficam só marcados, sem classificação.
# - basisOfRecord fora do mapa TIPO_EVIDENCIA vira 'nao_padronizado' (fica no filtro): conferir no resumo.
