"""
preparar_entradas_gee.py

O QUE FAZ: prepara os dois arquivos que o Mario sobe como asset no Google Earth Engine (GEE), em shapefile zipado:
  1. hex_40k_gee.zip: os hexágonos da grade de 40.000 ha com área no Brasil (frac_brasil > 0), com o hex_id preservado.
  2. ifn_pontos_gee.zip: os nós da malha do IFN (0,18 grau) e os conglomerados fora dela, com a situação de cada um
     (com árvore, zero, regeneração, indefinida) e o ano da visita, quando existe.

SISTEMA DE COORDENADAS: os arquivos saem em WGS 84 geográfico (EPSG:4326), o mesmo do asset do MapBiomas. SIRGAS 2000 e WGS 84
coincidem na prática (diferença abaixo de 1 metro), então nenhum hexágono se desloca de forma perceptível no pixel de 30 m.

Uso:
  python preparar_entradas_gee.py <pasta_raiz_do_projeto> <pasta_dap10> <pasta_dap5> <pasta_saida>
"""
import sys
import json
import hashlib
import zipfile
import tempfile
import platform
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

RAIZ = Path(sys.argv[1]) if len(sys.argv) == 5 else sys.exit(__doc__)
DAP10, DAP5, SAIDA = map(Path, sys.argv[2:])
sys.path[:0] = [str(RAIZ / "ifn" / "scripts"), str(RAIZ / "knowledge" / "scripts")]
from teste_vies_ifn import classificar_falhas, PASSO, TOL      # mesma regra usada no teste de viés do IFN

GRADE = RAIZ / "biomas_2025/grade_regenerada/hex_40k_albers.parquet"
BIOMAS = RAIZ / "biomas_2025/dados/hex_biomas_2019_2025.parquet"
UFS = RAIZ / "ifn/insumos/states_2020_simplified_geobr_v2.0.0.parquet"
COLETAS = RAIZ / "especies_por_uf_ifn_brasil_21_05_2024.csv"
N_LOTES = 8                       # divide o país em 8 faixas de tamanho igual, para rodar em partes se o GEE recusar o país inteiro


