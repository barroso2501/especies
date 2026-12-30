"""
mapa_ifn.py

Visualização do Inventário Florestal Nacional (IFN/SFB) como fonte própria (decisão D7), na grade hexagonal
de 40.000 ha (D5):
  (a) esforço: fustes medidos por hexágono (microdados DAP >= 10 e DAP 5);
  (b) complementaridade com o GBIF: em cada hexágono com conglomerado IFN, se o GBIF tem eventos de flora
      nativa suficientes (>= 20), poucos (1-19) ou nenhum.

Uso:
    python mapa_ifn.py <pasta_dap10> <pasta_dap5> <completude_por_hex.parquet> <hex_40k_albers.parquet>
                       <BR_Pais_2025.shp> <saida_prefixo>
Saídas: <prefixo>.png e <prefixo>_por_hex.parquet
Requer: duckdb, geopandas, matplotlib; gerar_grade_hex_40k_albers.py na mesma pasta.
"""
import sys
import duckdb
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
import gerar_grade_hex_40k_albers as G

TINTA = "#3d3d3d"
COR_SEM = "#e6e6e6"
AZUIS = ["#b6d5f8", "#6aabf1", "#257de0", "#1b64be", "#0e3d7e"]   # sequencial (esforço)
CAT = {"IFN é a única fonte": "#257de0",                          # categórico, slots 1-3 na ordem
       "IFN é a principal (GBIF < 20 eventos)": "#f47230",
       "GBIF com ≥ 20 eventos": "#00b894"}


