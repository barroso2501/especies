"""
mapas_base6.py
Mapas de esforço, completude e níveis de cobertura com a base integrada _6 (D12). Não altera os mapas da _5.
Esforço e completude: usa a função de knowledge/scripts/mapa_esforco_completude_integrada.py, trocando só o texto da fonte.
Níveis: usa a cobertura por hexágono já calculada por d10_niveis_janelas.py.

Uso: python mapas_base6.py <pasta knowledge/scripts> <base_6.parquet> <hex_40k_albers.parquet> <limite do Brasil: .shp ou .parquet de UFs>
                           <hex_cobertura_base5_base6.parquet> <pasta_saida>
Requer: duckdb, numpy, pandas, geopandas, matplotlib.
"""
import sys, json, os, tempfile
import geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
pasta_scripts, base, grade_arq, limite, cob_arq, saida = sys.argv[1:7]
sys.path.insert(0, pasta_scripts)
import mapa_esforco_completude_integrada as M

# 1. Limite do país: se vier por UF, une tudo num polígono só e grava num arquivo temporário para a função original
br = gpd.read_parquet(limite) if limite.endswith(".parquet") else gpd.read_file(limite)
br = br.dissolve().reset_index(drop=True)[["geometry"]]
tmp = os.path.join(tempfile.mkdtemp(), "brasil.gpkg"); br.to_file(tmp)

# 2. Esforço e completude, com a fonte dizendo qual é a base
M.FONTE = M.FONTE.replace("algas fora).", "algas fora) e sem cópias da mesma coleta (D12, base _6).").replace("limite IBGE 2025", "limite IBGE 2020 simplificado (geobr)")
assert "base _6" in M.FONTE
M.main(base, grade_arq, tmp, f"{saida}/mapa_flora_integrada_base6")

# 3. Níveis alcançáveis (cobertura extrapolada até o dobro da amostra)
g = gpd.read_parquet(grade_arq); g = g[g.frac_brasil > 0]
import pandas as pd
g = g.merge(pd.read_parquet(cob_arq)[["hex_id", "eventos_base_6", "cob_2n_base_6"]], on="hex_id")
br = br.to_crs(g.crs); c = g.cob_2n_base_6
classes = [("sem eventos de nativas", "#e6e6e6", g.eventos_base_6.isna()),
           ("cobertura < 0,5, ou < 20 eventos, ou < 10 espécies", "#c9c9c9", g.eventos_base_6.notna() & ~(c >= .5))]
lim = [.5, .6, .7, .8, .9, 9]
for a, b, cor, r in zip(lim, lim[1:], M.AZUIS, ["0,5–0,6", "0,6–0,7", "0,7–0,8", "0,8–0,9", "≥ 0,9"]):
    classes.append((r, cor, (c >= a) & (c < b)))
assert sum(int(s.sum()) for *_, s in classes) == len(g)      # cada hexágono cai numa classe só
fig, ax = plt.subplots(figsize=(7.5, 8.4), dpi=150)
for r, cor, s in classes:
    if s.any(): g[s].plot(ax=ax, color=cor, linewidth=0)
M.moldura(ax, br)
ax.legend(handles=[Patch(facecolor=cor, label=f"{r} ({M.fmt(s.sum())})") for r, cor, s in classes[2:] + classes[:2]],
          title="Cobertura alcançável (padronizável em qualquer nível até ela)", loc="upper center", bbox_to_anchor=(.5, .02), ncol=2, frameon=False, fontsize=7.5, title_fontsize=8)
fig.suptitle("Até que nível de cobertura cada hexágono pode ser padronizado\nflora nativa terrestre, base _6, todos os anos", x=.02, ha="left", fontsize=11, color=M.TINTA)
fig.text(.02, .01, "Cobertura extrapolada até o dobro da amostra (Chao et al. 2014). Corte adotado: 0,7 (D10). Grade de 40.000 ha.", fontsize=6.5, color=M.TINTA)
plt.subplots_adjust(left=.01, right=.99, top=.9, bottom=.16); fig.savefig(f"{saida}/mapa_hex_niveis_padronizacao_base6.png")
json.dump({r: int(s.sum()) for r, _, s in classes}, open(f"{saida}/niveis_classes_base6.json", "w"), ensure_ascii=False, indent=1)
print({r: int(s.sum()) for r, _, s in classes})
# O que pode quebrar / como perceber: mapa todo cinza = grade e base não casam por hex_id;
# as três classes ≥ 0,7 têm de somar 3.186, o total da D10.
