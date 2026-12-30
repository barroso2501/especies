"""
gerar_grade_hex_40k_albers.py

Gera a grade hexagonal de 40.000 ha (400 km²) para o Brasil numa projeção de ÁREA IGUAL
(Albers cônica, datum SIRGAS 2000), para que todas as células tenham a mesma área no terreno.
Substitui a grade feita em coordenadas geográficas (hex_40k.shp, EPSG:4674), cuja área real
variava de 48.900 a 58.600 ha conforme a latitude.

A grade é DETERMINÍSTICA: o hexágono de qualquer ponto pode ser calculado por fórmula
(função ponto_para_hex), sem cruzamento espacial. O identificador (q, r) é a posição do
hexágono no sistema de coordenadas axiais, contado a partir da origem da projeção.

Uso:
    python gerar_grade_hex_40k_albers.py <limite_brasil.geojson> <pasta_saida>
    O limite pode ser só do Brasil (recomendado: IBGE, Malha Municipal Digital, BR_Pais_2025.shp)
    ou mundial com campo de país (ver CAMPO_PAIS / VALOR_PAIS). O BR_Pais_2025 não inclui o Atol
    das Rocas nem o Arquipélago de São Pedro e São Paulo; eles entram por ILHAS_EXTRA.

Requer: Python 3, geopandas, shapely 2, pyproj, pyarrow (para GeoParquet).
"""
import sys
import json
import math
import numpy as np
import geopandas as gpd
import shapely
from pyproj import Transformer

# ----------------------------------------------------------------------------
# 1. Parâmetros da grade (mudar aqui muda a grade inteira; registre se mudar)
# ----------------------------------------------------------------------------
# Albers de área igual com parâmetros usuais do IBGE para o Brasil, datum SIRGAS 2000 (elipsoide GRS80)
CRS_ALBERS = ("+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 "
              "+x_0=5000000 +y_0=10000000 +ellps=GRS80 +towgs84=0,0,0,0,0,0,0 +units=m +no_defs")
AREA_HA = 40_000                                    # área de cada hexágono
AREA_M2 = AREA_HA * 10_000
LADO_M = math.sqrt(AREA_M2 / (1.5 * math.sqrt(3)))  # hexágono regular: A = (3·√3/2)·lado²
X0, Y0 = 5_000_000.0, 10_000_000.0                  # falso leste/norte: origem (0,0) da grade
BUFFER_LIMITE_M = 1_000                             # margem para não perder ilhas e costa no limite simplificado
CAMPO_PAIS, VALOR_PAIS = "ISO3166-1-Alpha-3", "BRA"
# Ilhas oceânicas brasileiras ausentes da Malha Municipal Digital do IBGE (BR_Pais_2025):
# entram na máscara como um círculo de 3 km em torno de um ponto aproximado (lon, lat em SIRGAS 2000)
ILHAS_EXTRA = {
    "Atol das Rocas": (-33.80, -3.86),
    "Arquipélago de São Pedro e São Paulo": (-29.35, 0.92),
}
RAIO_ILHAS_M = 3_000

PARA_ALBERS = Transformer.from_crs("EPSG:4674", CRS_ALBERS, always_xy=True)


# ----------------------------------------------------------------------------
# 2. Fórmulas da grade (hexágonos "flat-top", coordenadas axiais q, r)
# ----------------------------------------------------------------------------
def xy_para_hex(x, y):
    """Coordenadas Albers (m) -> índices axiais (q, r) do hexágono que contém o ponto."""
    x = (np.asarray(x, dtype=float) - X0) / LADO_M
    y = (np.asarray(y, dtype=float) - Y0) / LADO_M
    q = 2.0 / 3.0 * x
    r = -1.0 / 3.0 * x + math.sqrt(3) / 3.0 * y
    # Arredondamento em coordenadas cúbicas (corrige a componente de maior erro para manter q + r + s = 0)
    s = -q - r
    rq, rr, rs = np.round(q), np.round(r), np.round(s)
    dq, dr, ds = np.abs(rq - q), np.abs(rr - r), np.abs(rs - s)
    m_q = (dq > dr) & (dq > ds)
    m_r = (~m_q) & (dr > ds)
    rq = np.where(m_q, -rr - rs, rq)
    rr = np.where(m_r, -rq - rs, rr)
    return rq.astype(np.int32), rr.astype(np.int32)


def ponto_para_hex(lon, lat):
    """Longitude/latitude em SIRGAS 2000 (graus) -> (q, r). Use esta função para atribuir registros à grade."""
    x, y = PARA_ALBERS.transform(np.asarray(lon, dtype=float), np.asarray(lat, dtype=float))
    return xy_para_hex(x, y)


def hex_id(q, r):
    """Identificador texto estável, ex.: 'H-12_34'."""
    return np.char.add(np.char.add(np.char.add("H", np.asarray(q).astype(str)), "_"), np.asarray(r).astype(str))


def centro_hex(q, r):
    """Centro do hexágono (q, r) em coordenadas Albers (m)."""
    q = np.asarray(q, dtype=float); r = np.asarray(r, dtype=float)
    return X0 + LADO_M * 1.5 * q, Y0 + LADO_M * math.sqrt(3) * (r + q / 2.0)


def poligonos_hex(q, r):
    """Polígonos dos hexágonos (q, r) em Albers: 6 vértices a 0°, 60°, ..., 300° do centro."""
    cx, cy = centro_hex(q, r)
    ang = np.radians(np.arange(6) * 60.0)
    vx = cx[:, None] + LADO_M * np.cos(ang)[None, :]
    vy = cy[:, None] + LADO_M * np.sin(ang)[None, :]
    aneis = np.stack([vx, vy], axis=-1)
    return shapely.polygons(aneis)


