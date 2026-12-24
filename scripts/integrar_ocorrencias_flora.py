"""
integrar_ocorrencias_flora.py

Monta a base integrada de ocorrências de flora (fontes oportunistas), sem duplicar eventos:
  - GBIF: registros do cenário padrão (filtro `usar`), um por evento de coleta;
  - speciesLink: só os eventos utilizáveis que NÃO estão no GBIF (evento_no_gbif = FALSE).
O IFN fica fora: é fonte própria, de amostragem sistemática (decisão D7).

Também mede o efeito do speciesLink na grade: hexágonos com eventos novos, hexágonos que passam de
"insuficiente" (< 20 eventos de nativas) para "suficiente", e pares hexágono × espécie novos.

Uso:
    python integrar_ocorrencias_flora.py <gbif_preparado.parquet> <gbif_bruto.parquet> <gbif_species_x_ffb.parquet>
           <specieslink_preparado.parquet> <saida.parquet>
Requer: duckdb.
"""
import sys
import json
import duckdb

N_MIN = 20   # mesmo limiar do mapa de completude


def main(gprep, gbruto, gmapa, slprep, saida):
    con = duckdb.connect(); con.execute("SET threads=2; SET memory_limit='4GB'")
    # GBIF: eventos únicos do cenário padrão, com nome FFB e origem (junção pelo nome interpretado + publicado)
    con.execute(f"""CREATE TABLE g AS
        WITH ev AS (
            SELECT p.gbifID, p.hex_id, p.ano, p.periodo, p.tipo_evidencia, p.species, p.f_acima_especie,
                   array_to_string(list_slice(string_split(regexp_replace(trim(b.verbatimScientificName), ' [x×] ', ' ', 'g'), ' '), 1, 2), ' ') AS vb
            FROM '{gprep}' p JOIN (SELECT gbifID, verbatimScientificName FROM '{gbruto}') b USING (gbifID)
            WHERE p.usar AND p.primeiro_do_evento)
        SELECT 'GBIF' AS fonte, CAST(ev.gbifID AS VARCHAR) AS id_fonte, ev.hex_id, ev.ano, ev.periodo, ev.tipo_evidencia,
               CASE WHEN ev.f_acima_especie THEN NULL ELSE m.nome_aceito_ffb END AS nome_aceito_ffb,
               CASE WHEN ev.f_acima_especie THEN 'acima_de_especie' ELSE coalesce(m.origem, 'fora_da_ffb') END AS origem
        FROM ev LEFT JOIN '{gmapa}' m ON ev.species = m.species AND ev.vb IS NOT DISTINCT FROM m.verbatim_binomio""")
    # speciesLink: só eventos utilizáveis ausentes do GBIF
    con.execute(f"""CREATE TABLE s AS
        SELECT 'speciesLink' AS fonte, CAST(id_sl AS VARCHAR) || '|' || uf_arquivo AS id_fonte, hex_id, ano, periodo, tipo_evidencia,
               nome_aceito_ffb,
               CASE WHEN coalesce(specificEpithet, '') = '' THEN 'acima_de_especie' ELSE origem END AS origem
        FROM '{slprep}' WHERE usar AND primeiro_do_evento AND NOT evento_no_gbif""")
    con.execute(f"COPY (SELECT * FROM g UNION ALL SELECT * FROM s) TO '{saida}' (FORMAT parquet, COMPRESSION zstd)")

    # Efeito na grade (só nativas identificadas até espécie), restrito às UFs que o speciesLink cobre até aqui
    con.execute(f"CREATE TABLE hex_sl AS SELECT DISTINCT hex_id FROM '{slprep}' WHERE hex_id IS NOT NULL AND coord_classe = 'consistent'")
    r = con.execute("""
        WITH a AS (SELECT hex_id,
                     count(*) FILTER (WHERE fonte='GBIF' AND origem='nativa') g_nat,
                     count(*) FILTER (WHERE fonte='speciesLink' AND origem='nativa') s_nat
                   FROM (SELECT * FROM g UNION ALL SELECT * FROM s) WHERE hex_id IN (SELECT hex_id FROM hex_sl) GROUP BY 1)
        SELECT count(*) hexagonos_nas_ufs_do_sl,
               sum((s_nat > 0)::int) hex_com_eventos_novos,
               sum((g_nat = 0 AND s_nat > 0)::int) hex_sem_gbif_que_ganham,
               sum((g_nat < 20 AND g_nat + s_nat >= 20)::int) hex_passam_a_suficiente,
               sum(g_nat)::BIGINT eventos_nativas_gbif, sum(s_nat)::BIGINT eventos_nativas_sl
        FROM a""").df().iloc[0].to_dict()
    pares = con.execute("""
        WITH gp AS (SELECT DISTINCT hex_id, nome_aceito_ffb FROM g WHERE origem='nativa'),
             sp AS (SELECT DISTINCT hex_id, nome_aceito_ffb FROM s WHERE origem='nativa')
        SELECT count(*) FROM sp LEFT JOIN gp USING (hex_id, nome_aceito_ffb) WHERE gp.hex_id IS NULL""").fetchone()[0]
    esp_novas = con.execute("""SELECT count(DISTINCT nome_aceito_ffb) FROM s WHERE origem='nativa'
                               AND nome_aceito_ffb NOT IN (SELECT nome_aceito_ffb FROM g WHERE nome_aceito_ffb IS NOT NULL)""").fetchone()[0]
    r = {k: int(v) for k, v in r.items()}
    r["pares_hex_especie_novos"] = int(pares); r["especies_nativas_sem_nenhum_evento_no_gbif"] = int(esp_novas)
    tot = con.execute("SELECT fonte, count(*) FROM (SELECT * FROM g UNION ALL SELECT * FROM s) GROUP BY 1").fetchall()
    r["eventos_por_fonte"] = {k: int(v) for k, v in tot}
    with open(saida.replace(".parquet", "_efeito_specieslink.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(*sys.argv[1:6])

# O que pode quebrar / como perceber:
# - O efeito na grade é medido só nos hexágonos onde o speciesLink baixado tem coordenada consistente: enquanto
#   faltarem UFs, o número nacional ainda não existe.
# - "Espécies sem nenhum evento no GBIF" depende do casamento com a FFB nas duas fontes; nomes não casados ficam de fora.
# - Rodar de novo a cada parte do speciesLink, com o preparado acumulado de todas as partes.
