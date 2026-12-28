"""
biomas_hexagonos_completude.py

1. Atribui cada hexágono da grade de 40.000 ha (D5) aos biomas do IBGE (1:250.000, versão 2025): fração da área de cada bioma
   no hexágono, bioma dominante e marcação de transição (bioma dominante com menos de LIM_TRANSICAO da área terrestre).
2. Por bioma (bioma dominante do hexágono), para a flora nativa terrestre em análise (D9):
   - esforço: eventos, hexágonos com dados, hexágonos padronizáveis a cobertura 0,7 (D10), por janela temporal;
   - completude contra a Flora e Funga do Brasil (FFB): espécies nativas que a FFB lista para o domínio
     fitogeográfico, quantas delas a base registra no bioma, e quantas a base registra no bioma sem que a FFB as liste ali.

Uso:
    python biomas_hexagonos_completude.py <hex_40k_albers.parquet> <biomas_ibge> <ocorrencias_flora_integrada.parquet>
           <ffb_nomes_aceitos.csv> <hex_niveis_padronizacao_todos.parquet> <saida_prefixo>
    <biomas_ibge>: o vetor IBGE de regiões naturais v2025 (campo nm_bm, traz os biomas 2025), o lm_bioma_250.shp de 2019
    (campo Bioma) ou os biomas do geobr (campo name_biome). O nome do campo é reconhecido sozinho.

CORREÇÃO (28/12/2026): até a versão de 24/12/2026, a fração de cada bioma nos hexágonos de borda saía errada. A coluna
"area" era lida com pares.area, que no GeoPandas devolve a área da GEOMETRIA (o hexágono inteiro), não a coluna. Todo bioma
que tocava o hexágono recebia o mesmo peso, e o empate era decidido pela ordem alfabética. Agora a coluna se chama
"area_rec" e é lida com colchetes. Os números por bioma da D10 anteriores a essa data não devem ser usados.

Saídas: <prefixo>_hex_bioma.parquet, <prefixo>_resumo_biomas.csv, <prefixo>_completude_ffb_grupos.csv,
        <prefixo>_resumo.json
Requer: geopandas, shapely 2, duckdb, pandas, numpy.
"""
import sys
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import duckdb

ALBERS = ("+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 +x_0=5000000 +y_0=10000000 "
          "+ellps=GRS80 +units=m +no_defs")
LIM_TRANSICAO = 0.75
CAMPOS_BIOMA = ["nm_bm", "Bioma", "name_biome"]   # nome do campo em: IBGE v2025 (regiões), IBGE 2019, geobr
BIOMAS = ["Amazônia", "Caatinga", "Cerrado", "Mata Atlântica", "Pampa", "Pantanal"]
GRUPOS_TERRESTRES = ["Angiospermas", "Gimnospermas", "Samambaias e Licófitas", "Briófitas"]


