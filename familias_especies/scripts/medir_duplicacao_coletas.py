"""
medir_duplicacao_coletas.py

Mede, na base integrada (_5), coletas do GBIF que aparecem mais de uma vez porque o coletor foi escrito de formas diferentes.
NÃO altera a base: só mede e grava a lista de duplicatas para revisão.

Regra: dois eventos são a mesma coleta quando têm o mesmo nome aceito, o mesmo número de coleta (só algarismos + letra final),
o mesmo ano e pelo menos um sobrenome de coletor em comum (4+ letras, sem prenomes e agnomes frequentes).
Só é testado quem tem coletor, número e ano. O speciesLink não é testado (a base não guarda o coletor dele).

Uso: python medir_duplicacao_coletas.py <gbif.parquet> <ocorrencias_5.parquet> <hex_40k_albers.parquet> <hex_bioma.parquet> <ffb_nomes_aceitos.csv> <pasta_saida>
Requer: duckdb, numpy, pandas.
"""
import sys, json
import duckdb, numpy as np, pandas as pd

gb, occ, grade, hexb, ffb, out = sys.argv[1:7]
c = duckdb.connect(); c.execute("SET threads=4; SET memory_limit='11GB'")
PREN = "maria joao jose carlos paulo antonio luiz luis pedro francisco marcos marcelo filho junior neto sobrinho equipe outros projeto coletor".split()

# 1. Eventos do GBIF na base, com coletor, número, data e coordenada originais
c.execute(f"""CREATE TABLE b AS SELECT o.id_fonte id, o.hex_id, o.ano, o.nome_aceito_ffb sp, o.origem, o.em_analise, o.tipo_evidencia, g.recordedBy col,
     g.eventDate dt, TRY_CAST(g.lat_txt AS DOUBLE) lat, TRY_CAST(g.lon_txt AS DOUBLE) lon, TRY_CAST(g.unc AS DOUBLE) unc, g.institutionCode inst,
     regexp_extract(regexp_replace(lower(g.recordNumber), '[^0-9a-z]', '', 'g'), '0*([0-9]+[a-z]?)$', 1) num
   FROM (SELECT * FROM '{occ}' WHERE fonte='GBIF') o JOIN '{gb}' g ON g.gbifID = o.id_fonte""")
# 2. Só entram grupos (nome + número + ano) com mais de um evento
c.execute("""CREATE TABLE t AS SELECT *, dense_rank() OVER (ORDER BY sp, num, ano) gr FROM b
   WHERE sp IS NOT NULL AND ano IS NOT NULL AND col IS NOT NULL AND num <> '' AND tipo_evidencia = 'especime'""")
test = c.execute("SELECT count(*) FROM t").fetchone()[0]
c.execute("CREATE TABLE m AS SELECT * FROM t WHERE gr IN (SELECT gr FROM t GROUP BY 1 HAVING count(*) > 1)")
# 3. Sobrenomes de cada evento
pl = ",".join(f"'{p}'" for p in PREN)
c.execute(f"""CREATE TABLE tk AS SELECT DISTINCT id, gr, tok FROM (SELECT id, gr, unnest(regexp_split_to_array(lower(strip_accents(col)), '[^a-z]+')) tok FROM m)
   WHERE length(tok) >= 4 AND tok NOT IN ({pl})""")
# 4. Liga eventos com sobrenome em comum; repete até estabilizar (A liga a B, B liga a C)
c.execute("CREATE TABLE lab AS SELECT id, id AS r FROM m")
while True:
    c.execute("""CREATE OR REPLACE TABLE lab2 AS SELECT l.id, least(l.r, coalesce(min(x.mr), l.r)) r FROM lab l LEFT JOIN
        (SELECT tk.id, min(q.mr) mr FROM tk JOIN (SELECT gr, tok, min(r) mr FROM tk JOIN lab USING (id) GROUP BY 1, 2) q USING (gr, tok) GROUP BY 1) x
        ON x.id = l.id GROUP BY l.id, l.r""")
    ch = c.execute("SELECT count(*) FROM lab JOIN lab2 USING (id) WHERE lab.r <> lab2.r").fetchone()[0]
    c.execute("DROP TABLE lab"); c.execute("ALTER TABLE lab2 RENAME TO lab")
    if ch == 0: break
