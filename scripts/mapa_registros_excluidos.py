"""
mapa_registros_excluidos.py

"Mapa errado": mostra o que acontece se as ocorrências forem usadas sem os filtros de qualidade (D4-D9).
Fontes: GBIF e speciesLink preparados (todos os registros com coordenada, flora), mais a base integrada.

Cada registro excluído recebe UM motivo, na ordem de prioridade abaixo (o primeiro que se aplica):
  1. fora do Brasil         hexágono sem área no Brasil (mar ou coordenada com sinal trocado / invertida)
  2. coordenada do município  atribuída pelo speciesLink a partir do município (sem coordenada original)
  3. sede ou cidade          ponto massivo revisado como sede, cidade ou herbário
  4. grosseiro               ponto massivo revisado como coordenada grosseira
  5. uma casa decimal        latitude e longitude com no máximo uma casa decimal (~11 km)
  6. coordenada suspeita     speciesLink: fora do município declarado
  7. incerteza alta ou oculta  GBIF: incerteza declarada alta ou coordenada oculta do iNaturalist
  8. reúso histórico-GPS     mesma coordenada com registros até 1940 e a partir de 2000 (D6-A)
  9. outros                  tipo de registro excluído ou identificação automática
Figuras:
  <prefixo>_tres_mapas.png   todos os registros | só os excluídos | só os mantidos (registros por hexágono)
  <prefixo>_por_motivo.png   onde cai cada motivo de exclusão (seis painéis)
Tabelas: <prefixo>_funil.csv (registros por fonte e motivo, até eventos em análise), <prefixo>_por_hex.parquet

Uso:
    python mapa_registros_excluidos.py <gbif_preparado.parquet> <specieslink_preparado.parquet>
           <ocorrencias_flora_integrada.parquet> <hex_40k_albers.parquet> <BR_Pais_2025.shp> <saida_prefixo>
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
VERMELHOS = ["#f8b4a8", "#f2846f", "#e5553c", "#c4361f", "#8f2412"]   # rampa sequencial para os excluídos
LIM = [1, 11, 101, 1001, 10001, 10**9]
ROT = ["1–10", "11–100", "101–1.000", "1.001–10.000", "> 10.000"]
MOTIVOS = ["fora do Brasil", "coordenada do município", "sede ou cidade", "grosseiro", "uma casa decimal",
           "coordenada suspeita", "incerteza alta ou oculta", "reúso histórico-GPS", "outros"]
FONTE = ("Fontes: GBIF.org (2026) https://doi.org/10.15468/dl.4qrtve; rede speciesLink (CRIA), consultada em 22–24/12/2026. "
         "Registros de flora com coordenada, antes da deduplicação. Grade de 40.000 ha; limite IBGE 2025.")


def fmt(x):
    return f"{int(x):,}".replace(",", ".")


def main(gprep, slprep, base, caminho_grade, caminho_brasil, prefixo):
    con = duckdb.connect(); con.execute("SET threads=2; SET memory_limit='3GB'")
    con.execute(f"CREATE TABLE hbr AS SELECT hex_id FROM '{caminho_grade}' WHERE frac_brasil > 0")
    # Motivo único por registro, mesma ordem nas duas fontes (colunas que uma fonte não tem valem FALSE)
    caso = """CASE
        WHEN hex_id IS NULL OR hex_id NOT IN (SELECT hex_id FROM hbr) THEN 'fora do Brasil'
        WHEN {mun} THEN 'coordenada do município'
        WHEN f_revisao_exclui AND classe_revisada IN ('sede ou cidade', 'herbário') THEN 'sede ou cidade'
        WHEN f_revisao_exclui THEN 'grosseiro'
        WHEN f_uma_casa THEN 'uma casa decimal'
        WHEN {susp} THEN 'coordenada suspeita'
        WHEN {inc} THEN 'incerteza alta ou oculta'
        WHEN f_reuso_efetivo THEN 'reúso histórico-GPS'
        ELSE 'outros' END"""
    con.execute(f"""CREATE TABLE r AS
        SELECT 'GBIF' fonte, hex_id, usar AND hex_id IN (SELECT hex_id FROM hbr) AS mantido,
               {caso.format(mun='FALSE', susp='FALSE', inc='f_incerteza_alta OR f_oculta_inat')} AS motivo
        FROM '{gprep}' WHERE lat IS NOT NULL
        UNION ALL
        SELECT 'speciesLink', hex_id, usar AND hex_id IN (SELECT hex_id FROM hbr),
               {caso.format(mun='f_coord_municipio', susp='f_coord_suspeita', inc='FALSE')}
        FROM '{slprep}' WHERE lat IS NOT NULL""")
    con.execute("UPDATE r SET motivo = NULL WHERE mantido")

    # Funil: registros por fonte e motivo, depois eventos (base integrada)
    funil = con.execute("""SELECT fonte, coalesce(motivo, 'mantido') etapa, count(*) n FROM r GROUP BY 1, 2""").df()
    ev = con.execute(f"""SELECT fonte, count(*) eventos, count(*) FILTER (WHERE em_analise) em_analise FROM '{base}' GROUP BY 1""").df()
    linhas = []
    for fonte in ["GBIF", "speciesLink"]:
        f = funil[funil.fonte == fonte].set_index("etapa").n
        linhas.append({"fonte": fonte, "etapa": "registros com coordenada", "n": int(f.sum())})
        for m in MOTIVOS:
            linhas.append({"fonte": fonte, "etapa": f"excluído: {m}", "n": int(f.get(m, 0))})
        linhas.append({"fonte": fonte, "etapa": "registros mantidos", "n": int(f.get("mantido", 0))})
        e = ev[ev.fonte == fonte].iloc[0]
        linhas.append({"fonte": fonte, "etapa": "eventos únicos na base integrada" + (" (sem duplicatas do GBIF)" if fonte == "speciesLink" else ""), "n": int(e.eventos)})
        linhas.append({"fonte": fonte, "etapa": "eventos em análise (sem algas)", "n": int(e.em_analise)})
    funil_t = pd.DataFrame(linhas)
    funil_t.to_csv(f"{prefixo}_funil.csv", index=False)

    # Por hexágono
    ph = con.execute("""SELECT hex_id, count(*) todos, count(*) FILTER (WHERE mantido) mantidos,
                               count(*) FILTER (WHERE NOT mantido) excluidos,
                               count(*) FILTER (WHERE motivo = 'coordenada do município') m_municipio,
                               count(*) FILTER (WHERE motivo = 'sede ou cidade') m_sede,
                               count(*) FILTER (WHERE motivo = 'grosseiro') m_grosseiro,
                               count(*) FILTER (WHERE motivo = 'uma casa decimal') m_uma_casa,
                               count(*) FILTER (WHERE motivo = 'coordenada suspeita') m_suspeita,
                               count(*) FILTER (WHERE motivo = 'incerteza alta ou oculta') m_incerteza,
                               count(*) FILTER (WHERE motivo = 'reúso histórico-GPS') m_reuso
                        FROM r WHERE hex_id IN (SELECT hex_id FROM hbr) GROUP BY 1""").df()
    ph.to_parquet(f"{prefixo}_por_hex.parquet")
    grade = gpd.read_parquet(caminho_grade); grade = grade[grade.frac_brasil > 0].merge(ph, on="hex_id", how="left")
    for c in ph.columns[1:]:
        grade[c] = grade[c].fillna(0)
    brasil = gpd.read_file(caminho_brasil).to_crs(grade.crs)

    def painel(ax, col, rampa, titulo):
        zero = grade[col] == 0
        grade[zero].plot(ax=ax, color=COR_SEM, linewidth=0)
        grade[~zero].plot(ax=ax, column=col, cmap=ListedColormap(rampa), norm=BoundaryNorm(LIM, 5), linewidth=0)
        brasil.boundary.plot(ax=ax, color=TINTA, linewidth=0.3); ax.set_axis_off()
        ax.set_xlim(brasil.total_bounds[[0, 2]] + [-50_000, 50_000]); ax.set_ylim(brasil.total_bounds[[1, 3]] + [-50_000, 50_000])
        ax.set_title(f"{titulo}\n{fmt(grade[col].sum())} registros · {fmt((~zero).sum())} hexágonos", fontsize=10, color=TINTA, loc="left")

    # Figura 1: três mapas
    fig, eixos = plt.subplots(1, 3, figsize=(16, 7), dpi=150)
    painel(eixos[0], "todos", AZUIS, "Sem filtros: todos os registros com coordenada")
    painel(eixos[1], "excluidos", VERMELHOS, "Só os registros excluídos pelos filtros")
    painel(eixos[2], "mantidos", AZUIS, "Com filtros: registros mantidos")
    for ax, rampa, tit in [(eixos[0], AZUIS, "Registros por hexágono"), (eixos[1], VERMELHOS, "Registros excluídos por hexágono"),
                           (eixos[2], AZUIS, "Registros por hexágono")]:
        ax.legend(handles=[Patch(facecolor=COR_SEM, label="0")] + [Patch(facecolor=c, label=l) for c, l in zip(rampa, ROT)],
                  title=tit, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False, fontsize=8, title_fontsize=8)
    n_fora = int(funil_t[funil_t.etapa == "excluído: fora do Brasil"].n.sum())
    fig.suptitle("Flora do Brasil, GBIF + speciesLink: o mapa sem filtros de qualidade e o que os filtros retiram",
                 x=0.01, ha="left", fontsize=12, color=TINTA)
    fig.text(0.01, 0.01, FONTE + f" Não aparecem nos mapas {fmt(n_fora)} registros com coordenada fora do Brasil.",
             fontsize=6.5, color=TINTA, wrap=True)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.17, wspace=0.03)
    fig.savefig(f"{prefixo}_tres_mapas.png"); plt.close(fig)

    # Figura 2: por motivo
    pm = [("m_municipio", "Coordenada atribuída pelo município (speciesLink)"), ("m_sede", "Sede, cidade ou herbário (revisão manual)"),
          ("m_grosseiro", "Coordenada grosseira (revisão manual)"), ("m_uma_casa", "Uma casa decimal (~11 km)"),
          ("m_suspeita", "Fora do município declarado (speciesLink)"), ("m_reuso", "Reúso da coordenada entre 1940 e a era GPS")]
    fig, eixos = plt.subplots(2, 3, figsize=(16, 12.5), dpi=150)
    for ax, (col, tit) in zip(eixos.flat, pm):
        painel(ax, col, VERMELHOS, tit)
    fig.legend(handles=[Patch(facecolor=COR_SEM, label="0")] + [Patch(facecolor=c, label=l) for c, l in zip(VERMELHOS, ROT)],
               title="Registros excluídos por hexágono", loc="lower center", ncol=6, frameon=False, fontsize=9,
               title_fontsize=9, bbox_to_anchor=(0.5, 0.025))
    fig.suptitle("Onde cai cada motivo de exclusão (registros de flora, GBIF + speciesLink)", x=0.01, ha="left", fontsize=12, color=TINTA)
    fig.text(0.01, 0.008, FONTE + " Cada registro conta em um só motivo, o primeiro da ordem de prioridade.", fontsize=6.5, color=TINTA)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.08, wspace=0.03, hspace=0.12)
    fig.savefig(f"{prefixo}_por_motivo.png"); plt.close(fig)
    pd.set_option("display.width", 200)
    print(funil_t.pivot(index="etapa", columns="fonte", values="n").reindex(funil_t.etapa.drop_duplicates()).to_string())


if __name__ == "__main__":
    if len(sys.argv) != 7:
        sys.exit(__doc__)
    main(*sys.argv[1:7])

# O que pode quebrar / como perceber:
# - Os mapas contam REGISTROS antes da deduplicação, não eventos: o mapa "sem filtros" também está inflado por duplicatas.
# - A ordem de prioridade decide o motivo de registros com mais de um problema; trocar a ordem muda os painéis, não o total.
# - "Fora do Brasil" não aparece no mapa (não há hexágono); a contagem está no funil e na nota de rodapé.