def zipar_shapefile(g, nome):
    """Grava o shapefile numa pasta temporária e junta .shp, .shx, .dbf, .prj e .cpg num único .zip."""
    with tempfile.TemporaryDirectory() as t:
        g.to_file(Path(t) / f"{nome}.shp", encoding="utf-8")
        with zipfile.ZipFile(SAIDA / f"{nome}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(Path(t).iterdir()):
                z.write(f, f.name)


def preparar_grade():
    g = gpd.read_parquet(GRADE)
    g = g[g.frac_brasil > 0].merge(pd.read_parquet(BIOMAS)[["hex_id", "bioma_2025"]], on="hex_id", how="left")
    g = g.sort_values(["q", "r"]).reset_index(drop=True)
    g["lote"] = (np.arange(len(g)) * N_LOTES // len(g)) + 1
    # Hexágonos do teste: em cada bioma, dois do interior do bioma e, no país, dois de borda (parte fora do Brasil ou no mar)
    g["teste"] = 0
    inteiros = g[g.frac_brasil == 1].groupby("bioma_2025").sample(2, random_state=11).index
    borda = g[g.frac_brasil.between(.3, .7)].sample(2, random_state=11).index
    g.loc[inteiros.union(borda), "teste"] = 1
    g = g.rename(columns={"frac_brasil": "frac_br", "bioma_2025": "bioma"})
    g["bioma"] = g.bioma.fillna("sem bioma")
    g = g[["hex_id", "q", "r", "frac_br", "bioma", "lote", "teste", "geometry"]].to_crs(4326)
    zipar_shapefile(g, "hex_40k_gee")
    return g


def preparar_pontos(g):
    # Conglomerados do DAP >= 10: coordenada e ano da visita (o ano 1900 é data inválida no arquivo do SFB)
    ler = lambda pasta: pd.concat([pd.read_csv(f, encoding="utf-8-sig", usecols=["uf", "lon_pc", "lat_pc", "UA", "Data"],
                                               dtype={"UA": str, "Data": str}) for f in sorted(pasta.iterdir()) if f.is_file()])
    ano = lambda s: pd.to_numeric(s.str[-4:], errors="coerce").where(lambda v: v.between(2005, 2025))
    d10 = ler(DAP10); d10["ano"] = ano(d10.Data)
    d10["prio"] = 0
    d5 = ler(DAP5); d5["ano"] = ano(d5.Data); d5["prio"] = 1
    c = pd.read_csv(COLETAS, sep=";", encoding="utf-8-sig", dtype=str, low_memory=False)
    c = pd.DataFrame({"UA": c.identifier, "uf": c.stateProvince, "ano": ano(c.eventDate), "prio": 2,
                      "lon_pc": pd.to_numeric(c.decimalLongitude.str.replace(",", "."), errors="coerce"),
                      "lat_pc": pd.to_numeric(c.decimalLatitude.str.replace(",", "."), errors="coerce")})
    # Uma linha por conglomerado e fonte; o ano é o mais recente registrado naquela fonte
    v = pd.concat([d10, d5, c]).dropna(subset=["lon_pc", "lat_pc"])
    v = v.groupby(["prio", "UA"]).agg(uf=("uf", "first"), lon=("lon_pc", "first"), lat=("lat_pc", "first"), ano=("ano", "max")).reset_index()
    v["i"] = (v.lon / PASSO).round().astype(int); v["j"] = (v.lat / PASSO).round().astype(int)
    v["na_malha"] = np.hypot(v.lon - v.i * PASSO, v.lat - v.j * PASSO) < TOL

    # Nós da malha dentro das UFs, com a mesma classificação do teste de viés
    uf = gpd.read_parquet(UFS).to_crs(4674)
    I, J = np.meshgrid(np.arange(-412, -190), np.arange(-190, 31))
    N = gpd.GeoDataFrame({"i": I.ravel(), "j": J.ravel()}, geometry=gpd.points_from_xy(I.ravel() * PASSO, J.ravel() * PASSO), crs=4674)
    N = N.sjoin(uf[["abbrev_state", "geometry"]], predicate="within").drop_duplicates(["i", "j"])
    N = pd.DataFrame(N[["i", "j", "abbrev_state"]]).rename(columns={"abbrev_state": "uf"})
    m10 = v[(v.prio == 0) & v.na_malha]
    N["situacao"], _ = classificar_falhas(N, set(zip(m10.i, m10.j)), DAP5, COLETAS, set(v.UA[v.prio == 0]))
    # Coordenada e ano: do DAP >= 10; na falta, do DAP 5; na falta, das coletas. Sem nenhuma visita, vale o nó teórico, sem ano
    m = v[v.na_malha].sort_values("prio")
    pos = m.groupby(["i", "j"]).agg(ua=("UA", "first"), lon=("lon", "first"), lat=("lat", "first"), ano=("ano", "first")).reset_index()
    N = N.merge(pos, on=["i", "j"], how="left")
    N["coord"] = np.where(N.lon.notna(), "medida", "no")
    N["lon"] = N.lon.fillna(N.i * PASSO); N["lat"] = N.lat.fillna(N.j * PASSO)
    N["pt_id"] = "N" + N.i.astype(str) + "_" + N.j.astype(str)
    # Conglomerados medidos fora da malha nacional: entram à parte, úteis para calibrar
    F = v[(v.prio == 0) & ~v.na_malha].rename(columns={"UA": "ua"}).assign(situacao="com_arvore", coord="medida")
    F["pt_id"] = "F" + F.ua
    P = pd.concat([N.assign(malha=1), F.assign(malha=0)], ignore_index=True)
    P["ano"] = P.ano.fillna(0).astype(int); P["ua"] = P.ua.fillna("")
    P = gpd.GeoDataFrame(P, geometry=gpd.points_from_xy(P.lon, P.lat), crs=4326)
    P = P.sjoin(g[["hex_id", "geometry"]], predicate="within", how="left").drop_duplicates("pt_id")
    P["hex_id"] = P.hex_id.fillna("")
    P = P[["pt_id", "ua", "uf", "malha", "situacao", "coord", "ano", "hex_id", "geometry"]]
    zipar_shapefile(P, "ifn_pontos_gee")
    return P


SAIDA.mkdir(parents=True, exist_ok=True)
g = preparar_grade(); P = preparar_pontos(g)
assert g.hex_id.is_unique and P.pt_id.is_unique and g.is_valid.all()
sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
resumo = {"hexagonos": len(g), "hexagonos_teste": g[g.teste == 1].hex_id.tolist(), "pontos": len(P),
          "pontos_por_situacao_malha": P[P.malha == 1].situacao.value_counts().to_dict(), "pontos_fora_da_malha": int((P.malha == 0).sum()),
          "pontos_sem_ano": int((P.ano == 0).sum()), "sem_hexagono": int((P.hex_id == "").sum()),
          "entradas_sha256": {f.name: sha(f) for f in (GRADE, BIOMAS, UFS, COLETAS)},
          "saidas_sha256": {n: sha(SAIDA / n) for n in ("hex_40k_gee.zip", "ifn_pontos_gee.zip")},
          "python": platform.python_version(), "geopandas": gpd.__version__}
(SAIDA / "proveniencia_entradas.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(resumo, ensure_ascii=False, indent=2))
print(P.groupby(["situacao", "malha"]).ano.agg(n="size", com_ano=lambda s: (s > 0).sum()))

# O que pode quebrar / como perceber:
# - Contagem de situações diferente de ifn/dados/proveniencia.json (7.629 nós com árvore): mudou o insumo ou a regra.
# - Erro "situacao" truncada: shapefile aceita nomes de coluna de até 10 letras; não criar nomes maiores.