def cobertura(n, f1, f2, m=0):
    """Cobertura de Chao (observada com m = 0; extrapolada a n + m)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(f2 > 0, (n - 1) * f1 / ((n - 1) * f1 + 2 * f2), (n - 1) * (f1 - 1) / ((n - 1) * (f1 - 1) + 2))
        a = np.clip(np.nan_to_num(a, nan=0.0), 0, 1)
        return np.clip(1 - (f1 / n) * a ** (m + 1), 0, 1)


def main(caminho_grade, caminho_biomas, caminho_base, caminho_ffb, caminho_niveis, prefixo):
    # 1. Interseção hexágono × bioma, em Albers (áreas em m²)
    grade = gpd.read_parquet(caminho_grade)
    frac_br = grade.set_index("hex_id").frac_brasil
    grade = grade[grade.frac_brasil > 0][["hex_id", "geometry"]].to_crs(ALBERS)
    # Lê a camada de biomas e reconhece o campo com o nome do bioma, conforme a versão
    bio = gpd.read_parquet(caminho_biomas) if caminho_biomas.endswith(".parquet") else gpd.read_file(caminho_biomas)
    campo = next((c for c in CAMPOS_BIOMA if c in bio.columns), None)
    if campo is None:
        sys.exit(f"Camada de biomas sem nenhum dos campos {CAMPOS_BIOMA}; campos presentes: {list(bio.columns)}")
    bio = bio.rename(columns={campo: "Bioma"})[["Bioma", "geometry"]].to_crs(ALBERS)
    # Fica só com os seis biomas: saem o Sistema Costeiro-Marinho (sobreposto) e a classe "Ilhas Oceânicas" (v2025)
    bio = bio[bio.Bioma.isin(BIOMAS)]
    # Camadas com vários polígonos por bioma (regiões naturais) são unidas em um polígono por bioma
    bio = bio.dissolve("Bioma").reset_index()
    # Simplificação de 100 m: desprezível para hexágonos de 40.000 ha e acelera muito o recorte
    bio["geometry"] = bio.geometry.simplify(100)
    # (a) hexágonos inteiros dentro de um bioma: fração 1, sem recorte
    dentro = gpd.sjoin(grade, bio, predicate="within", how="inner")[["hex_id", "Bioma"]]
    dentro["area_rec"] = 1.0
    # (b) hexágonos de borda: recorte só dos pares que se tocam
    borda = grade[~grade.hex_id.isin(dentro.hex_id)]
    pares = gpd.sjoin(borda, bio, predicate="intersects", how="inner")
    geo_b = bio.set_index("Bioma").geometry
    import shapely
    # Atenção: nunca chamar esta coluna de "area" nem lê-la com ponto (pares.area é a área da geometria no GeoPandas)
    pares["area_rec"] = shapely.area(shapely.intersection(pares.geometry.values, geo_b.loc[pares.Bioma].values))
    hex_area = borda.set_index("hex_id").geometry.area
    pares["area_rec"] = pares["area_rec"] / pares.hex_id.map(hex_area)
    inter = pd.concat([dentro, pares[["hex_id", "Bioma", "area_rec"]]])
    inter = inter[inter["area_rec"] > 0]      # toques sem área não contam
    piv = inter.pivot_table(index="hex_id", columns="Bioma", values="area_rec", aggfunc="sum", fill_value=0)
    tot = piv.sum(axis=1)
    frac = piv.div(tot, axis=0)
    hb = pd.DataFrame({"hex_id": frac.index, "bioma": frac.idxmax(axis=1).values, "frac_bioma_dominante": frac.max(axis=1).values})
    for b in BIOMAS:
        hb[f"frac_{b.lower().replace(' ', '_').replace('ô', 'o').replace('â', 'a')}"] = frac.get(b, pd.Series(0, index=frac.index)).values
    hb["transicao"] = hb.frac_bioma_dominante < LIM_TRANSICAO
    hb.to_parquet(f"{prefixo}_hex_bioma.parquet")
    sem_bioma = len(grade) - len(hb)
    # Trava contra a repetição do erro: as frações somadas têm de reproduzir a área de cada bioma (tolerância de 3%;
    # a costa e as águas interiores explicam diferenças menores)
    area_hex = frac.mul(grade.set_index("hex_id").geometry.area.reindex(frac.index) * frac_br.reindex(frac.index), axis=0).sum()
    desvio = (area_hex / bio.set_index("Bioma").area - 1).abs()
    print("Desvio entre a soma das frações e a área do bioma:", desvio.round(4).to_dict())
    if desvio.max() > 0.03:
        sys.exit("ERRO: as frações por hexágono não reproduzem a área dos biomas; não use a saída.")

    con = duckdb.connect(); con.execute("SET threads=2")
    con.register("hb", hb)
    con.execute(f"CREATE VIEW i AS SELECT * FROM '{caminho_base}' WHERE em_analise AND origem = 'nativa' AND nome_aceito_ffb IS NOT NULL")

    # 2. Esforço e padronização por bioma e janela temporal
    def padronizaveis(filtro):
        t = con.execute(f"""WITH fs AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM i WHERE TRUE {filtro} GROUP BY 1, 2)
                            SELECT hex_id, sum(f) n, count(*) S, sum((f=1)::int) f1, sum((f=2)::int) f2 FROM fs GROUP BY 1""").df()
        n, f1, f2, S = (t[c].astype(float).values for c in ("n", "f1", "f2", "S"))
        t["pad07"] = (n >= 20) & (S >= 10) & (cobertura(n, f1, f2, m=n) >= 0.7)
        return t
    linhas = []
    for nome, filtro in [("todos os anos", ""), ("a partir de 1985", "AND ano >= 1985"), ("a partir de 2000", "AND ano >= 2000")]:
        t = padronizaveis(filtro).merge(hb[["hex_id", "bioma"]], on="hex_id", how="inner")
        for b in BIOMAS:
            hx_b = int((hb.bioma == b).sum()); tb = t[t.bioma == b]
            linhas.append({"bioma": b, "janela": nome, "hexagonos": hx_b, "eventos_nativas": int(tb.n.sum()),
                           "hex_com_dados": len(tb), "hex_padronizaveis_0_7": int(tb.pad07.sum()),
                           "pct_padronizaveis_0_7": round(100 * tb.pad07.sum() / hx_b, 1)})
    resumo = pd.DataFrame(linhas)

    # 3. Completude contra a FFB: espécies nativas terrestres listadas por domínio × registradas no bioma
    ffb = pd.read_csv(caminho_ffb, dtype=str, usecols=["nome_cientifico", "rank", "grupo_ffb", "dominios_fitogeograficos"])
    ffb = ffb[(ffb["rank"] == "ESPECIE") & ffb.grupo_ffb.isin(GRUPOS_TERRESTRES)].copy()
    ffb["bin"] = ffb.nome_cientifico.str.split().str[:2].str.join(" ")
    ffb = ffb.drop_duplicates("bin")
    dom = ffb.assign(bioma=ffb.dominios_fitogeograficos.str.split("|")).explode("bioma")[["bin", "grupo_ffb", "bioma"]]
    dom = dom[dom.bioma.isin(BIOMAS)]
    con.register("dom", dom)
    obs = con.execute("SELECT DISTINCT hb.bioma, i.nome_aceito_ffb bin FROM i JOIN hb USING (hex_id)").df()
    obs = obs.merge(ffb[["bin", "grupo_ffb"]], on="bin", how="left")
    comp = []
    for b in BIOMAS:
        lista = set(dom.loc[dom.bioma == b, "bin"]); reg = set(obs.loc[obs.bioma == b, "bin"])
        comp.append({"bioma": b, "especies_ffb_no_dominio": len(lista), "registradas_no_bioma": len(lista & reg),
                     "pct_da_lista_ffb": round(100 * len(lista & reg) / len(lista), 1) if lista else None,
                     "registradas_fora_da_lista_ffb_do_dominio": len(reg - lista)})
    comp = pd.DataFrame(comp)
    resumo = resumo.merge(comp, on="bioma", how="left")
    resumo.to_csv(f"{prefixo}_resumo_biomas.csv", index=False)
    # por grupo
    g = []
    for b in BIOMAS:
        for gr in GRUPOS_TERRESTRES:
            lista = set(dom.loc[(dom.bioma == b) & (dom.grupo_ffb == gr), "bin"])
            reg = set(obs.loc[(obs.bioma == b) & (obs.grupo_ffb == gr), "bin"])
            g.append({"bioma": b, "grupo": gr, "especies_ffb": len(lista), "registradas": len(lista & reg),
                      "pct": round(100 * len(lista & reg) / len(lista), 1) if lista else None})
    pd.DataFrame(g).to_csv(f"{prefixo}_completude_ffb_grupos.csv", index=False)

    r = {"hexagonos_com_bioma": len(hb), "hexagonos_sem_bioma": int(sem_bioma),
         "hexagonos_transicao": int(hb.transicao.sum()), "hex_por_bioma": hb.bioma.value_counts().to_dict(),
         "especies_ffb_terrestres_sem_dominio": int(ffb.dominios_fitogeograficos.isna().sum())}
    with open(f"{prefixo}_resumo.json", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    pd.set_option("display.width", 250)
    print(resumo.to_string(index=False))
    print(pd.DataFrame(g).pivot(index="bioma", columns="grupo", values="pct").to_string())


if __name__ == "__main__":
    if len(sys.argv) != 7:
        sys.exit(__doc__)
    main(*sys.argv[1:7])

# O que pode quebrar / como perceber:
# - Eventos são atribuídos ao bioma DOMINANTE do hexágono, não ao ponto: em hexágonos de transição, parte dos eventos
#   cai no bioma errado. Perceberia como espécies "registradas fora da lista da FFB do domínio" concentradas nas bordas.
# - A lista da FFB por domínio é a referência, mas tem lacunas: espécies sem domínio informado ficam fora da conta.
# - "ERRO: as frações por hexágono não reproduzem a área dos biomas": grade ou camada trocada, ou erro no recorte.
# - Hexágonos sem interseção com a camada de biomas (ilhas oceânicas) ficam sem bioma.
