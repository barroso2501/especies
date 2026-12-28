"""
mapa_mudancas_biomas.py
Mapa em dois painéis: (A) áreas que trocaram de bioma entre o IBGE 2019 e o 2025; (B) hexágonos cujo bioma dominante
saiu errado na D10 de 24/12/2026 por causa do erro de cálculo corrigido em 28/12/2026.
Uso: python mapa_mudancas_biomas.py <hex_40k_albers.parquet> <regioes_v2025.shp> <hex_biomas_2019_2025.parquet>
     <manchas_que_mudaram.gpkg> <saida.png>
Requer: geopandas, shapely 2, matplotlib, pandas.
"""
import sys
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

BIOMAS = ["Amazônia", "Caatinga", "Cerrado", "Mata Atlântica", "Pampa", "Pantanal"]
AZUL, LARANJA, CINZA, LINHA, TINTA = "#2a78d6", "#eb6834", "#f0efec", "#898781", "#0b0b0b"




def main(c_grade, c_reg, c_hex, c_manchas, saida):
    # Camadas de base, já na projeção de área igual da grade
    grade = gpd.read_parquet(c_grade); grade = grade[grade.frac_brasil > 0][["hex_id", "geometry"]]
    reg = gpd.read_file(c_reg).to_crs(grade.crs)
    bio = reg[reg.nm_bm.isin(BIOMAS)].dissolve("nm_bm").reset_index().rename(columns={"nm_bm": "bioma"})[["bioma", "geometry"]]
    fundo = bio.copy(); fundo["geometry"] = fundo.geometry.simplify(2000)
    h = pd.read_parquet(c_hex).set_index("hex_id"); manchas = gpd.read_file(c_manchas).to_crs(grade.crs)
    # Os hexágonos errados são medidos na camada de 2019, a mesma da D10: reaplica as frações de 2019 já calculadas
    cols = {f"frac_{k}_2019": v for k, v in zip(["amazonia", "caatinga", "cerrado", "mata_atlantica", "pampa", "pantanal"], BIOMAS)}
    antigo = (h[list(cols)] > 0).rename(columns=cols).idxmax(axis=1).where(h.bioma_2019.notna())
    errados = grade[grade.hex_id.isin(h.index[antigo.notna() & (antigo != h.bioma_2019)])]
    print("hexágonos com dominante errado na D10:", len(errados))

    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6.6), facecolor="#fcfcfb")
    for ax in (a, b):
        fundo.plot(ax=ax, color=CINZA, edgecolor=LINHA, linewidth=0.6); ax.set_axis_off()
    # Painel A: aproxima da região onde o limite mudou
    for (de, cor) in (("Mata Atlântica", LARANJA), ("Cerrado", AZUL)):
        manchas[manchas.bioma_2019 == de].plot(ax=a, color=cor)
    x0, y0, x1, y1 = manchas.total_bounds; m = 90_000
    a.set_xlim(x0 - m, x1 + m); a.set_ylim(y0 - m, y1 + m)
    # Cidades de referência (coordenadas aproximadas, em graus)
    cid = gpd.GeoDataFrame({"n": ["Belo Horizonte", "Ribeirão Preto", "Uberaba", "São José do Rio Preto"]},
                           geometry=gpd.points_from_xy([-43.94, -47.81, -47.93, -49.38], [-19.92, -21.18, -19.75, -20.81]),
                           crs=4674).to_crs(grade.crs)
    cid.plot(ax=a, color=TINTA, markersize=14, zorder=5)
    for n, p in zip(cid.n, cid.geometry):
        a.annotate(n, (p.x, p.y), xytext=(-5, -13) if "Rio Preto" in n else (5, 5), ha="right" if "Rio Preto" in n else "left",
                   textcoords="offset points", fontsize=9, color=TINTA,
                   bbox=dict(fc="#fcfcfb", ec="none", alpha=.75, pad=1))
    km = manchas.groupby("bioma_2019").area_km2.sum()
    def f(v): return f"{v:,.0f}".replace(",", ".")
    a.legend(handles=[Patch(color=LARANJA, label=f"Mata Atlântica → Cerrado: {f(km['Mata Atlântica'])} km²"),
                      Patch(color=AZUL, label=f"Cerrado → Mata Atlântica: {f(km['Cerrado'])} km²")],
             loc="upper center", bbox_to_anchor=(.5, 0), frameon=False, fontsize=10)
    a.set_title("O que o IBGE mudou de 2019 para 2025", loc="left", fontsize=12, color=TINTA)
    # Painel B: país inteiro
    errados.plot(ax=b, color=LARANJA)
    b.set_xlim(fundo.total_bounds[0], fundo.total_bounds[2]); 
    b.set_title(f"Erro na D10: cerca de {round(len(errados), -1)} hexágonos com bioma dominante errado", loc="left", fontsize=12, color=TINTA)
    fig.text(.01, .01, "Fontes: IBGE, Biomas 1:250.000 (2019; 2025, pelo vetor de Domínios e Regiões Naturais). Manchas ≥ 1 km². "
             "Linhas cinza: biomas 2025.", fontsize=8, color="#52514e")
    fig.savefig(saida, dpi=160, bbox_inches="tight")


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(*sys.argv[1:6])

# O que pode quebrar / como perceber:
# - Tabela por hexágono gerada com outra grade: os hexágonos do painel B somem ou caem fora do país.
