"""
mapa_riqueza_sem_com_filtros.py

Riqueza OBSERVADA de flora nativa terrestre por hexágono, sem e com os filtros de qualidade (D4-D9), para mostrar ao GT
o erro de usar as ocorrências cruas: pontos de sede municipal, herbário e coordenada atribuída pelo município viram
falsos centros de diversidade.

Universo taxonômico igual nos dois mapas: espécies nativas (FFB), grupos terrestres (sem algas, D9), nome aceito na FFB.
  - Sem filtros: todos os registros com coordenada das duas fontes, sem filtro de localização e sem deduplicação.
  - Com filtros: a base integrada (eventos em análise).
A riqueza observada depende do esforço: o mapa com filtros NÃO é um mapa de riqueza verdadeira; serve aqui como contraste.

Uso:
    python mapa_riqueza_sem_com_filtros.py <gbif_preparado.parquet> <gbif_bruto.parquet> <gbif_species_x_ffb.parquet>
           <specieslink_preparado.parquet> <ocorrencias_flora_integrada.parquet> <ffb_nomes_aceitos.csv>
           <hex_40k_albers.parquet> <BR_Pais_2025.shp> <BR_Municipios_2025.shp> <saida_prefixo>
Saídas: <prefixo>.png, <prefixo>_por_hex.parquet, <prefixo>_falsos_centros.csv
Requer: duckdb, geopandas, pandas, matplotlib.
"""
import sys
import pandas as pd
import duckdb
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

TINTA = "#3d3d3d"; COR_SEM = "#e6e6e6"
AZUIS = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]
VERMELHOS = ["#f8b4a8", "#f2846f", "#e5553c", "#c4361f", "#8f2412"]
# Riqueza: 10 classes, azuis para valores baixos e tons quentes para valores altos (pedido do Mario, 24/12/2026)
BICOLOR = ["#0e3d7e", "#1b64be", "#257de0", "#519ced", "#a9cff8",
           "#fdd49e", "#fdae61", "#f46d43", "#d73027", "#a50026"]
LIM_S = [1, 6, 11, 26, 51, 101, 201, 401, 801, 1601, 10**6]
ROT_S = ["1–5", "6–10", "11–25", "26–50", "51–100", "101–200", "201–400", "401–800", "801–1.600", "> 1.600"]
LIM_D = [1, 11, 101, 501, 1001, 10**6]; ROT_D = ["1–10", "11–100", "101–500", "501–1.000", "> 1.000"]
GRUPOS_TERRESTRES = ["Angiospermas", "Gimnospermas", "Samambaias e Licófitas", "Briófitas"]
FONTE = ("Fontes: GBIF.org (2026) https://doi.org/10.15468/dl.4qrtve; rede speciesLink (CRIA), consultada em 22–24/12/2026; "
         "nomes e origem: Flora e Funga do Brasil. Espécies nativas de plantas terrestres. Riqueza observada, sem correção de esforço. "
         "Grade de 40.000 ha; limite IBGE 2025.")


def fmt(x):
    return f"{int(x):,}".replace(",", ".")


