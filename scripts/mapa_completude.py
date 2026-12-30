"""
mapa_completude.py

Completude do inventário de flora nativa por hexágono de 40.000 ha (D4/D5), a partir dos eventos de coleta
únicos do cenário padrão (filtro `usar`, com a revisão dos pontos massivos e a regra D6-A aplicadas).

Por hexágono:
  n        nº de eventos únicos identificados até espécie, de espécies NATIVAS segundo a FFB
  S_obs    nº de espécies observadas
  f1, f2   nº de espécies com exatamente 1 e 2 eventos
  cobertura  cobertura amostral de Chao & Jost (2012):
             C = 1 - (f1/n) * [ (n-1) f1 / ((n-1) f1 + 2 f2) ]   (com f2 = 0: (n-1)(f1-1)/((n-1)(f1-1)+2))
  chao1    S_obs + f1²/(2 f2)  (corrigido para f2 = 0)
  completude_chao1  S_obs / chao1
Cobertura só é estimada com n >= N_MIN eventos e S_obs >= S_MIN espécies.
Eventos são tratados como unidades de amostra (aproximação: duplicatas não detectadas inflam f1).

Uso:
    python mapa_completude.py <preparado.parquet> <gbif_bruto.parquet> <gbif_species_x_ffb.parquet>
                              <hex_40k_albers.parquet> <BR_Pais_2025.shp> <saida_prefixo>
Saídas: <prefixo>.png e <prefixo>_por_hex.parquet
Requer: duckdb, geopandas, numpy, matplotlib.
"""
import sys
import numpy as np
import duckdb
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

N_MIN = 20                 # abaixo disso, a cobertura não é estimada ("dados insuficientes")
S_MIN = 10                 # abaixo disso também não: amostra concentrada em poucas espécies (ex.: projeto de uma
                           # espécie com muitos eventos) dá cobertura ~1 sem ser inventário de flora (achado de 20/12/2026)
TINTA = "#3d3d3d"
COR_SEM = "#e6e6e6"        # sem nenhum evento
COR_INSUF = "#c9c9c9"      # 1 a N_MIN-1 eventos
AZUIS = ["#b6d5f8", "#6aabf1", "#257de0", "#1b64be", "#0e3d7e"]


