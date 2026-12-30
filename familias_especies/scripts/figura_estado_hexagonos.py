"""
figura_estado_hexagonos.py - mapa da vegetação nativa (2024) nos hexágonos com registro da espécie + chance de haver registro por esforço.
Uso: python figura_estado_hexagonos.py "<Nome>" <pasta com saídas de estado_hexagonos_especie.py> <hex_40k_albers.parquet> <estados.parquet>
Requer: pandas, geopandas, matplotlib.
"""
import sys, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
nome, pasta, grade, ufs = sys.argv[1:5]
h = pd.read_csv(f"{pasta}/hexagonos_com_registro.csv"); r = pd.read_csv(f"{pasta}/regiao_de_comparacao.csv")
G = gpd.read_parquet(grade)[["hex_id", "geometry"]]; g = G.merge(h, on="hex_id"); u = gpd.read_parquet(ufs).to_crs(g.crs)
# UF de cada hexágono (ponto interno), só para o resumo por estado
pt = gpd.GeoDataFrame(g[["hex_id"]], geometry=g.representative_point(), crs=g.crs)
g["uf"] = gpd.sjoin(pt, u[["abbrev_state", "geometry"]], how="left").drop_duplicates("hex_id").set_index("hex_id").abbrev_state.reindex(g.hex_id).values
CL = [(0, 30, "#d9e8c9", "menos de 30%"), (30, 50, "#a3cd8b", "30 a 50%"), (50, 70, "#4f9d5b", "50 a 70%"), (70, 101, "#14532d", "70% ou mais")]
fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6.6), dpi=150, gridspec_kw={"width_ratios": [1.5, 1]})
u.boundary.plot(ax=a, color="#888888", lw=.7); leg = []
for lo, hi, cor, rot in CL:
    s = g[(g.nativa_2024 >= lo) & (g.nativa_2024 < hi)]; leg.append(Patch(facecolor=cor, label=f"{rot} ({len(s)})"))
    if len(s): s.plot(ax=a, color=cor, edgecolor="#555555", lw=.4)
v = g[g.ultimo_ano < 2000]                                   # hexágonos cujo registro mais recente é anterior a 2000
a.scatter(v.representative_point().x, v.representative_point().y, s=16, color="#e4572e", zorder=5, lw=0)
leg.append(Line2D([], [], marker="o", ls="", color="#e4572e", ms=5, label=f"último registro antes de 2000 ({len(v)})"))
x0, y0, x1, y1 = g.total_bounds; m = 90000; a.set_xlim(x0-m, x1+m); a.set_ylim(y0-m, y1+m); a.set_axis_off()
for p, s in zip(u.representative_point(), u.abbrev_state):
    if x0-m < p.x < x1+m and y0-m < p.y < y1+m: a.text(p.x, p.y, s, color="#333333", fontsize=11, ha="center", va="center")
a.legend(handles=leg, title="Vegetação nativa em 2024", loc="lower left", fontsize=8.5, title_fontsize=9)
a.set_title("Hexágonos com registro", loc="left", fontsize=11)
rot = ["1 a 20", "21 a 100", "101 a 300", "301 a 1.000", "mais de 1.000"]
r = r[r.eventos_flora > 0]; r["f"] = pd.cut(r.eventos_flora, [0, 20, 100, 300, 1000, 1e9], labels=rot)
q = r.groupby("f", observed=False).tem.agg(["sum", "count"]); q["pct"] = 100*q["sum"]/q["count"]
b.barh(rot, q.pct, color="#3b6ea8", height=.6); b.invert_yaxis(); b.set_xlim(0, 100)
for i, (_, l) in enumerate(q.iterrows()): b.text(l.pct+1.5, i, f"{l.pct:.0f}% ({int(l['sum'])} de {int(l['count'])})", va="center", fontsize=9.5)
b.spines[["top", "right"]].set_visible(False); b.set_xlabel("% dos hexágonos da região com registro da espécie"); b.set_ylabel("Coletas de plantas nativas no hexágono")
b.set_title("Onde se coletou mais, ela aparece mais", loc="left", fontsize=11)
fig.suptitle(f"{nome}: estado dos hexágonos de 40.000 ha com registro", x=.02, ha="left", fontsize=13)
fig.text(.02, .01, "GBIF + speciesLink (base _6); MapBiomas Coleção 11, 2024. Região: Cerrado dentro do polígono convexo dos registros. O estado do hexágono não é o do local da coleta.", fontsize=7.5, color="#555555")
fig.tight_layout(rect=(0, .03, 1, .97)); fig.savefig(f"{pasta}/estado_hexagonos.png")
print(q); print(g.groupby("uf").agg(n=("hex_id", "size"), nativa=("nativa_2024", "median"), n85=("nativa_1985","median"), reg=("registros", "sum")))
print("nativa<50:", (g.nativa_2024 < 50).sum(), "<30:", (g.nativa_2024 < 30).sum(), ">=70:", (g.nativa_2024 >= 70).sum(), "em 1985 <50:", (g.nativa_1985 < 50).sum(), "1985>=70", (g.nativa_1985>=70).sum())
print("antes de 2000:", len(v), "destes nativa<50:", (v.nativa_2024 < 50).sum()); print(v[["uf", "ultimo_ano", "nativa_1985", "nativa_2024", "registros", "eventos_flora"]].to_string())
n = g[g.registros == 1]; print("um registro:", len(n), "| sem ano:", g.ultimo_ano.isna().sum(), "| registros:", g.registros.sum())
print("registros em hexágonos <50%:", g[g.nativa_2024 < 50].registros.sum(), "| >=70%:", g[g.nativa_2024 >= 70].registros.sum(), "| top3:", g.registros.nlargest(3).tolist())
print("com registro desde 2010 e nativa<50:", ((g.ultimo_ano>=2010)&(g.nativa_2024<50)).sum(), "desde 2010:", (g.ultimo_ano>=2010).sum(), "padroniz.:", (g.cobertura_2n>=.7).sum())
# O que pode quebrar: hexágono na divisa recebe a UF do seu ponto interno; as classes do mapa têm de somar o total de hexágonos.
