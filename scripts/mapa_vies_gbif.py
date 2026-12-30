"""
mapa_vies_gbif.py

Primeiro mapa de viés (D4): eventos de coleta únicos por hexágono de 40.000 ha (D5), em três painéis:
todos os registros usados, só espécimes e só observações. Também grava a tabela por hexágono.

Uso:
    python mapa_vies_gbif.py <preparado.parquet> <hex_40k_albers.parquet> <BR_Pais_2025.shp> <saida_prefixo>
Saídas: <prefixo>.png (mapa) e <prefixo>_por_hex.parquet (contagens por hexágono e tipo de evidência)
Requer: duckdb, geopandas, matplotlib.
"""
import sys
import duckdb
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

# Classes de contagem (escala logarítmica) e rampa sequencial azul (passos 150, 300, 450, 550, 700)
LIMITES = [1, 2, 11, 101, 1001, 10**9]
ROTULOS = ["1", "2–10", "11–100", "101–1.000", "> 1.000"]
CORES = ["#b6d5f8", "#6aabf1", "#257de0", "#1b64be", "#0e3d7e"]
COR_ZERO = "#e6e6e6"     # célula sem registro (cinza neutro, fora da rampa)
TINTA = "#3d3d3d"        # texto


def main(caminho_prep, caminho_grade, caminho_brasil, prefixo):
    con = duckdb.connect(); con.execute("SET threads=2")
    # Eventos únicos (primeiro registro de cada evento) entre os registros do cenário padrão
    t = con.execute(f"""
        SELECT hex_id,
               count(*) AS eventos,
               count(*) FILTER (WHERE tipo_evidencia = 'especime')   AS eventos_especime,
               count(*) FILTER (WHERE tipo_evidencia = 'observacao') AS eventos_observacao,
               count(*) FILTER (WHERE inat)                          AS eventos_inat
        FROM '{caminho_prep}' WHERE usar AND primeiro_do_evento GROUP BY 1""").df()
    grade = gpd.read_parquet(caminho_grade)
    grade = grade[grade.frac_brasil > 0].merge(t, on="hex_id", how="left").fillna(
        {"eventos": 0, "eventos_especime": 0, "eventos_observacao": 0, "eventos_inat": 0})
    grade.drop(columns="geometry").to_parquet(f"{prefixo}_por_hex.parquet")
    brasil = gpd.read_file(caminho_brasil).to_crs(grade.crs)

    cmap = ListedColormap(CORES); norm = BoundaryNorm(LIMITES, cmap.N)
    paineis = [("eventos", "Todos"), ("eventos_especime", "Espécimes"), ("eventos_observacao", "Observações")]
    fig, eixos = plt.subplots(1, 3, figsize=(16, 6.4), dpi=150)
    for ax, (col, titulo) in zip(eixos, paineis):
        zero = grade[col] == 0
        grade[zero].plot(ax=ax, color=COR_ZERO, linewidth=0)
        grade[~zero].plot(ax=ax, column=col, cmap=cmap, norm=norm, linewidth=0)
        brasil.boundary.plot(ax=ax, color=TINTA, linewidth=0.3)
        n_hex = int((~zero).sum()); total = int(grade[col].sum())
        ax.set_title(f"{titulo}\n{total:,} eventos · {n_hex:,} de {len(grade):,} hexágonos com registro".replace(",", "."),
                     fontsize=10, color=TINTA, loc="left")
        ax.set_axis_off()
        ax.set_xlim(brasil.total_bounds[[0, 2]] + [-50_000, 50_000])
        ax.set_ylim(brasil.total_bounds[[1, 3]] + [-50_000, 50_000])
    legenda = [Patch(facecolor=COR_ZERO, label="0")] + [Patch(facecolor=c, label=l) for c, l in zip(CORES, ROTULOS)]
    fig.legend(handles=legenda, title="Eventos de coleta únicos por hexágono (40.000 ha)", loc="lower center",
               ncol=6, frameon=False, fontsize=9, title_fontsize=9)
    fig.suptitle("Flora do Brasil no GBIF: onde estão os registros", x=0.01, ha="left", fontsize=12, color=TINTA)
    fig.text(0.01, 0.005, "Fonte: GBIF.org (2026) GBIF Occurrence Download https://doi.org/10.15468/dl.4qrtve. "
             "Cenário padrão da D4; pontos massivos ainda incluídos. Grade e limite: IBGE 2025.",
             fontsize=7, color=TINTA)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.12, wspace=0.02)
    fig.savefig(f"{prefixo}.png")


if __name__ == "__main__":
    main(*sys.argv[1:5])

# O que pode quebrar / como perceber:
# - Hexágonos sem nenhum registro aparecem em cinza; se o mapa vier todo cinza, a junção por hex_id falhou
#   (grade e registros gerados com parâmetros diferentes).
# - A legenda usa classes fixas: com outro recorte (ex.: um só bioma), as classes podem ficar desbalanceadas.