# ----------------------------------------------------------------------------
# 3. Geração
# ----------------------------------------------------------------------------
def main(caminho_limite, pasta_saida):
    # 3.1 Limite do Brasil, projetado em Albers, com margem
    lim = gpd.read_file(caminho_limite)
    # Arquivo com campo de país (ex.: limites mundiais): filtra o Brasil.
    # Arquivo só do Brasil (ex.: limite IBGE, sem esse campo): usa todas as feições.
    if CAMPO_PAIS in lim.columns:
        lim = lim[lim[CAMPO_PAIS] == VALOR_PAIS]
    lim = lim.to_crs(CRS_ALBERS)
    if lim.empty:
        raise SystemExit(f"Nenhuma feição com {CAMPO_PAIS} = {VALOR_PAIS} no arquivo de limite.")
    # Ilhas oceânicas que faltam no limite: acrescentadas como círculos (só as que estiverem a > 1 km do limite)
    contorno = lim.union_all()
    ilhas = gpd.GeoSeries(gpd.points_from_xy([v[0] for v in ILHAS_EXTRA.values()],
                                             [v[1] for v in ILHAS_EXTRA.values()]), crs="EPSG:4674").to_crs(CRS_ALBERS)
    for nome, p in zip(ILHAS_EXTRA, ilhas):
        if contorno.distance(p) > BUFFER_LIMITE_M:
            print(f"acrescentada ao limite: {nome}")
            contorno = contorno.union(p.buffer(RAIO_ILHAS_M))
    brasil = contorno.buffer(BUFFER_LIMITE_M)

    # 3.2 Todos os hexágonos candidatos no retângulo envolvente (com folga de 2 células)
    xmin, ymin, xmax, ymax = brasil.bounds
    folga = 2 * LADO_M * 2
    q_min = int(math.floor((xmin - folga - X0) / (1.5 * LADO_M)))
    q_max = int(math.ceil((xmax + folga - X0) / (1.5 * LADO_M)))
    qs, rs = [], []
    for q in range(q_min, q_max + 1):
        # para cada coluna q, o intervalo de r que cobre [ymin, ymax]
        r_min = int(math.floor((ymin - folga - Y0) / (math.sqrt(3) * LADO_M) - q / 2.0))
        r_max = int(math.ceil((ymax + folga - Y0) / (math.sqrt(3) * LADO_M) - q / 2.0))
        r = np.arange(r_min, r_max + 1)
        qs.append(np.full(r.size, q)); rs.append(r)
    q = np.concatenate(qs); r = np.concatenate(rs)
    print(f"hexágonos candidatos: {q.size:,}")

    # 3.3 Mantém os que tocam o Brasil (com margem); células de borda ficam INTEIRAS, sem recorte
    polys = poligonos_hex(q, r)
    shapely.prepare(brasil)
    manter = shapely.intersects(brasil, polys)
    q, r, polys = q[manter], r[manter], polys[manter]

    # 3.4 Atributos. frac_brasil: células inteiramente dentro do limite valem 1 sem cálculo;
    #     só as de borda passam pela interseção (o limite IBGE é detalhado e a interseção é lenta)
    interior = contorno  # limite sem a margem
    shapely.prepare(interior)
    frac = np.ones(len(polys))
    dentro = shapely.contains(interior, polys)
    borda = ~dentro
    frac[borda] = shapely.area(shapely.intersection(polys[borda], interior)) / shapely.area(polys[borda])
    grade = gpd.GeoDataFrame({
        "hex_id": hex_id(q, r),
        "q": q.astype(np.int32),
        "r": r.astype(np.int32),
        "area_ha": np.round(shapely.area(polys) / 10_000, 1),
        # fração da célula dentro do limite (sem margem); útil para tratar células de borda e costa
        "frac_brasil": np.round(frac, 4),
    }, geometry=polys, crs=CRS_ALBERS)
    print(f"hexágonos no Brasil: {len(grade):,}")

    # 3.5 Saídas
    grade.to_file(f"{pasta_saida}/hex_40k_albers.gpkg", layer="hex_40k_albers", driver="GPKG")
    grade.to_parquet(f"{pasta_saida}/hex_40k_albers.parquet", compression="zstd")
    with open(f"{pasta_saida}/hex_40k_albers_parametros.json", "w", encoding="utf-8") as f:
        json.dump({"crs_proj4": CRS_ALBERS, "area_ha": AREA_HA, "lado_m": LADO_M,
                   "orientacao": "flat-top", "origem_xy": [X0, Y0],
                   "id": "H{q}_{r}, coordenadas axiais a partir da origem",
                   "limite": caminho_limite.replace("\\", "/").split("/")[-1], "buffer_limite_m": BUFFER_LIMITE_M,
                   "ilhas_extra": ILHAS_EXTRA, "raio_ilhas_m": RAIO_ILHAS_M,
                   "n_celulas": int(len(grade))}, f, ensure_ascii=False, indent=2)
    return grade


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

# O que pode quebrar / como perceber:
# - Arquivo de limite com outro campo de país: "Nenhuma feição com ..." -> ajuste CAMPO_PAIS/VALOR_PAIS.
# - Limite muito simplificado pode deixar de fora ilhas pequenas ou faixas de costa; a margem de 1 km
#   reduz o risco. Confira as ilhas oceânicas (Rocas, Noronha, São Pedro e São Paulo, Trindade) no mapa.
# - Se mudar CRS_ALBERS, LADO_M ou X0/Y0, os IDs mudam: grades com parâmetros diferentes não são compatíveis.
# - GeoParquet exige pyarrow; sem ele, o to_parquet falha com ImportError (o GPKG já terá sido gravado).
