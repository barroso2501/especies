"""
biomas_hexagonos_2019_vs_2025.py

Atribui cada hexágono da grade de 40.000 ha (D5) aos biomas do IBGE nas versões 2019 e 2025, com o MESMO método da D10
(fração de área de cada bioma, bioma dominante, transição = dominante com menos de 75%), e compara as duas versões.
Também anota, para consulta, o domínio e a região natural (IBGE v2025) dominantes em cada hexágono.
Isso NÃO adota domínio ou região como unidade de análise: são colunas informativas.

Uso:
    python biomas_hexagonos_2019_vs_2025.py <hex_40k_albers.parquet> <biomas_2019> <regioes_v2025.shp> <pasta_saida>
    <biomas_2019>: lm_bioma_250.shp (campo Bioma) ou biomes_2019 do geobr (campo name_biome), .shp/.gpkg/.parquet
    <regioes_v2025.shp>: dmRgNtTrBmBr_v2025_regioes_vetor_e250K.shp (bioma no campo nm_bm)

Saídas: hex_biomas_2019_2025.parquet e .csv, resumo_biomas_2019_vs_2025.csv, matriz_troca_bioma_dominante.csv,
        manchas_que_mudaram.gpkg, regioes_resumo_hexagonos.csv, proveniencia.json
Requer: geopandas, shapely 2, pandas, numpy, pyarrow.
"""
import sys
import json
import hashlib
import platform
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

# Mesma projeção e mesmos parâmetros da D10, para que só a camada de biomas mude entre as versões
ALBERS = ("+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 +x_0=5000000 +y_0=10000000 "
          "+ellps=GRS80 +units=m +no_defs")
LIM_TRANSICAO = 0.75
SIMPLIFICA_M = 100
BIOMAS = ["Amazônia", "Caatinga", "Cerrado", "Mata Atlântica", "Pampa", "Pantanal"]
AREA_MIN_MANCHA_KM2 = 1.0     # manchas menores que isso são descartadas do mapa de mudanças (ruído de borda)


def ler(caminho):
    """Lê shapefile, GeoPackage ou GeoParquet."""
    return gpd.read_parquet(caminho) if str(caminho).endswith(".parquet") else gpd.read_file(caminho)


def fracoes(grade, camada, campo):
    """Fração da área de cada classe de `campo` em cada hexágono, relativa à soma das classes no hexágono (como na D10)."""
    cam = camada[[campo, "geometry"]].copy()
    cam["geometry"] = cam.geometry.simplify(SIMPLIFICA_M)
    # Hexágonos inteiros dentro de uma classe: fração 1, sem recorte
    dentro = gpd.sjoin(grade, cam, predicate="within")[["hex_id", campo]].assign(area=1.0)
    # Hexágonos de borda: recorte só dos pares que se tocam
    borda = grade[~grade.hex_id.isin(dentro.hex_id)]
    pares = gpd.sjoin(borda, cam, predicate="intersects").reset_index(drop=True)
    geo = cam.set_index(campo).geometry
    area = np.zeros(len(pares))
    # Recorte classe a classe, com geometria preparada pela subdivisão da classe em partes simples (mais rápido)
    for classe, idx in pares.groupby(campo).groups.items():
        partes = shapely.get_parts(geo.loc[classe])
        arv = shapely.STRtree(partes)
        hexs = pares.geometry.values[idx]
        i, j = arv.query(hexs, predicate="intersects")
        soma = np.zeros(len(hexs))
        np.add.at(soma, i, shapely.area(shapely.intersection(hexs[i], partes[j])))
        area[idx] = soma
    pares["area"] = area / borda.geometry.area.iloc[0]
    tudo = pd.concat([dentro, pares[["hex_id", campo, "area"]]])
    piv = tudo[tudo.area > 0].pivot_table(index="hex_id", columns=campo, values="area", aggfunc="sum", fill_value=0)
    return piv.div(piv.sum(axis=1), axis=0)


