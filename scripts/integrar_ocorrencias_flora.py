"""
integrar_ocorrencias_flora.py

Monta a base integrada de ocorrências de flora (fontes oportunistas), sem duplicar eventos:
  - GBIF: registros do cenário padrão (filtro `usar`), um por evento de coleta;
  - speciesLink: só os eventos utilizáveis que NÃO estão no GBIF (evento_no_gbif = FALSE).
O IFN fica fora: é fonte própria, de amostragem sistemática (decisão D7).

Decisão D9 (24/12/2026):
  - algas ficam na base como registros, mas saem das análises: coluna `em_analise` = FALSE para grupo_ffb = 'Algas';
  - o diagnóstico é sobre ocorrências, não sobre coleções: registros que não são espécimes (inventários do SinBiota,
    observações derivadas do HbVirtFlBras, MachineObservation) ficam, identificados pela coluna `tipo_evidencia`.

Fora da grade (24/12/2026): eventos cujo hexágono não tem área no Brasil (frac_brasil = 0 ou fora da grade) saem da
base: pontos no mar perto do litoral e coordenadas com sinal trocado ou latitude e longitude invertidas.

Chave 4 tolerante (24/12/2026): registros do speciesLink sem número de coleta saem como duplicata quando o GBIF tem
evento com o mesmo nome aceito, no mesmo ano, a até 1 km.

Também mede o efeito do speciesLink na grade, só com registros em análise de espécies nativas: hexágonos com eventos
novos, hexágonos que passam de "insuficiente" (< 20 eventos) para "suficiente", e pares hexágono × espécie novos.

Uso:
    python integrar_ocorrencias_flora.py <gbif_preparado.parquet> <gbif_bruto.parquet> <gbif_species_x_ffb.parquet>
           <specieslink_preparado.parquet> <ffb_nomes_aceitos.csv> <hex_40k_albers.parquet> <saida.parquet>
Requer: duckdb, pandas.
"""
import sys
import json
import duckdb
import pandas as pd

N_MIN = 20   # mesmo limiar do mapa de completude
# Chave 4 tolerante (24/12/2026): registro do speciesLink SEM número de coleta é duplicata se o GBIF tem evento
# com o mesmo nome aceito na FFB, no mesmo ano, a até DIST_TOLERANTE_KM. Motivado pelo teste do SinBiota no SP
# (kb/ocorrencias/specieslink_api.md §9.7). APENAS_SINBIOTA = True restringe a regra ao SinBiota.
DIST_TOLERANTE_KM = 1.0
APENAS_SINBIOTA = False
GRUPOS_FORA_DA_ANALISE = ["Algas"]   # D9: mantidos como registro, fora das métricas


