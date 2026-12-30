"""
comparar_chresta_tese.py - compara os exemplares de Chresta curumbensis da tese de Siniscalchi (2018) com a base integrada.
Entradas (pasta familias_especies/comparacao_tese_chresta/): exsicatas_tese.csv (lista transcrita da tese e situação na base),
gbif_registros.csv (API do GBIF, 29/12/2026), pontos_fig19A.csv (pontos lidos da figura, aproximados: erro de alguns km).
Uso: python comparar_chresta_tese.py <pasta> <ocorrencias_5.parquet> <hex_40k_albers.parquet> <estados.parquet>
Requer: duckdb, geopandas, pandas, matplotlib.
"""
import sys, re, unicodedata as ud
import duckdb, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

pasta, occ, grade, ufs = sys.argv[1:5]
nz = lambda s: ud.normalize("NFKD", str(s if pd.notna(s) else "")).encode("ascii", "ignore").decode().lower()
ex = pd.read_csv(f"{pasta}/exsicatas_tese.csv", dtype=str)
g = pd.read_csv(f"{pasta}/gbif_registros.csv", dtype={"key": str, "recordNumber": str}, low_memory=False)
d = duckdb.sql(f"SELECT id_fonte, hex_id, fonte, tipo_evidencia, ano FROM '{occ}' WHERE nome_aceito_ffb='Chresta curumbensis'").df()
# 1. Marca, na base, os eventos cujo coletor e número estão no índice da tese
pares = list(zip(ex.coletor_busca.map(nz), ex.numero.map(nz)))
def na_tese(r):
    n = re.sub(r"\W", "", nz(r.recordNumber)).lstrip("0")
    return any(n == b and re.search(a, nz(r.recordedBy)) for a, b in pares if b != "s.n.")
b = d.merge(g, left_on="id_fonte", right_on="key", how="left")
b["na_tese"] = b.apply(na_tese, axis=1)
e = b[(b.fonte == "GBIF") & (b.tipo_evidencia == "especime")]
num = e.recordNumber.map(lambda s: re.sub(r"\W", "", nz(s)))
print("espécimes GBIF:", len(e), "| na tese:", e.na_tese.sum(), "| fora:", (~e.na_tese).sum(), "| fora e >=2018:", ((~e.na_tese) & (e.ano >= 2018)).sum())
# 2. Duplicatas remanescentes: mesmo número e mesmo ano, com o coletor escrito de outra forma
print("coletas distintas por número + ano (limite inferior):", pd.DataFrame({"n": num, "a": e.ano})[num != ""].drop_duplicates().shape[0], "de", (num != "").sum())
# 3. Hexágonos: com exemplar da tese ou só com outros registros
h = gpd.read_parquet(grade).merge(b.groupby("hex_id").agg(n=("id_fonte", "size"), tese=("na_tese", "max")).reset_index(), on="hex_id")
print("hexágonos:", len(h), "| com exemplar da tese:", int(h.tese.sum()), "| só outros:", int((~h.tese.astype(bool)).sum()))
# 4. Mapa
u = gpd.read_parquet(ufs).to_crs(h.crs); p = pd.read_csv(f"{pasta}/pontos_fig19A.csv")
pp = gpd.GeoSeries(gpd.points_from_xy(p.lon, p.lat), crs=4674).to_crs(h.crs)
fig, ax = plt.subplots(figsize=(8, 7.5)); t = h.tese.astype(bool)
h[t].plot(ax=ax, color="#256abf", edgecolor="white", lw=.4); h[~t].plot(ax=ax, color="#a9cbf5", edgecolor="white", lw=.4)
u.boundary.plot(ax=ax, color="#666666", lw=.8); pp.plot(ax=ax, color="none", edgecolor="#c2410c", markersize=70, lw=1.8, zorder=5)
x0, y0, x1, y1 = h.total_bounds; m = 90000; ax.set_xlim(x0-m, x1+m); ax.set_ylim(y0-m, y1+m); ax.set_axis_off()
ax.legend(handles=[Patch(color="#256abf", label="Hexágono da base com exemplar citado na tese"), Patch(color="#a9cbf5", label="Hexágono da base só com outros registros"),
    Line2D([], [], marker="o", ls="", mfc="none", mec="#c2410c", mew=1.8, ms=9, label="Ponto ou grupo visível na figura 19A (aproximado)")], loc="lower left", fontsize=9)
ax.set_title("$\\it{Chresta\\ curumbensis}$: tese de 2018 e nossa base", fontsize=12)
fig.savefig(f"{pasta}/comparacao_tese_base.png", dpi=170, bbox_inches="tight")
# O que pode quebrar: coletor escrito de forma muito diferente não casa (conte os "fora" à mão); a figura 19A tem pontos encobertos.
