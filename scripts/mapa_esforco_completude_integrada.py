"""
mapa_esforco_completude_integrada.py

Mapas de esforço e de completude a partir da base integrada GBIF + speciesLink (D8, D9), por hexágono de 40.000 ha (D5).
Substitui, para a base integrada, os mapas feitos só com o GBIF (mapa_vies_gbif.py e mapa_completude.py).

Universo: eventos de coleta únicos com em_analise = TRUE (plantas terrestres; algas fora, D9).
  - Esforço: todos esses eventos (inclui exóticas e identificações só até gênero), separados por tipo de evidência.
  - Completude: só eventos de espécies NATIVAS (FFB) identificadas até espécie.
Por hexágono (completude):
  n, S_obs, f1, f2; cobertura amostral de Chao & Jost (2012):
    C = 1 - (f1/n) * [ (n-1) f1 / ((n-1) f1 + 2 f2) ]   (com f2 = 0: (n-1)(f1-1)/((n-1)(f1-1)+2))
  Estimada só com n >= N_MIN e S_obs >= S_MIN (mesmos limiares de mapa_completude.py).
  A mesma conta só com o GBIF dá a coluna cobertura_gbif, para mostrar o que o speciesLink mudou.

Uso:
    python mapa_esforco_completude_integrada.py <ocorrencias_flora_integrada.parquet> <hex_40k_albers.parquet>
           <BR_Pais_2025.shp> <saida_prefixo>
Saídas: <prefixo>_esforco.png, <prefixo>_completude.png, <prefixo>_por_hex.parquet, <prefixo>_resumo.json
Requer: duckdb, geopandas, numpy, pandas, matplotlib.
"""
import sys
import json
import numpy as np
import pandas as pd
import duckdb
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

N_MIN = 20
S_MIN = 10
COB_BOA = 0.8
TINTA = "#3d3d3d"
COR_SEM = "#e6e6e6"        # sem nenhum evento
COR_INSUF = "#c9c9c9"      # eventos abaixo dos limiares
# Rampa sequencial azul (passos 250, 350, 450, 550, 700): o passo mais claro ainda se distingue do fundo branco
AZUIS = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]
# Mudança trazida pelo speciesLink: cores categóricas na ordem fixa (azul, laranja, verde-água)
CAT = ["#257de0", "#f47230", "#00b894"]
FONTE = ("Fontes: GBIF.org (2026) GBIF Occurrence Download https://doi.org/10.15468/dl.4qrtve; rede speciesLink (CRIA), "
         "specieslink.net, consultada em 22–24/12/2026; nomes e origem: Flora e Funga do Brasil. Eventos de coleta únicos "
         "(D4–D9: pontos massivos revisados, duplicatas entre fontes retiradas, algas fora). Grade de 40.000 ha; limite IBGE 2025.")


def cobertura(t):
    """Cobertura de Chao & Jost (2012) por linha de uma tabela com n, f1, f2, S_obs; NaN abaixo dos limiares."""
    n, f1, f2, S = (t[c].astype(float).values for c in ("n", "f1", "f2", "S_obs"))
    with np.errstate(divide="ignore", invalid="ignore"):
        termo = np.where(f2 > 0, (n - 1) * f1 / ((n - 1) * f1 + 2 * f2),
                         (n - 1) * (f1 - 1) / ((n - 1) * (f1 - 1) + 2))
        cob = 1 - (f1 / n) * np.nan_to_num(termo, nan=0.0)
    return np.where((n >= N_MIN) & (S >= S_MIN), np.clip(cob, 0, 1), np.nan)


def tabela_completude(con, filtro_fonte):
    """n, S_obs, f1, f2 por hexágono, só nativas em análise identificadas até espécie."""
    return con.execute(f"""
        WITH fs AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM i
                    WHERE em_analise AND origem = 'nativa' AND nome_aceito_ffb IS NOT NULL {filtro_fonte}
                    GROUP BY 1, 2)
        SELECT hex_id, sum(f) n, count(*) S_obs, sum((f = 1)::int) f1, sum((f = 2)::int) f2 FROM fs GROUP BY 1""").df()


