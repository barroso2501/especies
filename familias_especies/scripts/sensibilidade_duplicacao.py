"""
sensibilidade_duplicacao.py - hexágonos padronizáveis (D10) conforme o rigor da regra de duplicata.
Uso: python sensibilidade_duplicacao.py <duplicatas_gbif.parquet> <ocorrencias_5.parquet> <saida.csv>     Requer: duckdb, numpy, pandas.
"""
import sys, duckdb, numpy as np, pandas as pd
P, O, sai = sys.argv[1:4]; c = duckdb.connect()
def cob(n, f1, f2, m=0):  # Chao et al. 2014, igual ao script da D10
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(f2 > 0, (n-1)*f1/((n-1)*f1+2*f2), (n-1)*(f1-1)/((n-1)*(f1-1)+2))
        return np.clip(1-(f1/n)*np.clip(np.nan_to_num(a, nan=0.), 0, 1)**(m+1), 0, 1)
data = "(left(dt,10)=left(dt_mantido,10) AND length(dt)>=10 AND length(dt_mantido)>=10)"
linhas = []
# Cada regra retira um conjunto de duplicatas, da mais estrita à mais ampla
for nome, w in [("atual", "false"), ("mesma data, mesmo hexágono, até 1 km", f"{data} AND km<=1 AND hex_id=hex_mantido"), ("mesma data, mesmo hexágono", f"{data} AND hex_id=hex_mantido"),
                ("mesma data", data), ("todas (mesmo ano)", "true")]:
    t = c.execute(f"""WITH fs AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM '{O}' WHERE em_analise AND origem='nativa' AND nome_aceito_ffb IS NOT NULL
        AND NOT (fonte='GBIF' AND id_fonte IN (SELECT id FROM '{P}' WHERE {w})) GROUP BY 1,2)
        SELECT hex_id, sum(f) n, count(*) S, sum((f=1)::int) f1, sum((f=2)::int) f2 FROM fs GROUP BY 1""").df()
    n, f1, f2, S = (t[k].astype(float).values for k in ("n", "f1", "f2", "S"))
    l = {"regra": nome, "duplicatas_gbif": c.execute(f"SELECT count(*) FROM '{P}' WHERE {w}").fetchone()[0], "eventos_nativas": int(n.sum()), "hexagonos_com_dados": len(t)}
    for nv in (.5, .6, .7, .8, .9): l[f"padronizaveis_{nv}"] = int(((n >= 20) & (S >= 10) & (cob(n, f1, f2, n) >= nv)).sum())
    linhas.append(l)
r = pd.DataFrame(linhas); r.to_csv(sai, index=False); print(r.to_string())
# O que pode quebrar: base diferente da _5 (a linha "atual" deve dar 2.971.965 eventos e 5.552 hexágonos a 0,7).