def main(gprep, gbruto, gmapa, slprep, base, ffb, caminho_grade, caminho_brasil, caminho_mun, prefixo):
    con = duckdb.connect(); con.execute("SET threads=2; SET memory_limit='3GB'")
    a = pd.read_csv(ffb, dtype=str, usecols=["nome_cientifico", "rank", "grupo_ffb"])
    a = a[(a["rank"] == "ESPECIE") & a.grupo_ffb.isin(GRUPOS_TERRESTRES)].copy()
    a["bin"] = a.nome_cientifico.str.split().str[:2].str.join(" ")
    con.register("terr", a.drop_duplicates("bin")[["bin"]])
    con.execute(f"CREATE TABLE hbr AS SELECT hex_id FROM '{caminho_grade}' WHERE frac_brasil > 0")

    # Sem filtros: GBIF (nome FFB pela mesma junção da integração) + speciesLink, todos os registros com coordenada
    con.execute(f"""CREATE TABLE cru AS
        WITH gb AS (
            SELECT p.hex_id, p.species, p.f_acima_especie,
                   array_to_string(list_slice(string_split(regexp_replace(trim(b.verbatimScientificName), ' [x×] ', ' ', 'g'), ' '), 1, 2), ' ') vb
            FROM '{gprep}' p JOIN (SELECT gbifID, verbatimScientificName FROM '{gbruto}') b USING (gbifID)
            WHERE p.lat IS NOT NULL)
        SELECT gb.hex_id, m.nome_aceito_ffb sp FROM gb JOIN '{gmapa}' m ON gb.species = m.species AND gb.vb IS NOT DISTINCT FROM m.verbatim_binomio
        WHERE NOT gb.f_acima_especie AND m.origem = 'nativa'
        UNION ALL
        SELECT hex_id, nome_aceito_ffb FROM '{slprep}' WHERE lat IS NOT NULL AND origem = 'nativa' AND coalesce(specificEpithet, '') <> ''""")
    s_cru = con.execute("""SELECT hex_id, count(DISTINCT sp) S_sem_filtro, count(*) registros_sem_filtro FROM cru
                           WHERE sp IN (SELECT bin FROM terr) AND hex_id IN (SELECT hex_id FROM hbr) GROUP BY 1""").df()
    s_fil = con.execute(f"""SELECT hex_id, count(DISTINCT nome_aceito_ffb) S_com_filtro, count(*) eventos_com_filtro FROM '{base}'
                            WHERE em_analise AND origem = 'nativa' AND nome_aceito_ffb IN (SELECT bin FROM terr) GROUP BY 1""").df()

    grade = gpd.read_parquet(caminho_grade); grade = grade[grade.frac_brasil > 0]
    g = grade.merge(s_cru, on="hex_id", how="left").merge(s_fil, on="hex_id", how="left")
    for c in ["S_sem_filtro", "registros_sem_filtro", "S_com_filtro", "eventos_com_filtro"]:
        g[c] = g[c].fillna(0)
    # Espécies "a mais" sem filtros: presentes no hexágono só nos dados crus
    g["S_a_mais"] = (g.S_sem_filtro - g.S_com_filtro).clip(lower=0)
    # Município do centroide, para nomear os falsos centros
    mun = gpd.read_file(caminho_mun)[["NM_MUN", "SIGLA_UF", "geometry"]].to_crs(g.crs)
    cent = g[["hex_id", "geometry"]].copy(); cent["geometry"] = cent.geometry.centroid
    # município mais próximo do centroide (centroides no mar ou fora do país, em hexágonos de borda, também recebem nome)
    cent = gpd.sjoin_nearest(cent, mun, how="left").drop_duplicates("hex_id")[["hex_id", "NM_MUN", "SIGLA_UF"]]
    g = g.merge(cent, on="hex_id", how="left")
    g.drop(columns="geometry").to_parquet(f"{prefixo}_por_hex.parquet")
    top = g.sort_values("S_a_mais", ascending=False).head(20)[
        ["hex_id", "NM_MUN", "SIGLA_UF", "S_sem_filtro", "S_com_filtro", "S_a_mais", "registros_sem_filtro", "eventos_com_filtro"]]
    top.to_csv(f"{prefixo}_falsos_centros.csv", index=False)
    brasil = gpd.read_file(caminho_brasil).to_crs(g.crs)

    fig, eixos = plt.subplots(1, 3, figsize=(17, 7.4), dpi=150)
    paineis = [("S_sem_filtro", BICOLOR, LIM_S, ROT_S, "Sem filtros: dados crus das duas fontes", "Espécies nativas por hexágono"),
               ("S_com_filtro", BICOLOR, LIM_S, ROT_S, "Com filtros: base integrada", "Espécies nativas por hexágono"),
               ("S_a_mais", VERMELHOS, LIM_D, ROT_D, "Espécies que só aparecem sem os filtros", "Espécies a mais por hexágono")]
    for ax, (col, rampa, lim, rot, tit, tleg) in zip(eixos, paineis):
        zero = g[col] == 0
        g[zero].plot(ax=ax, color=COR_SEM, linewidth=0)
        g[~zero].plot(ax=ax, column=col, cmap=ListedColormap(rampa), norm=BoundaryNorm(lim, len(rampa)), linewidth=0)
        brasil.boundary.plot(ax=ax, color=TINTA, linewidth=0.3); ax.set_axis_off()
        ax.set_xlim(brasil.total_bounds[[0, 2]] + [-50_000, 50_000]); ax.set_ylim(brasil.total_bounds[[1, 3]] + [-50_000, 50_000])
        n_mil = int((g[col] > 1000).sum())
        sub = f"{fmt(n_mil)} hexágonos com mais de 1.000 espécies" if col != "S_a_mais" else \
              f"{fmt((g[col] > 100).sum())} hexágonos com mais de 100 espécies a mais"
        ax.set_title(f"{tit}\n{sub}", fontsize=10, color=TINTA, loc="left")
        ax.legend(handles=[Patch(facecolor=COR_SEM, label="0")] + [Patch(facecolor=c, label=l) for c, l in zip(rampa, rot)],
                  title=tleg, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=4 if len(rampa) > 5 else 3,
                  frameon=False, fontsize=8, title_fontsize=8)
    # Falsos centros: círculos (área proporcional às espécies a mais) nos hexágonos com mais de 1.000 espécies a mais
    fc = g[g.S_a_mais > 1000].copy(); fc["geometry"] = fc.geometry.centroid
    eixos[2].scatter(fc.geometry.x, fc.geometry.y, s=fc.S_a_mais / 25, facecolors="none", edgecolors=TINTA, linewidths=0.7, zorder=5)
    # Rótulos: os maiores, pulando os que ficam a menos de 400 km de um já rotulado
    rotulados = []
    for _, r in fc.sort_values("S_a_mais", ascending=False).iterrows():
        p0 = r.geometry
        if any(p0.distance(q) < 400_000 for q in rotulados):
            continue
        rotulados.append(p0)
        eixos[2].annotate(f"{r.NM_MUN} ({r.SIGLA_UF})", (p0.x, p0.y), xytext=(10, 6), textcoords="offset points",
                          fontsize=7, color=TINTA, zorder=6)
        if len(rotulados) == 6:
            break
    eixos[2].scatter([], [], s=2000 / 25, facecolors="none", edgecolors=TINTA, linewidths=0.7,
                     label=f"> 1.000 espécies a mais ({fmt(len(fc))} hexágonos)")
    eixos[2].add_artist(eixos[2].get_legend())
    eixos[2].legend(loc="lower left", frameon=False, fontsize=8)
    fig.suptitle("Riqueza observada de flora nativa terrestre: o que os dados crus mostram e o que sobra depois dos filtros",
                 x=0.01, ha="left", fontsize=12, color=TINTA)
    fig.text(0.01, 0.01, FONTE, fontsize=6.5, color=TINTA, wrap=True)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.19, wspace=0.03)
    fig.savefig(f"{prefixo}.png"); plt.close(fig)
    pd.set_option("display.width", 200)
    print(top.to_string(index=False))
    print({"hex_S_gt_1000_sem": int((g.S_sem_filtro > 1000).sum()), "hex_S_gt_1000_com": int((g.S_com_filtro > 1000).sum()),
           "hex_a_mais_gt_100": int((g.S_a_mais > 100).sum()), "hex_com_dados_sem": int((g.S_sem_filtro > 0).sum()),
           "hex_com_dados_com": int((g.S_com_filtro > 0).sum())})


if __name__ == "__main__":
    if len(sys.argv) != 11:
        sys.exit(__doc__)
    main(*sys.argv[1:11])

# O que pode quebrar / como perceber:
# - "Espécies a mais" = S sem filtros - S com filtros, limitado a zero; não identifica QUAIS espécies (para isso, comparar listas).
# - Em hexágono com sede municipal, as espécies a mais vêm de todo o município (ou de todo o herbário), não do hexágono.
# - O município do rótulo é o mais próximo do centroide do hexágono; perto de divisas pode não ser o da sede responsável.
