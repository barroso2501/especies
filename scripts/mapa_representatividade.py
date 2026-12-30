"""
mapa_representatividade.py
Figura do teste exploratório de representatividade: (A) razão de representação por domínio natural do IBGE;
(B) dissimilaridade D observada em cada bioma contra a faixa esperada no nulo espacial.
Uso: python mapa_representatividade.py <regioes_v2025.shp> <pasta com as saídas de representatividade_dominios.py> <saida.png>
Requer: geopandas, matplotlib, pandas.
"""
import sys
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ALBERS = "+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 +x_0=5000000 +y_0=10000000 +ellps=GRS80 +units=m +no_defs"
# Classes simétricas em torno de 1 (0,5 = metade do esperado; 2 = o dobro). Vermelho = falta; azul = sobra; cinza = proporcional
LIM = [0, .5, .8, 1.25, 2, 99]
COR = ["#b2332f", "#eba09a", "#e6e5e1", "#93bdf0", "#1f5fae"]
ROT = ["menos da metade do esperado (< 0,5)", "abaixo (0,5 a 0,8)", "proporcional (0,8 a 1,25)", "acima (1,25 a 2)", "mais que o dobro (> 2)"]
TINTA, SEC = "#191919", "#666666"
BIOMAS = ["Amazônia", "Mata Atlântica", "Caatinga", "Cerrado", "Pampa", "Pantanal"]


def main(c_reg, pasta, saida):
    # Domínios unidos a partir das regiões e simplificados só para o desenho
    dom = gpd.read_file(c_reg).to_crs(ALBERS)
    dom = dom[dom.cd_bm != "7"].dissolve("cd_dm_fito").reset_index()
    bio = dom.dissolve("nm_bm"); dom["geometry"] = dom.geometry.simplify(1500); bio["geometry"] = bio.geometry.simplify(1500)
    T = pd.read_csv(f"{pasta}/representatividade_por_dominio.csv", dtype={"cd_dominio": str}).set_index("cd_dominio")
    R = pd.read_csv(f"{pasta}/representatividade_resumo.csv")
    raz = dom.cd_dm_fito.map(T["razao_todos os anos"])
    dom["cor"] = pd.cut(raz, LIM, labels=COR, right=False).astype(str)
    fig, (a, b) = plt.subplots(1, 2, figsize=(15, 7.6), facecolor="white", gridspec_kw={"width_ratios": [1.25, 1], "wspace": .42})
    dom.plot(ax=a, color=dom.cor, edgecolor="white", linewidth=.5)
    bio.boundary.plot(ax=a, color=SEC, linewidth=.7); a.set_axis_off()
    x0, y0, x1, y1 = dom.total_bounds; a.set_xlim(x0, x1); a.set_ylim(y0, y1)
    a.set_title("Onde faltam e onde sobram hexágonos padronizáveis\n(razão em relação à média do bioma, por domínio natural)",
                loc="left", fontsize=12, color=TINTA)
    a.legend(handles=[Patch(fc=c, ec="#bbbbbb", lw=.5, label=r) for c, r in zip(COR, ROT)], loc="lower left",
             bbox_to_anchor=(-.1, -.12), frameon=False, fontsize=9)
    # Painel B: ponto = observado; barra = de 0 ao percentil 95 do nulo; duas janelas por bioma
    y = 0; marcas, nomes = [], []
    for bi in BIOMAS:
        for jan, rot in (("todos os anos", "todos os anos"), ("a partir de 2000", "desde 2000")):
            l = R[(R.bioma == bi) & (R.nivel == .7) & (R.janela == jan) & (R.universo == "todos")].iloc[0]
            b.plot([0, l.D_nulo_espacial_p95], [y, y], color="#d5d4cf", lw=9, solid_capstyle="butt", zorder=1)
            fora = l.D > l.D_nulo_espacial_p95
            b.plot(l.D, y, "o", ms=9, color="#b2332f" if fora else "white", mec="#b2332f" if fora else SEC, mew=1.8, zorder=3)
            b.text(l.D + .009, y, f"{l.D:.2f}".replace(".", ","), va="center", fontsize=9, color=TINTA)
            marcas.append(y); nomes.append(f"{bi}, {rot}"); y -= 1
        y -= .6
    b.set_yticks(marcas, nomes, fontsize=9.5, color=TINTA); b.set_xlim(0, .33); b.tick_params(length=0, colors=SEC)
    b.tick_params(axis="y", colors=TINTA)
    b.set_xticks([0, .1, .2, .3], ["0", "0,1", "0,2", "0,3"])
    b.set_xlabel("Dissimilaridade D (0 = mesma distribuição do bioma)", color=SEC, fontsize=9.5)
    for s in ("top", "right", "left"): b.spines[s].set_visible(False)
    b.spines["bottom"].set_color("#d5d4cf")
    b.set_title("O desvio é maior que o esperado ao acaso?", loc="left", fontsize=12, color=TINTA)
    b.legend(handles=[Line2D([], [], color="#d5d4cf", lw=9, label="faixa do nulo espacial (até o percentil 95)"),
                      Line2D([], [], marker="o", ls="", ms=9, color="#b2332f", label="fora da faixa"),
                      Line2D([], [], marker="o", ls="", ms=9, mfc="white", mec=SEC, mew=1.8, label="dentro da faixa: inconclusivo")],
             loc="upper center", bbox_to_anchor=(.4, -.09), frameon=False, fontsize=9, ncol=1)
    fig.text(.09, -.1, "Teste exploratório. Flora nativa terrestre, cobertura 0,7; mapa com todos os anos. "
             "Domínios e biomas: IBGE 2025. Linhas escuras: biomas.", fontsize=8.5, color=SEC)
    fig.savefig(saida, dpi=150, bbox_inches="tight")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:4])

# O que pode quebrar / como perceber:
# - Domínio sem linha na tabela por domínio: cor "nan" e erro do matplotlib (camada de regiões e tabela de versões diferentes).
