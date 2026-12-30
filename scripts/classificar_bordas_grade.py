"""
classificar_bordas_grade.py

Acrescenta à grade hexagonal de 40.000 ha (D5) a composição de cada célula de borda:
    frac_brasil    terra no território nacional (limite IBGE + ilhas acrescentadas) — recalculada
    frac_mar       área marinha
    frac_exterior  terra de outro país
(as três somam 1), além de:
    tipo_celula    interior | costeira | fronteira | fronteira_costeira | fora
    area_suf_terra frac_brasil >= LIMIAR_AREA  (marca células aptas a mapas de densidade de registros terrestres)
    area_suf_mar   frac_mar    >= LIMIAR_AREA  (idem para registros marinhos)
Nenhuma célula é descartada: as marcações servem para filtrar nas análises.

Regra para mar × exterior: terra estrangeira vem de um limite mundial simplificado (Natural Earth,
via datasets/geo-countries). O que sobra da célula fora do Brasil e fora da terra estrangeira só é
classificado como MAR se o pedaço tocar o oceano (área fora de toda terra no limite mundial).
Pedaços que não tocam o oceano são frestas entre os dois limites na fronteira seca e vão para EXTERIOR.

Uso:
    python classificar_bordas_grade.py <grade.parquet> <BR_Pais_2025.shp> <countries.geojson> <pasta_saida>
Deve ser rodado depois de gerar_grade_hex_40k_albers.py (usa os mesmos parâmetros, importados dele).
Requer: geopandas, shapely 2, pyarrow.
"""
import sys
import json
import numpy as np
import geopandas as gpd
import shapely

sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
import gerar_grade_hex_40k_albers as G  # mesmos CRS, ilhas e raio da geração da grade

LIMIAR_AREA = 0.25   # fração mínima da célula para entrar em mapas de densidade
EPS = 1e-4           # frações abaixo disso são tratadas como zero (ruído numérico)