def main(prep, bruto, mapa_ffb, caminho_grade, caminho_brasil, prefixo):
    con = duckdb.connect(); con.execute("SET threads=2; SET memory_limit='3GB'")
    # 1. Eventos de espécies nativas: junta o nome publicado (do bruto) para casar com a tabela GBIF × FFB
    t = con.execute(f"""
        WITH ev AS (
            SELECT p.hex_id, p.species,
                   array_to_string(list_slice(string_split(regexp_replace(trim(b.verbatimScientificName), ' [x×] ', ' ', 'g'), ' '), 1, 2), ' ') AS verbatim_binomio
            FROM '{prep}' p JOIN (SELECT gbifID, verbatimScientificName FROM '{bruto}') b USING (gbifID)
            WHERE p.usar AND p.primeiro_do_evento AND NOT p.f_acima_especie AND p.species IS NOT NULL),
        nat AS (
            SELECT ev.hex_id, m.nome_aceito_ffb AS sp
            FROM ev JOIN '{mapa_ffb}' m
              ON ev.species = m.species AND ev.verbatim_binomio IS NOT DISTINCT FROM m.verbatim_binomio
            WHERE m.origem = 'nativa'),
        fs AS (SELECT hex_id, sp, count(*) AS f FROM nat GROUP BY 1, 2)
        SELECT hex_id, sum(f) AS n, count(*) AS S_obs,
               sum((f = 1)::int) AS f1, sum((f = 2)::int) AS f2
        FROM fs GROUP BY 1""").df()

    n, f1, f2, S = (t[c].astype(float).values for c in ("n", "f1", "f2", "S_obs"))
    with np.errstate(divide="ignore", invalid="ignore"):
        termo = np.where(f2 > 0, (n - 1) * f1 / ((n - 1) * f1 + 2 * f2),
                         (n - 1) * (f1 - 1) / ((n - 1) * (f1 - 1) + 2))
        cob = 1 - (f1 / n) * np.nan_to_num(termo, nan=0.0)
        chao1 = S + np.where(f2 > 0, f1 ** 2 / (2 * f2), f1 * (f1 - 1) / 2)
    apto = (n >= N_MIN) & (S >= S_MIN)
    t["cobertura"] = np.where(apto, np.clip(cob, 0, 1), np.nan)
    t["chao1"] = chao1
    t["completude_chao1"] = np.where(apto, S / chao1, np.nan)

    grade = gpd.read_parquet(caminho_grade)
    grade = grade[grade.frac_brasil > 0].merge(t, on="hex_id", how="left")
    grade["n"] = grade.n.fillna(0)
    grade.drop(columns="geometry").to_parquet(f"{prefixo}_por_hex.parquet")
    brasil = gpd.read_file(caminho_brasil).to_crs(grade.crs)

    # 2. Mapa: (a) eventos de nativas; (b) cobertura amostral
    fig, eixos = plt.subplots(1, 2, figsize=(13, 6.6), dpi=150)
    # (a)
    lim_n = [1, 20, 100, 1000, 10000, 10**9]
    rot_n = ["1–19", "20–99", "100–999", "1.000–9.999", "≥ 10.000"]
    ax = eixos[0]; zero = grade.n == 0
    grade[zero].plot(ax=ax, color=COR_SEM, linewidth=0)
    grade[~zero].plot(ax=ax, column="n", cmap=ListedColormap(AZUIS), norm=BoundaryNorm(lim_n, 5), linewidth=0)
    leg_a = [Patch(facecolor=COR_SEM, label="0")] + [Patch(facecolor=c, label=l) for c, l in zip(AZUIS, rot_n)]
    ax.legend(handles=leg_a, title="Eventos de espécies nativas", loc="lower left", frameon=False, fontsize=8, title_fontsize=8)
    ax.set_title(f"Esforço: {int(grade.n.sum()):,} eventos em {int((~zero).sum()):,} hexágonos".replace(",", "."),
                 fontsize=10, color=TINTA, loc="left")
    # (b)
    lim_c = [0, 0.5, 0.7, 0.8, 0.9, 1.0001]
    rot_c = ["< 0,5", "0,5–0,7", "0,7–0,8", "0,8–0,9", "≥ 0,9"]
    ax = eixos[1]
    sem = grade.n == 0; est = grade.cobertura.notna(); insuf = (grade.n > 0) & ~est
    grade[sem].plot(ax=ax, color=COR_SEM, linewidth=0)
    grade[insuf].plot(ax=ax, color=COR_INSUF, linewidth=0)
    grade[est].plot(ax=ax, column="cobertura", cmap=ListedColormap(AZUIS), norm=BoundaryNorm(lim_c, 5), linewidth=0)
    leg_b = ([Patch(facecolor=COR_SEM, label="sem eventos"), Patch(facecolor=COR_INSUF, label=f"< {N_MIN} eventos ou < {S_MIN} espécies")]
             + [Patch(facecolor=c, label=l) for c, l in zip(AZUIS, rot_c)])
    ax.legend(handles=leg_b, title="Cobertura amostral", loc="lower left", frameon=False, fontsize=8, title_fontsize=8)
    n08 = int((grade.cobertura >= 0.8).sum())
    pct = f"{100*n08/len(grade):.1f}".replace(".", ",")
    ax.set_title(f"Completude: {n08:,}".replace(",", ".") + f" hexágonos com cobertura ≥ 0,8 ({pct}% do país)",
                 fontsize=10, color=TINTA, loc="left")
    for ax in eixos:
        brasil.boundary.plot(ax=ax, color=TINTA, linewidth=0.3)
        ax.set_axis_off()
        ax.set_xlim(brasil.total_bounds[[0, 2]] + [-50_000, 50_000])
        ax.set_ylim(brasil.total_bounds[[1, 3]] + [-50_000, 50_000])
    fig.suptitle("Flora nativa do Brasil no GBIF: onde o inventário é razoavelmente completo", x=0.01, ha="left",
                 fontsize=12, color=TINTA)
    fig.text(0.01, 0.01, "Fonte: GBIF.org (2026) GBIF Occurrence Download https://doi.org/10.15468/dl.4qrtve; nomes e origem: "
             "Flora e Funga do Brasil. Eventos de coleta únicos, cenário padrão (D4–D6, pontos massivos revisados). "
             "Cobertura: Chao & Jost (2012). Grade hexagonal de 40.000 ha; limite IBGE 2025.", fontsize=6.5, color=TINTA)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.05, wspace=0.02)
    fig.savefig(f"{prefixo}.png")

    # 3. Resumo
    g = grade
    print("hexágonos:", len(g), "| com eventos:", int((g.n > 0).sum()), "| com cobertura estimada:", int(g.cobertura.notna().sum()))
    for lim in (0.5, 0.7, 0.8, 0.9):
        print(f"cobertura >= {lim}: {int((g.cobertura >= lim).sum())}")
    print("eventos de nativas:", int(g.n.sum()))


if __name__ == "__main__":
    main(*sys.argv[1:7])

# O que pode quebrar / como perceber:
# - Se a tabela GBIF × FFB foi gerada de outro download, a junção por (species, verbatim_binomio) perde eventos:
#   compare o total de eventos de nativas com o do resumo da reconciliação.
# - Cobertura alta com poucos eventos é instável; por isso N_MIN. Duplicatas não detectadas (grafias de coletor)
#   aumentam f1 e subestimam a cobertura.
# - Hexágonos costeiros e de fronteira têm menos área terrestre: cobertura comparável, riqueza não.
