"""
mapa_especie.py - mapa dos hexágonos com registro de UMA espécie na base integrada de flora.
Uso: python mapa_especie.py "<Nome aceito na FFB>" <ocorrencias_5.parquet> <hex_40k_albers.parquet> <estados.parquet> <saida.png>
Requer: duckdb, geopandas, matplotlib.
"""
import sys
import duckdb, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

nome, occ, grade, ufs, saida = sys.argv[1:6]
# 1. Conta eventos por hexágono
d = duckdb.execute(f"SELECT hex_id, count(*) n FROM '{occ}' WHERE nome_aceito_ffb = ? AND em_analise GROUP BY 1", [nome]).df()
if d.empty:
    sys.exit("Nenhum evento com esse nome. Confira se é o nome aceito na FFB.")
# 2. Junta à grade e leva os estados para a mesma projeção (Albers)
g = gpd.read_parquet(grade).merge(d, on="hex_id")
u = gpd.read_parquet(ufs).to_crs(g.crs)
# 3. Desenha com classes fixas e enquadra na área dos registros, com margem de 120 km
fig, ax = plt.subplots(figsize=(8, 7.5))
cm = ListedColormap(["#b7d3f6", "#6da7ec", "#256abf", "#0d366b"]); lim = [1, 2, 6, 11, max(12, d.n.max() + 1)]
g.plot(column="n", ax=ax, cmap=cm, norm=BoundaryNorm(lim, 4), edgecolor="white", linewidth=.4)
u.boundary.plot(ax=ax, color="#666666", linewidth=.8)
x0, y0, x1, y1 = g.total_bounds; m = 120000
ax.set_xlim(x0 - m, x1 + m); ax.set_ylim(y0 - m, y1 + m)
for p, s in zip(u.representative_point(), u.abbrev_state):
    if x0 - m < p.x < x1 + m and y0 - m < p.y < y1 + m:
        ax.text(p.x, p.y, s, color="#444444", fontsize=11, ha="center")
rot = ["1", "2 a 5", "6 a 10", f"11 a {max(11, d.n.max())}"]
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in cm.colors], labels=rot, title="Eventos de coleta\nou observação", loc="lower left", frameon=True)
ax.set_axis_off()
ax.set_title(f"$\\it{{{nome.replace(' ', chr(92) + ' ')}}}$: {d.n.sum()} eventos em {len(d)} hexágonos de 40.000 ha", fontsize=12)
fig.text(.5, .03, "GBIF + speciesLink, base integrada de 24/12/2026. Mostra onde houve registro, não a distribuição da espécie.", ha="center", fontsize=8.5, color="#555555")
fig.savefig(saida, dpi=170, bbox_inches="tight")
# O que pode quebrar: nome que não é o aceito na FFB (o script para e avisa); hexágono fora da grade some (compare a soma no título).