def slug(b):
    """Nome de coluna sem acento nem espaço."""
    return b.lower().replace(" ", "_").replace("ô", "o").replace("â", "a")


def sha(caminho):
    return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()


def main(c_grade, c_2019, c_reg, saida):
    saida = Path(saida); saida.mkdir(parents=True, exist_ok=True)
    # 1. Grade: só hexágonos com terra no Brasil
    grade = gpd.read_parquet(c_grade)
    grade = grade[grade.frac_brasil > 0][["hex_id", "frac_brasil", "geometry"]].to_crs(ALBERS).reset_index(drop=True)

    # 2. Biomas 2019: padroniza o nome do campo e descarta o Sistema Costeiro-Marinho, que se sobrepõe aos biomas
    b19 = ler(c_2019).to_crs(ALBERS)
    b19 = b19.rename(columns={"Bioma": "bioma", "name_biome": "bioma"})
    b19 = b19[b19.bioma.isin(BIOMAS)][["bioma", "geometry"]].reset_index(drop=True)

    # 3. Biomas 2025: dissolve as regiões naturais pelo campo de bioma ("Ilhas Oceânicas" é classe própria nesta base)
    reg = ler(c_reg).to_crs(ALBERS)
    b25 = reg.dissolve("nm_bm").reset_index().rename(columns={"nm_bm": "bioma"})[["bioma", "geometry"]]
    # Limite 2019 x 2025: manchas que trocaram de bioma, na geometria original (sem simplificar)
    manchas = []
    for a in b19.bioma:
        for b in b25.bioma:
            if a != b and b in BIOMAS:
                g = b19.set_index("bioma").geometry[a].intersection(b25.set_index("bioma").geometry[b])
                manchas += [{"bioma_2019": a, "bioma_2025": b, "geometry": p}
                            for p in shapely.get_parts(g) if p.geom_type == "Polygon"]
    manchas = gpd.GeoDataFrame(manchas, crs=ALBERS)
    manchas["area_km2"] = manchas.area / 1e6
    print("Troca de área entre biomas, todas as manchas (km²):")
    print(manchas.groupby(["bioma_2019", "bioma_2025"]).area_km2.agg(["size", "sum", "max"]).round(1).to_string())
    manchas = manchas[manchas.area_km2 >= AREA_MIN_MANCHA_KM2]
    # Região natural onde cai cada mancha (ponto interno), para localizar a mudança
    pt = manchas.copy(); pt["geometry"] = manchas.representative_point()
    manchas["regiao_2025"] = gpd.sjoin(pt, reg[["nm_reg_nat", "geometry"]], how="left").nm_reg_nat
    manchas.sort_values("area_km2", ascending=False).to_file(saida / "manchas_que_mudaram.gpkg", layer="manchas")

    # 4. Frações por hexágono nas duas versões
    f19, f25 = fracoes(grade, b19, "bioma"), fracoes(grade, b25, "bioma")
    h = grade[["hex_id", "frac_brasil"]].set_index("hex_id")
    for ano, f in ((2019, f19), (2025, f25)):
        h[f"bioma_{ano}"] = f.idxmax(axis=1)
        h[f"frac_dominante_{ano}"] = f.max(axis=1).round(4)
        h[f"transicao_{ano}"] = (f.max(axis=1) < LIM_TRANSICAO).reindex(h.index)
        for b in BIOMAS:
            h[f"frac_{slug(b)}_{ano}"] = f[b].round(4)
    ambos = h.bioma_2019.notna() & h.bioma_2025.notna()
    h["mudou_bioma"] = ambos & (h.bioma_2019 != h.bioma_2025)

    # 5. Domínio e região dominantes (colunas informativas)
    fr = fracoes(grade, reg, "cd_reg_nat")
    nomes = reg.set_index("cd_reg_nat")
    h["cd_regiao"] = fr.idxmax(axis=1)
    h["frac_regiao"] = fr.max(axis=1).round(4)
    for novo, campo in (("nm_regiao", "nm_reg_nat"), ("tp_regiao", "tp_reg_nat"),
                        ("cd_dominio", "cd_dm_fito"), ("nm_dominio", "nm_dm_fito")):
        h[novo] = h.cd_regiao.map(nomes[campo])
    fd = fr.T.groupby(nomes.cd_dm_fito.reindex(fr.columns)).sum().T
    h["frac_dominio"] = fd.max(axis=1).round(4)
    h.reset_index().to_parquet(saida / "hex_biomas_2019_2025.parquet", index=False)
    h.reset_index().to_csv(saida / "hex_biomas_2019_2025.csv", index=False, encoding="utf-8-sig")

    # 6. Resumos
    a19 = b19.set_index("bioma").area / 1e6; a25 = b25.set_index("bioma").area / 1e6
    res = pd.DataFrame({"area_2019_km2": a19.round(0), "area_2025_km2": a25.round(0),
                        "hex_2019": h.bioma_2019.value_counts(), "hex_2025": h.bioma_2025.value_counts(),
                        "transicao_2019": h[h.transicao_2019 == True].bioma_2019.value_counts(),
                        "transicao_2025": h[h.transicao_2025 == True].bioma_2025.value_counts()})
    res.rename_axis("bioma").to_csv(saida / "resumo_biomas_2019_vs_2025.csv", encoding="utf-8-sig")
    mat = pd.crosstab(h.bioma_2019.fillna("sem bioma"), h.bioma_2025.fillna("sem bioma"))
    mat.to_csv(saida / "matriz_troca_bioma_dominante.csv", encoding="utf-8-sig")
    rr = h.groupby(["bioma_2025", "cd_dominio", "nm_dominio", "cd_regiao", "nm_regiao", "tp_regiao"]).agg(
        hexagonos=("frac_regiao", "size"), hex_regiao_75=("frac_regiao", lambda s: int((s >= LIM_TRANSICAO).sum()))).reset_index()
    rr.to_csv(saida / "regioes_resumo_hexagonos.csv", index=False, encoding="utf-8-sig")
    prov = {"entradas_sha256": {Path(c).name: sha(c) for c in (c_grade, c_2019, c_reg)},
            "hexagonos": len(h), "sem_bioma_2019": int(h.bioma_2019.isna().sum()), "sem_bioma_2025": int(h.bioma_2025.isna().sum()),
            "transicao_2019": int((h.transicao_2019 == True).sum()), "transicao_2025": int((h.transicao_2025 == True).sum()),
            "mudaram_de_bioma": int(h.mudou_bioma.sum()),
            "alguma_fracao_mudou_mais_de_1pp": int((np.abs(h[[f"frac_{slug(b)}_2019" for b in BIOMAS]].fillna(0).values
                                                     - h[[f"frac_{slug(b)}_2025" for b in BIOMAS]].fillna(0).values).max(axis=1) > 0.01).sum()),
            "frac_regiao_>=_0.75": int((h.frac_regiao >= .75).sum()), "frac_dominio_>=_0.75": int((h.frac_dominio >= .75).sum()),
            "python": platform.python_version(), "geopandas": gpd.__version__, "shapely": shapely.__version__,
            "pandas": pd.__version__, "numpy": np.__version__}
    (saida / "proveniencia.json").write_text(json.dumps(prov, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(prov, ensure_ascii=False, indent=2)); print(res.to_string()); print(mat.to_string())


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:5])

# O que pode quebrar / como perceber:
# - Outra camada de 2019 com campo de nome diferente: KeyError "bioma" -> acrescente o campo ao rename do passo 2.
# - Vetor de outra versão: se nm_bm ou cd_dm_fito não existirem, KeyError. A soma das áreas deve ficar perto de 8,51 milhões de km².
# - Contagens de 2019 muito diferentes da D10 (KB) indicam grade ou camada trocada: confira antes de usar 2025.
# - "Ilhas Oceânicas" é um bioma à parte nesta base; esses hexágonos não pertencem a nenhum dos seis biomas.