def main(gprep, gbruto, gmapa, slprep, ffb_aceitos, grade, saida):
    con = duckdb.connect(); con.execute("SET threads=2; SET memory_limit='4GB'")
    # Hexágonos com área no Brasil (D5): só eles entram na base
    con.execute(f"CREATE TABLE hbr AS SELECT hex_id FROM '{grade}' WHERE frac_brasil > 0")

    # Grupo taxonômico da FFB por binômio aceito (Angiospermas, Gimnospermas, Samambaias e Licófitas, Briófitas, Algas)
    a = pd.read_csv(ffb_aceitos, dtype=str, usecols=["nome_cientifico", "rank", "grupo_ffb"])
    a = a[a["rank"] == "ESPECIE"].copy()
    a["bin"] = a.nome_cientifico.str.split().str[:2].str.join(" ")
    con.register("grp", a.drop_duplicates("bin")[["bin", "grupo_ffb"]])

    # GBIF: eventos únicos do cenário padrão, com nome FFB e origem (junção pelo nome interpretado + publicado)
    con.execute(f"""CREATE TABLE g AS
        WITH ev AS (
            SELECT p.gbifID, p.hex_id, p.ano, p.periodo, p.tipo_evidencia, p.species, p.f_acima_especie, p.lat, p.lon,
                   array_to_string(list_slice(string_split(regexp_replace(trim(b.verbatimScientificName), ' [x×] ', ' ', 'g'), ' '), 1, 2), ' ') AS vb
            FROM '{gprep}' p JOIN (SELECT gbifID, verbatimScientificName FROM '{gbruto}') b USING (gbifID)
            WHERE p.usar AND p.primeiro_do_evento)
        SELECT 'GBIF' AS fonte, CAST(ev.gbifID AS VARCHAR) AS id_fonte, ev.hex_id, ev.ano, ev.periodo, ev.tipo_evidencia,
               CASE WHEN ev.f_acima_especie THEN NULL ELSE m.nome_aceito_ffb END AS nome_aceito_ffb,
               CASE WHEN ev.f_acima_especie THEN 'acima_de_especie' ELSE coalesce(m.origem, 'fora_da_ffb') END AS origem,
               ev.lat, ev.lon
        FROM ev LEFT JOIN '{gmapa}' m ON ev.species = m.species AND ev.vb IS NOT DISTINCT FROM m.verbatim_binomio""")
    # speciesLink: só eventos utilizáveis ausentes do GBIF
    con.execute(f"""CREATE TABLE s0 AS
        SELECT 'speciesLink' AS fonte, CAST(id_sl AS VARCHAR) || '|' || uf_arquivo AS id_fonte, hex_id, ano, periodo, tipo_evidencia,
               nome_aceito_ffb,
               CASE WHEN coalesce(specificEpithet, '') = '' THEN 'acima_de_especie' ELSE origem END AS origem,
               lat, lon, coalesce(numero_norm, '') = '' AS sem_numero, coalesce(collectionCode = 'SinBiota', FALSE) AS sinbiota
        FROM '{slprep}' WHERE usar AND primeiro_do_evento AND NOT evento_no_gbif""")
    # Chave 4 tolerante: candidatos sem número de coleta com evento do GBIF de mesmo nome aceito e ano a até 1 km
    alvo = "sinbiota" if APENAS_SINBIOTA else "sem_numero"
    dgrau = DIST_TOLERANTE_KM / 111.0
    con.execute(f"""CREATE TABLE dup4t AS
        SELECT DISTINCT s0.id_fonte, s0.sinbiota FROM s0 JOIN g
          ON g.nome_aceito_ffb = s0.nome_aceito_ffb AND g.ano = s0.ano
         AND abs(g.lat - s0.lat) <= {dgrau} AND abs(g.lon - s0.lon) <= {dgrau} / cos(radians(s0.lat))
        WHERE s0.{alvo} AND s0.nome_aceito_ffb IS NOT NULL
          AND 111.32 * sqrt(power(g.lat - s0.lat, 2) + power((g.lon - s0.lon) * cos(radians(s0.lat)), 2)) <= {DIST_TOLERANTE_KM}""")
    n_dup = con.execute("SELECT count(*) FILTER (WHERE sinbiota), count(*) FILTER (WHERE NOT sinbiota) FROM dup4t").fetchone()
    con.execute("""CREATE TABLE s AS SELECT fonte, id_fonte, hex_id, ano, periodo, tipo_evidencia, nome_aceito_ffb, origem
                   FROM s0 WHERE id_fonte NOT IN (SELECT id_fonte FROM dup4t)""")
    con.execute("ALTER TABLE g DROP COLUMN lat; ALTER TABLE g DROP COLUMN lon")

    # Base integrada: acrescenta grupo FFB e a marcação em_analise (D9)
    fora = ",".join(f"'{x}'" for x in GRUPOS_FORA_DA_ANALISE)
    n_fora = dict(con.execute("""SELECT fonte, count(*) FROM (SELECT * FROM g UNION ALL SELECT * FROM s)
                                  WHERE hex_id IS NULL OR hex_id NOT IN (SELECT hex_id FROM hbr) GROUP BY 1""").fetchall())
    con.execute(f"""CREATE TABLE i AS
        SELECT u.*, grp.grupo_ffb, coalesce(grp.grupo_ffb NOT IN ({fora}), TRUE) AS em_analise
        FROM (SELECT * FROM g UNION ALL SELECT * FROM s) u LEFT JOIN grp ON grp.bin = u.nome_aceito_ffb
        WHERE u.hex_id IN (SELECT hex_id FROM hbr)""")
    con.execute(f"COPY i TO '{saida}' (FORMAT parquet, COMPRESSION zstd)")

    # Efeito na grade: nativas identificadas até espécie e em análise, nos hexágonos com coordenada consistente do speciesLink
    con.execute(f"""CREATE TABLE hex_sl AS SELECT DISTINCT hex_id FROM '{slprep}' WHERE hex_id IS NOT NULL AND coord_classe = 'consistent'
                   AND hex_id IN (SELECT hex_id FROM hbr)""")
    con.execute("CREATE VIEW n AS SELECT * FROM i WHERE origem = 'nativa' AND em_analise")
    r = con.execute(f"""
        WITH a AS (SELECT hex_id,
                     count(*) FILTER (WHERE fonte='GBIF') g_nat,
                     count(*) FILTER (WHERE fonte='speciesLink') s_nat
                   FROM n WHERE hex_id IN (SELECT hex_id FROM hex_sl) GROUP BY 1)
        SELECT count(*) hexagonos_nas_ufs_do_sl,
               sum((s_nat > 0)::int) hex_com_eventos_novos,
               sum((g_nat = 0 AND s_nat > 0)::int) hex_sem_gbif_que_ganham,
               sum((g_nat < {N_MIN} AND g_nat + s_nat >= {N_MIN})::int) hex_passam_a_suficiente,
               sum(g_nat)::BIGINT eventos_nativas_gbif, sum(s_nat)::BIGINT eventos_nativas_sl
        FROM a""").df().iloc[0].to_dict()
    pares = con.execute("""
        WITH gp AS (SELECT DISTINCT hex_id, nome_aceito_ffb FROM n WHERE fonte='GBIF'),
             sp AS (SELECT DISTINCT hex_id, nome_aceito_ffb FROM n WHERE fonte='speciesLink')
        SELECT count(*) FROM sp LEFT JOIN gp USING (hex_id, nome_aceito_ffb) WHERE gp.hex_id IS NULL""").fetchone()[0]
    esp_novas = con.execute("""SELECT count(DISTINCT nome_aceito_ffb) FROM n WHERE fonte='speciesLink'
                               AND nome_aceito_ffb NOT IN (SELECT nome_aceito_ffb FROM n WHERE fonte='GBIF')""").fetchone()[0]
    r = {k: int(v) for k, v in r.items()}
    r["pares_hex_especie_novos"] = int(pares); r["especies_nativas_sem_nenhum_evento_no_gbif"] = int(esp_novas)
    tot = con.execute("SELECT fonte, count(*) FROM i GROUP BY 1").fetchall()
    r["eventos_por_fonte"] = {k: int(v) for k, v in tot}
    tot_an = con.execute("SELECT fonte, count(*) FROM i WHERE em_analise GROUP BY 1").fetchall()
    r["eventos_em_analise_por_fonte"] = {k: int(v) for k, v in tot_an}
    r["removidos_fora_da_grade"] = {k: int(v) for k, v in n_fora.items()}
    r["removidos_chave_4_tolerante"] = {"sinbiota": int(n_dup[0]), "outros_sem_numero": int(n_dup[1]),
                                        "dist_km": DIST_TOLERANTE_KM, "apenas_sinbiota": APENAS_SINBIOTA}
    with open(saida.replace(".parquet", "_efeito_specieslink.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 8:
        sys.exit(__doc__)
    main(*sys.argv[1:8])

# O que pode quebrar / como perceber:
# - O efeito na grade é medido só nos hexágonos com área no Brasil onde o speciesLink tem coordenada consistente.
#   Até 24/12/2026 esse filtro não existia, e hexágonos fora da grade inflavam "hexágonos que passam a ter dados".
# - Registros de praia ou mangue com coordenada um pouco mar adentro saem junto com os erros de coordenada.
# - Chave 4 tolerante: um registro sem número pode ser retirado por coincidir com coleta diferente da mesma espécie,
#   no mesmo ano e a até 1 km (sítio muito coletado). Perceberia como queda de pares hexágono × espécie novos maior
#   que a esperada; o JSON informa quantos registros a regra retirou.
# - `grupo_ffb` vem do binômio aceito da FFB: registros sem casamento com a FFB ficam com grupo vazio e em_analise = TRUE.
#   Cianobactérias e outros grupos fora da FFB já ficam fora das métricas por origem = 'fora_da_ffb'.
# - "Espécies sem nenhum evento no GBIF" depende do casamento com a FFB nas duas fontes; nomes não casados ficam de fora.
# - Se o número de argumentos estiver errado, o script mostra este cabeçalho e para.