def main(pasta10, pasta5, caminho_comp, caminho_grade, caminho_brasil, prefixo):
    con = duckdb.connect(); con.execute("SET threads=2")
    # 1. Fustes por conglomerado (DAP >= 10 e DAP 5 juntos), com a coordenada do ponto central
    f = con.execute(f"""
        SELECT UA, any_value(uf) AS uf, TRY_CAST(any_value(lon_pc) AS DOUBLE) AS lon, TRY_CAST(any_value(lat_pc) AS DOUBLE) AS lat,
               count(*) AS fustes, sum((MB = 'S')::int) AS com_exsicata
        FROM (SELECT UA, uf, lon_pc, lat_pc, MB FROM read_csv('{pasta10}/*', header=true, all_varchar=true, nullstr=['NA',''], union_by_name=true)
              UNION ALL
              SELECT UA, uf, lon_pc, lat_pc, MB FROM read_csv('{pasta5}/*.csv', header=true, all_varchar=true, nullstr=['NA',''], quote='"', union_by_name=true))
        GROUP BY 1""").df()
    f = f.dropna(subset=["lon", "lat"])
    q, r = G.ponto_para_hex(f.lon.values, f.lat.values)
    f["hex_id"] = G.hex_id(q, r)
    h = f.groupby("hex_id").agg(conglomerados=("UA", "nunique"), fustes=("fustes", "sum"),
                                com_exsicata=("com_exsicata", "sum")).reset_index()

    # 2. Complementaridade com o GBIF (eventos de flora nativa do mapa de completude)
    comp = gpd.read_parquet(caminho_grade)[["hex_id", "frac_brasil", "geometry"]]
    comp = comp[comp.frac_brasil > 0]
    gb = __import__("pandas").read_parquet(caminho_comp)[["hex_id", "n"]].rename(columns={"n": "eventos_gbif_nativas"})
    g = comp.merge(h, on="hex_id", how="left").merge(gb, on="hex_id", how="left")
    g["fustes"] = g.fustes.fillna(0); g["eventos_gbif_nativas"] = g.eventos_gbif_nativas.fillna(0)
    com_ifn = g.fustes > 0
    g["complementaridade"] = None
    g.loc[com_ifn & (g.eventos_gbif_nativas == 0), "complementaridade"] = "IFN é a única fonte"
    g.loc[com_ifn & (g.eventos_gbif_nativas > 0) & (g.eventos_gbif_nativas < 20), "complementaridade"] = "IFN é a principal (GBIF < 20 eventos)"
    g.loc[com_ifn & (g.eventos_gbif_nativas >= 20), "complementaridade"] = "GBIF com ≥ 20 eventos"
    g.drop(columns="geometry").to_parquet(f"{prefixo}_por_hex.parquet")
    brasil = gpd.read_file(caminho_brasil).to_crs(g.crs)

    # 3. Mapa
    fig, eixos = plt.subplots(1, 2, figsize=(13, 6.6), dpi=150)
    lim = [1, 25, 100, 250, 500, 10**9]; rot = ["1–24", "25–99", "100–249", "250–499", "≥ 500"]
    ax = eixos[0]
    g[~com_ifn].plot(ax=ax, color=COR_SEM, linewidth=0)
    g[com_ifn].plot(ax=ax, column="fustes", cmap=ListedColormap(AZUIS), norm=BoundaryNorm(lim, 5), linewidth=0)
    ax.legend(handles=[Patch(facecolor=COR_SEM, label="sem conglomerado")] + [Patch(facecolor=c, label=l) for c, l in zip(AZUIS, rot)],
              title="Fustes medidos por hexágono", loc="lower left", frameon=False, fontsize=8, title_fontsize=8)
    ax.set_title(f"Esforço do IFN: {int(g.fustes.sum()):,} fustes em {int(com_ifn.sum()):,} hexágonos".replace(",", "."),
                 fontsize=10, color=TINTA, loc="left")
    ax = eixos[1]
    g[~com_ifn].plot(ax=ax, color=COR_SEM, linewidth=0)
    cont = {}
    for cat, cor in CAT.items():
        sel = g.complementaridade == cat; cont[cat] = int(sel.sum())
        g[sel].plot(ax=ax, color=cor, linewidth=0)
    ax.legend(handles=[Patch(facecolor=c, label=f"{k} ({cont[k]:,})".replace(",", ".")) for k, c in CAT.items()]
              + [Patch(facecolor=COR_SEM, label="sem conglomerado IFN")],
              title="Hexágonos com IFN, segundo o GBIF (flora nativa)", loc="lower right", frameon=False, fontsize=8, title_fontsize=8)
    n_dep = cont["IFN é a única fonte"] + cont["IFN é a principal (GBIF < 20 eventos)"]
    ax.set_title(f"Complementaridade: em {n_dep:,} hexágonos o IFN é a única ou a principal fonte".replace(",", "."),
                 fontsize=10, color=TINTA, loc="left")
    for ax in eixos:
        brasil.boundary.plot(ax=ax, color=TINTA, linewidth=0.3)
        ax.set_axis_off()
        ax.set_xlim(brasil.total_bounds[[0, 2]] + [-50_000, 50_000])
        ax.set_ylim(brasil.total_bounds[[1, 3]] + [-50_000, 50_000])
    fig.suptitle("Inventário Florestal Nacional: amostragem sistemática da vegetação lenhosa", x=0.01, ha="left",
                 fontsize=12, color=TINTA)
    fig.text(0.01, 0.01, "Fonte: Serviço Florestal Brasileiro, IFN, microdados de árvores DAP ≥ 10 (sem SE) e DAP 5 (sem PE), "
             "versão 2024 (29/05/2025); GBIF.org (2026) https://doi.org/10.15468/dl.4qrtve, eventos de flora nativa (FFB). "
             "Grade hexagonal de 40.000 ha; limite IBGE 2025.", fontsize=6.5, color=TINTA)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.05, wspace=0.02)
    fig.savefig(f"{prefixo}.png")
    print("conglomerados:", f.UA.nunique(), "| hexágonos com IFN:", int(com_ifn.sum()), "| fustes:", int(g.fustes.sum()))
    print(cont)
    print("fustes com exsicata: %.1f%%" % (100 * f.com_exsicata.sum() / f.fustes.sum()))


if __name__ == "__main__":
    main(*sys.argv[1:7])

# O que pode quebrar / como perceber:
# - Conglomerados com coordenada ausente nos microdados ficam fora (dropna); o total impresso mostra quantos entraram.
# - SE (sem DAP >= 10) e PE (sem DAP 5) têm esforço subestimado no painel (a).
# - A classificação do painel (b) depende do mapa de completude (eventos GBIF de nativas do cenário padrão).