def moldura(ax, brasil):
    brasil.boundary.plot(ax=ax, color=TINTA, linewidth=0.3)
    ax.set_axis_off()
    ax.set_xlim(brasil.total_bounds[[0, 2]] + [-50_000, 50_000])
    ax.set_ylim(brasil.total_bounds[[1, 3]] + [-50_000, 50_000])


def fmt(x):
    return f"{int(x):,}".replace(",", ".")


def main(caminho_base, caminho_grade, caminho_brasil, prefixo):
    con = duckdb.connect(); con.execute("SET threads=2; SET memory_limit='3GB'")
    con.execute(f"CREATE VIEW i AS SELECT * FROM '{caminho_base}' WHERE hex_id IS NOT NULL")

    # 1. Esforço por hexágono: eventos em análise, por tipo de evidência e por fonte
    esf = con.execute("""
        SELECT hex_id, count(*) eventos,
               count(*) FILTER (WHERE tipo_evidencia = 'especime') eventos_especime,
               count(*) FILTER (WHERE tipo_evidencia <> 'especime') eventos_obs_outros,
               count(*) FILTER (WHERE fonte = 'GBIF') eventos_gbif,
               count(*) FILTER (WHERE fonte = 'speciesLink') eventos_specieslink
        FROM i WHERE em_analise GROUP BY 1""").df()

    # 2. Completude: base integrada e só GBIF
    comp = tabela_completude(con, "")
    comp["cobertura"] = cobertura(comp)
    cg = tabela_completude(con, "AND fonte = 'GBIF'").rename(columns={"n": "n_gbif", "S_obs": "S_gbif", "f1": "f1_gbif", "f2": "f2_gbif"})
    cg["cobertura_gbif"] = cobertura(cg.rename(columns={"n_gbif": "n", "S_gbif": "S_obs", "f1_gbif": "f1", "f2_gbif": "f2"}))

    grade = gpd.read_parquet(caminho_grade)
    grade = grade[grade.frac_brasil > 0].merge(esf, on="hex_id", how="left").merge(comp, on="hex_id", how="left") \
        .merge(cg, on="hex_id", how="left")
    for c in ["eventos", "eventos_especime", "eventos_obs_outros", "eventos_gbif", "eventos_specieslink", "n", "n_gbif"]:
        grade[c] = grade[c].fillna(0)

    # 3. O que o speciesLink mudou (categorias exclusivas, da mais forte para a mais fraca)
    antes_sem = grade.n_gbif == 0
    antes_est = grade.cobertura_gbif.notna()
    agora_est = grade.cobertura.notna()
    mud = np.full(len(grade), "", dtype=object)
    mud[(antes_sem & (grade.n > 0)).values] = "passa a ter dados"
    mud[((mud == "") & ~antes_est & agora_est).values] = "cobertura passa a ser estimável"
    mud[((mud == "") & antes_est & (grade.cobertura_gbif < COB_BOA) & (grade.cobertura >= COB_BOA)).values] = \
        f"cobertura passa a ≥ {COB_BOA:.1f}".replace(".", ",")
    grade["mudanca_specieslink"] = mud
    grade.drop(columns="geometry").to_parquet(f"{prefixo}_por_hex.parquet")
    brasil = gpd.read_file(caminho_brasil).to_crs(grade.crs)

    # 4. Figura de esforço: todos, espécimes, observações e outros
    lim_e = [1, 2, 11, 101, 1001, 10**9]
    rot_e = ["1", "2–10", "11–100", "101–1.000", "> 1.000"]
    cmap, norm = ListedColormap(AZUIS), BoundaryNorm(lim_e, 5)
    paineis = [("eventos", "Todos os eventos"), ("eventos_especime", "Espécimes de herbário"),
               ("eventos_obs_outros", "Observações, inventários e não especificados")]
    fig, eixos = plt.subplots(1, 3, figsize=(16, 6.6), dpi=150)
    for ax, (col, titulo) in zip(eixos, paineis):
        zero = grade[col] == 0
        grade[zero].plot(ax=ax, color=COR_SEM, linewidth=0)
        grade[~zero].plot(ax=ax, column=col, cmap=cmap, norm=norm, linewidth=0)
        moldura(ax, brasil)
        ax.set_title(f"{titulo}\n{fmt(grade[col].sum())} eventos · {fmt((~zero).sum())} de {fmt(len(grade))} hexágonos",
                     fontsize=10, color=TINTA, loc="left")
    leg = [Patch(facecolor=COR_SEM, label="0")] + [Patch(facecolor=c, label=l) for c, l in zip(AZUIS, rot_e)]
    fig.legend(handles=leg, title="Eventos de coleta únicos por hexágono (40.000 ha)", loc="lower center", ncol=6,
               frameon=False, fontsize=9, title_fontsize=9, bbox_to_anchor=(0.5, 0.045))
    fig.suptitle("Flora terrestre do Brasil, GBIF + speciesLink: onde estão as ocorrências", x=0.01, ha="left",
                 fontsize=12, color=TINTA)
    fig.text(0.01, 0.008, FONTE, fontsize=6.5, color=TINTA, wrap=True)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.14, wspace=0.02)
    fig.savefig(f"{prefixo}_esforco.png")
    plt.close(fig)

    # 5. Figura de completude: (a) eventos de nativas, (b) cobertura, (c) o que o speciesLink mudou
    fig, eixos = plt.subplots(1, 3, figsize=(17, 7.6), dpi=150)
    lim_n = [1, 20, 100, 1000, 10000, 10**9]
    rot_n = ["1–19", "20–99", "100–999", "1.000–9.999", "≥ 10.000"]
    ax = eixos[0]; zero = grade.n == 0
    grade[zero].plot(ax=ax, color=COR_SEM, linewidth=0)
    grade[~zero].plot(ax=ax, column="n", cmap=ListedColormap(AZUIS), norm=BoundaryNorm(lim_n, 5), linewidth=0)
    ax.legend(handles=[Patch(facecolor=COR_SEM, label="0")] + [Patch(facecolor=c, label=l) for c, l in zip(AZUIS, rot_n)],
              title="Eventos de espécies nativas", loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3,
              frameon=False, fontsize=8, title_fontsize=8)
    ax.set_title(f"Esforço em nativas: {fmt(grade.n.sum())} eventos\nem {fmt((~zero).sum())} hexágonos",
                 fontsize=10, color=TINTA, loc="left")

    lim_c = [0, 0.5, 0.7, 0.8, 0.9, 1.0001]
    rot_c = ["< 0,5", "0,5–0,7", "0,7–0,8", "0,8–0,9", "≥ 0,9"]
    ax = eixos[1]
    sem = grade.n == 0; est = grade.cobertura.notna(); insuf = (grade.n > 0) & ~est
    grade[sem].plot(ax=ax, color=COR_SEM, linewidth=0)
    grade[insuf].plot(ax=ax, color=COR_INSUF, linewidth=0)
    grade[est].plot(ax=ax, column="cobertura", cmap=ListedColormap(AZUIS), norm=BoundaryNorm(lim_c, 5), linewidth=0)
    ax.legend(handles=[Patch(facecolor=COR_SEM, label="sem eventos"),
                       Patch(facecolor=COR_INSUF, label=f"< {N_MIN} eventos ou < {S_MIN} espécies")]
              + [Patch(facecolor=c, label=l) for c, l in zip(AZUIS, rot_c)],
              title="Cobertura amostral", loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3,
              frameon=False, fontsize=8, title_fontsize=8)
    n_boa = int((grade.cobertura >= COB_BOA).sum()); n_boa_g = int((grade.cobertura_gbif >= COB_BOA).sum())
    pct = f"{100 * n_boa / len(grade):.1f}".replace(".", ",")
    ax.set_title(f"Completude: {fmt(n_boa)} hexágonos com cobertura ≥ 0,8\n({pct}% do país; só GBIF: {fmt(n_boa_g)})",
                 fontsize=10, color=TINTA, loc="left")

    ax = eixos[2]
    cats = ["passa a ter dados", "cobertura passa a ser estimável", f"cobertura passa a ≥ {COB_BOA:.1f}".replace(".", ",")]
    grade[grade.mudanca_specieslink == ""].plot(ax=ax, color=COR_SEM, linewidth=0)
    contagens = {}
    for c, cor in zip(cats, CAT):
        sel = grade.mudanca_specieslink == c; contagens[c] = int(sel.sum())
        if sel.any():
            grade[sel].plot(ax=ax, color=cor, linewidth=0)
    ax.legend(handles=[Patch(facecolor=cor, label=f"{c} ({fmt(contagens[c])})") for c, cor in zip(cats, CAT)]
              + [Patch(facecolor=COR_SEM, label="sem mudança de classe")],
              title="Efeito do speciesLink (nativas)", loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2,
              frameon=False, fontsize=8, title_fontsize=8)
    ax.set_title(f"O que o speciesLink acrescenta\n{fmt(sum(contagens.values()))} hexágonos mudam de classe",
                 fontsize=10, color=TINTA, loc="left")
    for ax in eixos:
        moldura(ax, brasil)
    fig.suptitle("Flora nativa terrestre do Brasil, GBIF + speciesLink: onde o inventário é razoavelmente completo",
                 x=0.01, ha="left", fontsize=12, color=TINTA)
    fig.text(0.01, 0.01, FONTE + " Cobertura: Chao & Jost (2012).", fontsize=6.5, color=TINTA, wrap=True)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.87, bottom=0.2, wspace=0.04)
    fig.savefig(f"{prefixo}_completude.png")
    plt.close(fig)

    # 6. Resumo numérico
    g = grade
    r = {"hexagonos": len(g),
         "esforco": {"eventos_em_analise": int(g.eventos.sum()), "hex_com_eventos": int((g.eventos > 0).sum()),
                     "eventos_especime": int(g.eventos_especime.sum()), "eventos_obs_outros": int(g.eventos_obs_outros.sum()),
                     "eventos_gbif": int(g.eventos_gbif.sum()), "eventos_specieslink": int(g.eventos_specieslink.sum())},
         "completude": {"eventos_nativas": int(g.n.sum()), "hex_com_nativas": int((g.n > 0).sum()),
                        "hex_cobertura_estimada": int(g.cobertura.notna().sum()),
                        **{f"hex_cobertura_ge_{lim}": int((g.cobertura >= lim).sum()) for lim in (0.5, 0.7, 0.8, 0.9)}},
         "so_gbif": {"eventos_nativas": int(g.n_gbif.sum()), "hex_com_nativas": int((g.n_gbif > 0).sum()),
                     "hex_cobertura_estimada": int(g.cobertura_gbif.notna().sum()),
                     **{f"hex_cobertura_ge_{lim}": int((g.cobertura_gbif >= lim).sum()) for lim in (0.5, 0.7, 0.8, 0.9)}},
         "mudanca_specieslink": contagens,
         "hex_caem_abaixo_de_0_8": int(((g.cobertura_gbif >= COB_BOA) & (g.cobertura < COB_BOA)).sum()),
         "hex_caem_abaixo_de_0_9": int(((g.cobertura_gbif >= 0.9) & (g.cobertura < 0.9)).sum()),
         "hex_sobem_a_0_9": int(((g.cobertura_gbif < 0.9) & (g.cobertura >= 0.9)).sum())}
    with open(f"{prefixo}_resumo.json", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:5])

# O que pode quebrar / como perceber:
# - Se o mapa vier todo cinza, a junção por hex_id falhou (grade e base gerados com parâmetros diferentes).
# - "Só GBIF" aqui é o GBIF da base integrada (já com revisões e algas fora); difere do mapa antigo de 20/12/2026.
# - Duplicatas não detectadas entre fontes inflam f1 e subestimam a cobertura; inventários com muitos eventos
#   repetidos (como o SinBiota antes da chave 4 tolerante) podem inflar a cobertura.
# - Hexágonos costeiros e de fronteira têm menos área terrestre: cobertura comparável, riqueza não.