# 5. Em cada coleta fica o evento de menor incerteza declarada; os demais são duplicatas
c.execute("""CREATE TABLE z AS SELECT m.*, r, row_number() OVER (PARTITION BY r ORDER BY unc NULLS LAST, id) k, count(*) OVER (PARTITION BY r) tam FROM m JOIN lab USING (id)""")
c.execute("""CREATE TABLE d AS SELECT z.*, a.id id_mantido, a.col col_mantido, a.dt dt_mantido, a.hex_id hex_mantido,
     111.32*sqrt(power(z.lat-a.lat,2)+power((z.lon-a.lon)*cos(radians(z.lat)),2)) km FROM z JOIN z a ON a.r=z.r AND a.k=1 WHERE z.k>1""")
c.execute(f"COPY (SELECT id, id_mantido, sp, num, ano, col, col_mantido, dt, dt_mantido, inst, hex_id, hex_mantido, round(km,2) km FROM d) TO '{out}/duplicatas_gbif.parquet' (FORMAT parquet, COMPRESSION zstd)")
q = lambda s: c.execute(s).df()
R = {"eventos_gbif_na_base": c.execute("SELECT count(*) FROM b").fetchone()[0], "testaveis": test, "duplicatas": c.execute("SELECT count(*) FROM d").fetchone()[0]}
# 6. Plausibilidade: distância e data entre a duplicata e o evento mantido
print(q("""SELECT count(*) n, avg((km<=1)::int) ate_1km, avg((km<=10)::int) ate_10km, avg((km>50)::int) mais_50km, avg((hex_id<>hex_mantido)::int) outro_hex,
   avg((left(dt,10)=left(dt_mantido,10))::int) FILTER (WHERE length(dt)>=10 AND length(dt_mantido)>=10) mesma_data, avg((col=col_mantido)::int) coletor_identico FROM d""").to_string())
# 6b. Controle: mesmo nome + número + ano SEM sobrenome em comum (coincidências e grafias que a regra perde)
print(q("""SELECT count(*) pares, avg((km<=1)::int) ate_1km, avg(ig::int) mesma_data FROM (SELECT 111.32*sqrt(power(x.lat-y.lat,2)+power((x.lon-y.lon)*cos(radians(x.lat)),2)) km,
   left(x.dt,10)=left(y.dt,10) ig FROM z x JOIN z y ON x.gr=y.gr AND x.r<y.r AND x.k=1 AND y.k=1)""").to_string())
# 7. Efeito na cobertura (D10), nas três janelas
def tab(f, extra):
    return q(f"""WITH fs AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM '{occ}' WHERE em_analise AND origem='nativa' AND nome_aceito_ffb IS NOT NULL {f} {extra} GROUP BY 1,2)
      SELECT hex_id, sum(f)::BIGINT n, count(*) S, sum((f=1)::int)::BIGINT f1, sum((f=2)::int)::BIGINT f2 FROM fs GROUP BY 1""")
def cob(n, f1, f2, m=0):
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(f2 > 0, (n-1)*f1/((n-1)*f1+2*f2), (n-1)*(f1-1)/((n-1)*(f1-1)+2))
        return np.clip(1-(f1/n)*np.clip(np.nan_to_num(a, nan=0.0), 0, 1)**(m+1), 0, 1)
bio = pd.read_parquet(hexb)[["hex_id", "bioma"]]; lin = []; S7 = {}
for jan, f in [("todos os anos", ""), ("a partir de 1985", "AND ano>=1985"), ("a partir de 2000", "AND ano>=2000")]:
    for v, extra in [("atual", ""), ("sem duplicatas", "AND NOT (fonte='GBIF' AND id_fonte IN (SELECT id FROM d))")]:
        t = tab(f, extra); n, f1, f2, S = (t[k].astype(float).values for k in ("n", "f1", "f2", "S"))
        t["pad"] = (n >= 20) & (S >= 10) & (cob(n, f1, f2, m=n) >= .7); t["c0"] = cob(n, f1, f2); S7[jan, v] = t
        t = t.merge(bio, on="hex_id", how="left")
        for bn, s in [("Brasil", t)] + list(t.groupby("bioma")):
            lin.append((jan, bn, v, int(s.n.sum()), int(s.pad.sum())))
