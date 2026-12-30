"""
d10_niveis_janelas.py
Refaz as contagens nacionais da D10 (cobertura 0,7 em três janelas; níveis 0,5 a 0,9) para duas versões da base
e desenha o mapa do que mudou. Mesmas fórmulas e limiares de knowledge/scripts/hex_padronizaveis_cobertura.py.

Uso: python d10_niveis_janelas.py <base_antiga.parquet> <base_nova.parquet> <hex_40k_albers.parquet> <pasta_saida>
Requer: duckdb, numpy, pandas, geopandas, matplotlib.
"""
import sys, json, hashlib, platform
import duckdb, numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

antiga, nova, grade_arq, saida = sys.argv[1:5]
JANELAS = {"todos os anos": "", "a partir de 1985": "AND ano>=1985", "a partir de 2000": "AND ano>=2000"}
NIVEIS = [0.5, 0.6, 0.7, 0.8, 0.9]
con = duckdb.connect()

def tabela(base, filtro):
    """Por hexágono: eventos (n), espécies (S), espécies com um (f1) e com dois eventos (f2). Só nativas em análise."""
    return con.execute(f"""WITH fs AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM read_parquet('{base}')
      WHERE em_analise AND origem='nativa' AND nome_aceito_ffb IS NOT NULL {filtro} GROUP BY 1,2)
      SELECT hex_id, sum(f) n, count(*) S, sum((f=1)::int) f1, sum((f=2)::int) f2 FROM fs GROUP BY 1""").df()

def cobertura(n, f1, f2, m=0):
    """Chao et al. (2014): cobertura esperada com n+m eventos (m=0: a observada)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(f2 > 0, (n-1)*f1/((n-1)*f1+2*f2), (n-1)*(f1-1)/((n-1)*(f1-1)+2))
        a = np.clip(np.nan_to_num(a, nan=0.0), 0, 1)
        return np.clip(1-(f1/n)*a**(m+1), 0, 1)

grade = gpd.read_parquet(grade_arq); grade = grade[grade.frac_brasil > 0]
res, por_hex = {}, grade[["hex_id"]].copy()
for rot, base in (("base_5", antiga), ("base_6", nova)):
    res[rot] = {}
    for nome, filtro in JANELAS.items():
        t = tabela(base, filtro)
        n, S, f1, f2 = (t[c].astype(float).values for c in ("n", "S", "f1", "f2"))
        apto = (n >= 20) & (S >= 10)                       # mínimos da D10
        c0, c2 = cobertura(n, f1, f2), cobertura(n, f1, f2, n)
        r = {"eventos_nativas": int(n.sum()), "hex_com_dados": len(t),
             "ja_com_0_7": int((apto & (c0 >= .7)).sum()),
             "chegam_extrapolando": int((apto & (c0 < .7) & (c2 >= .7)).sum()),
             "niveis": {str(k): int((apto & (c2 >= k)).sum()) for k in NIVEIS}}
        r["pct_do_pais_0_7"] = round(100*r["niveis"]["0.7"]/len(grade), 1)
        r["sem_nivel"] = len(t) - r["niveis"]["0.5"]; r["sem_eventos"] = len(grade) - len(t)
        res[rot][nome] = r
        if nome == "todos os anos":                         # guarda a cobertura por hexágono
            t[f"cob_2n_{rot}"] = np.where(apto, c2, np.nan)
            por_hex = por_hex.merge(t[["hex_id", "n", f"cob_2n_{rot}"]].rename(columns={"n": f"eventos_{rot}"}), on="hex_id", how="left")

a, b = por_hex.cob_2n_base_5 >= .7, por_hex.cob_2n_base_6 >= .7
por_hex["mudanca_0_7"] = np.select([a & b, a & ~b, ~a & b], ["continua", "deixa de ser", "passa a ser"], "não padronizável")
res["mudanca_0_7"] = por_hex.mudanca_0_7.value_counts().to_dict()
por_hex.to_parquet(f"{saida}/hex_cobertura_base5_base6.parquet")
# proveniência: hashes das entradas e versões
res["proveniencia"] = {"python": platform.python_version(), "duckdb": duckdb.__version__, "pandas": pd.__version__,
    "sha256": {p.split("/")[-1]: hashlib.file_digest(open(p, "rb"), "sha256").hexdigest() for p in (antiga, nova, grade_arq)}}
json.dump(res, open(f"{saida}/d10_niveis_janelas.json", "w"), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=1))

# mapa do que mudou
g = grade.merge(por_hex[["hex_id", "mudanca_0_7"]], on="hex_id")
cores = {"não padronizável": "#e6e6e6", "continua": "#257de0", "deixa de ser": "#f47230", "passa a ser": "#111111"}
fig, ax = plt.subplots(figsize=(7.5, 8), dpi=150); leg = []
for k, c in cores.items():
    s = g[g.mudanca_0_7 == k]
    if len(s):
        s.plot(ax=ax, color=c, linewidth=0); leg.append(Patch(facecolor=c, label=f"{k} ({len(s):,})".replace(",", ".")))
x0, x1 = g.geometry.centroid.x.quantile([.001, 1]); ax.set_xlim(x0-1e5, g[g.frac_brasil > .5].total_bounds[2]+5e4); ax.set_axis_off()
ax.legend(handles=leg, loc="lower left", frameon=False, fontsize=9)
fig.suptitle("Hexágonos padronizáveis a cobertura 0,7 depois de tirar as cópias da mesma coleta\n(base _5 para base _6, flora nativa, todos os anos)", x=.02, ha="left", fontsize=10.5)
plt.subplots_adjust(left=.01, right=.99, top=.92, bottom=.01); fig.savefig(f"{saida}/mapa_mudanca_padronizaveis.png")

# O que pode quebrar / como perceber:
# - Se base_5 não der 5.552 (todos os anos), 5.008 (1985) e 4.167 (2000), a base ou a grade não é a da D10 publicada.
# - Os números dependem das colunas em_analise, origem, nome_aceito_ffb, hex_id e ano; nome trocado gera erro do DuckDB.