def main(caminho_grade, caminho_ibge, caminho_mundo, pasta_saida):
    grade = gpd.read_parquet(caminho_grade)
    area_cel = G.AREA_M2

    # 1. Brasil = limite IBGE + ilhas acrescentadas (mesma regra da geração da grade)
    ibge = gpd.read_file(caminho_ibge).to_crs(G.CRS_ALBERS).union_all()
    ilhas = gpd.GeoSeries(gpd.points_from_xy([v[0] for v in G.ILHAS_EXTRA.values()],
                                             [v[1] for v in G.ILHAS_EXTRA.values()]),
                          crs="EPSG:4674").to_crs(G.CRS_ALBERS)
    brasil = ibge
    for p in ilhas:
        if ibge.distance(p) > G.BUFFER_LIMITE_M:
            brasil = brasil.union(p.buffer(G.RAIO_ILHAS_M))
    shapely.prepare(brasil)

    # 2. Limite mundial, recortado à região da grade (acelera as operações)
    #    Recorte em lon/lat ANTES de projetar (países distantes deformam e invalidam no Albers)
    caixa = shapely.box(*grade.total_bounds).buffer(50_000)
    caixa_geo = gpd.GeoSeries([caixa], crs=G.CRS_ALBERS).to_crs("EPSG:4674").iloc[0].envelope.buffer(1.0)
    mundo = gpd.read_file(caminho_mundo).to_crs("EPSG:4674")
    mundo = mundo[mundo.intersects(caixa_geo)].copy()
    mundo["geometry"] = shapely.make_valid(shapely.intersection(shapely.make_valid(mundo.geometry.values), caixa_geo))
    mundo = mundo.to_crs(G.CRS_ALBERS)
    mundo["geometry"] = shapely.make_valid(mundo.geometry.values)
    terra_mundo = shapely.intersection(mundo.union_all(), caixa)
    estrangeira = shapely.intersection(mundo[mundo[G.CAMPO_PAIS] != G.VALOR_PAIS].union_all(), caixa)
    shapely.prepare(terra_mundo); shapely.prepare(estrangeira)

    # 3. Células: interior (inteira no Brasil) não precisa de cálculo
    polys = grade.geometry.values
    frac_br = np.ones(len(grade)); frac_mar = np.zeros(len(grade)); frac_ext = np.zeros(len(grade))
    dentro = shapely.contains(brasil, polys)
    fresta_ext_m2 = 0.0      # área de frestas reclassificadas como exterior (diagnóstico)
    for i in np.where(~dentro)[0]:
        c = polys[i]
        br = shapely.intersection(c, brasil)
        fora_br = shapely.difference(c, br)
        ext = shapely.intersection(fora_br, estrangeira)
        resto = shapely.difference(fora_br, ext)
        oceano = shapely.difference(c, terra_mundo)
        mar_m2, ext_extra_m2 = 0.0, 0.0
        for parte in shapely.get_parts(resto):
            if parte.area <= 0:
                continue
            # pedaço que toca o oceano (com área de contato) é mar; senão é fresta → exterior
            if shapely.intersection(parte, oceano).area > 1.0:
                mar_m2 += parte.area
            else:
                ext_extra_m2 += parte.area
        fresta_ext_m2 += ext_extra_m2
        frac_br[i] = br.area / area_cel
        frac_mar[i] = mar_m2 / area_cel
        frac_ext[i] = (ext.area + ext_extra_m2) / area_cel

    # 4. Ruído numérico → zero; renormaliza para somar 1
    for f in (frac_br, frac_mar, frac_ext):
        f[f < EPS] = 0.0
    soma = frac_br + frac_mar + frac_ext
    frac_br, frac_mar, frac_ext = frac_br / soma, frac_mar / soma, frac_ext / soma
    frac_br[frac_br > 1 - EPS] = 1.0

    # 5. Tipo de célula
    tipo = np.full(len(grade), "interior", dtype=object)
    tipo[(frac_mar > 0) & (frac_ext == 0)] = "costeira"
    tipo[(frac_ext > 0) & (frac_mar == 0)] = "fronteira"
    tipo[(frac_ext > 0) & (frac_mar > 0)] = "fronteira_costeira"
    tipo[frac_br == 0] = "fora"

    grade["frac_brasil"] = np.round(frac_br, 4)
    grade["frac_mar"] = np.round(frac_mar, 4)
    grade["frac_exterior"] = np.round(frac_ext, 4)
    grade["tipo_celula"] = tipo
    grade["area_suf_terra"] = grade.frac_brasil >= LIMIAR_AREA
    grade["area_suf_mar"] = grade.frac_mar >= LIMIAR_AREA

    # 6. Saídas (sobrescreve os arquivos da grade) e diagnóstico
    grade.to_file(f"{pasta_saida}/hex_40k_albers.gpkg", layer="hex_40k_albers", driver="GPKG")
    grade.to_parquet(f"{pasta_saida}/hex_40k_albers.parquet", compression="zstd")
    diag = {
        "celulas_por_tipo": grade.tipo_celula.value_counts().to_dict(),
        "area_suf_terra": int(grade.area_suf_terra.sum()),
        "area_suf_mar": int(grade.area_suf_mar.sum()),
        "limiar_area": LIMIAR_AREA,
        "frestas_reclassificadas_exterior_km2": round(fresta_ext_m2 / 1e6, 2),
        "soma_terra_brasil_km2": round(float((grade.frac_brasil * area_cel).sum() / 1e6), 0),
        "limite_mundial": caminho_mundo.replace("\\", "/").split("/")[-1],
    }
    with open(f"{pasta_saida}/hex_40k_albers_bordas_diagnostico.json", "w", encoding="utf-8") as f:
        json.dump(diag, f, ensure_ascii=False, indent=2)
    print(json.dumps(diag, ensure_ascii=False, indent=2))
    return grade


if __name__ == "__main__":
    main(*sys.argv[1:5])

# O que pode quebrar / como perceber:
# - Se o limite mundial não tiver o campo de país (G.CAMPO_PAIS), a terra estrangeira fica vazia e
#   toda a borda vira "mar" ou "fresta": confira celulas_por_tipo (fronteira deveria ter centenas de células).
# - Águas interiores (lagoas, baías) fora do polígono do IBGE e ligadas ao oceano saem como MAR.
# - Frestas grandes em frestas_reclassificadas_exterior_km2 indicam desacordo forte entre os limites.
# - Rodar sobre uma grade gerada com outros parâmetros dá resultado incoerente (área da célula fixa em G.AREA_M2).