L = pd.DataFrame(lin, columns=["janela", "bioma", "versao", "eventos", "padronizaveis_0_7"]).pivot(index=["janela", "bioma"], columns="versao").reset_index()
L.columns = ["_".join(x for x in k if x).replace(" ", "_") for k in L.columns]
L["queda_eventos_pct"] = (100*(1-L.eventos_sem_duplicatas/L.eventos_atual)).round(1); L["queda_padronizaveis_pct"] = (100*(1-L.padronizaveis_0_7_sem_duplicatas/L.padronizaveis_0_7_atual)).round(1)
L.to_csv(f"{out}/efeito_cobertura.csv", index=False); print(L.to_string())
x = S7["todos os anos", "atual"].merge(S7["todos os anos", "sem duplicatas"], on="hex_id", suffixes=("_a", "_s"), how="left"); y = x[(x.n_a >= 20) & (x.n_s >= 20)]
R["cobertura_obs_mediana_atual"], R["cobertura_obs_mediana_sem_dup"] = float(y.c0_a.median()), float(y.c0_s.median())
R["padronizaveis_perdidos"], R["ganhos"] = int((x.pad_a & ~x.pad_s.fillna(False).astype(bool)).sum()), int((~x.pad_a & x.pad_s.fillna(False).astype(bool)).sum()); R["hexagonos_sem_registro_depois"] = int(x.n_s.isna().sum())
# 8. Famílias e espécies mais afetadas
F = q(f"""WITH f AS (SELECT nome_cientifico sp, any_value(familia) familia, bool_or(ameacada='sim') am FROM read_csv('{ffb}', all_varchar=true, header=true) WHERE rank='ESPECIE' GROUP BY 1),
   e AS (SELECT nome_aceito_ffb sp, count(*) n FROM '{occ}' WHERE em_analise AND origem='nativa' GROUP BY 1), u AS (SELECT sp, count(*) nd FROM d GROUP BY 1)
   SELECT f.*, n, coalesce(nd,0) nd FROM e JOIN f USING (sp) LEFT JOIN u USING (sp)""")
F.rename(columns={"sp": "especie", "am": "ameacada", "n": "eventos", "nd": "duplicatas"}).to_csv(f"{out}/duplicatas_por_especie.csv", index=False)
a = F[F.am]; R["pct_dup_ameacadas"], R["pct_dup_demais"] = round(100*a.nd.sum()/a.n.sum(), 1), round(100*F[~F.am].nd.sum()/F[~F.am].n.sum(), 1)
R["ameacadas_1_a_5"] = [int(a.n.between(1, 5).sum()), int((a.n-a.nd).between(1, 5).sum())]
k = F.groupby("familia")[["n", "nd"]].sum(); k = k[k.n >= 5000]; k["pct"] = (100*k.nd/k.n).round(1); print(k.sort_values("pct").iloc[[0, 1, 2, -3, -2, -1]])
print("Chresta curumbensis", F[F.sp == "Chresta curumbensis"].values.tolist())
print(json.dumps(R, ensure_ascii=False, indent=1)); json.dump(R, open(f"{out}/resumo.json", "w"), ensure_ascii=False, indent=2)
q("SELECT sp,num,ano,col,col_mantido,dt,dt_mantido,round(km,1) km,inst FROM d USING SAMPLE reservoir(60 ROWS) REPEATABLE (7)").to_csv(f"{out}/amostra_60.csv", index=False)
# O que pode quebrar: sobrenome comum (Silva, Santos) pode unir coletas diferentes de mesmo nome, número e ano (veja a amostra e a distância);
# coletor sem nenhum sobrenome em comum entre as grafias não é detectado (a medida é um limite inferior nesses casos).
