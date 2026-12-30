"""
simular_ocultacao_grade_hex.py

Pergunta: um registro com coordenada OCULTA do iNaturalist (ponto público sorteado
dentro da célula de 0,2° x 0,2° que contém o ponto real) cai no MESMO hexágono que
o ponto real, para hexágonos de diferentes áreas?

Contexto: subsídio à escolha da grade do GT Biodiversidade MapBiomas
(kb/especies_ameacadas.md, D4; kb/ocorrencias/inaturalist.md, §4.5).
Resultado em 15/12/2026 (semente 1): 400 km2 -> 40-43%; 1.000 km2 -> 60-63%; 2.500 km2 -> 73-75%.

Uso:  python simular_ocultacao_grade_hex.py
Requer: Python 3 e numpy (nenhum dado externo).
"""
import numpy as np

# Semente fixa: o resultado é reprodutível
rng = np.random.default_rng(1)
R_TERRA_KM = 6371.0
N_PONTOS = 400_000                  # pontos simulados por latitude
AREAS_KM2 = (400, 1000, 2500)       # 400 km2 = 40 mil ha (proposta em avaliação)
LATITUDES = (-5, -15, -25, -30)     # faixa do Brasil
CELULA_GRAUS = 0.2                  # tamanho da célula de ocultação do iNaturalist


def id_hexagono(x, y, lado):
    """Devolve um identificador do hexágono (pointy-top, lado em km) que contém cada ponto (x, y em km).
    Usa coordenadas axiais/cúbicas com arredondamento padrão."""
    q = (np.sqrt(3) / 3 * x - 1 / 3 * y) / lado
    r = (2 / 3 * y) / lado
    xc, zc = q, r
    yc = -xc - zc
    rx, ry, rz = np.round(xc), np.round(yc), np.round(zc)
    dx, dy, dz = abs(rx - xc), abs(ry - yc), abs(rz - zc)
    # Corrige a coordenada com maior erro de arredondamento, para manter x + y + z = 0
    m1 = (dx > dy) & (dx > dz)
    m2 = (~m1) & (dy > dz)
    rx = np.where(m1, -ry - rz, rx)
    rz = np.where(~m1 & ~m2, -rx - ry, rz)
    return rx.astype(np.int64) * 100_000 + rz.astype(np.int64)


for area in AREAS_KM2:
    # Lado do hexágono regular a partir da área: A = (3*sqrt(3)/2) * lado^2
    lado = np.sqrt(area / (1.5 * np.sqrt(3)))
    resultados = []
    for lat in LATITUDES:
        # 1. Pontos reais uniformes numa faixa de 4° de latitude em torno de 'lat'
        lon_real = rng.uniform(-60, -40, N_PONTOS)
        lat_real = lat + rng.uniform(-2, 2, N_PONTOS)
        # 2. Célula de 0,2° que contém o ponto real (alinhada à grade de graus)
        lon_cel = np.floor(lon_real / CELULA_GRAUS) * CELULA_GRAUS
        lat_cel = np.floor(lat_real / CELULA_GRAUS) * CELULA_GRAUS
        # 3. Ponto público: sorteio uniforme dentro dessa célula (como o iNaturalist faz)
        lon_pub = lon_cel + rng.uniform(0, CELULA_GRAUS, N_PONTOS)
        lat_pub = lat_cel + rng.uniform(0, CELULA_GRAUS, N_PONTOS)
        # 4. Projeção local equirretangular em km (aproximação adequada para distâncias de ~20 km)
        k = np.pi / 180 * R_TERRA_KM
        cos_lat = np.cos(np.radians(lat))
        mesmo = (id_hexagono(lon_real * k * cos_lat, lat_real * k, lado)
                 == id_hexagono(lon_pub * k * cos_lat, lat_pub * k, lado))
        resultados.append(f"lat {lat}: {mesmo.mean():.0%}")
    print(f"hexágono {area} km² (lado {lado:.1f} km): " + "; ".join(resultados))

# O que pode quebrar / limitações:
# - A grade hexagonal simulada não está alinhada a nenhuma grade real do GT; a posição relativa
#   entre hexágonos e células de 0,2° muda o resultado em alguns pontos percentuais.
# - Projeção local aproximada, não equivalente de área (ex.: Albers SIRGAS 2000). Para a decisão
#   final, repetir com a grade real.
# - Se numpy não estiver instalado: ModuleNotFoundError (instalar com pip install numpy).
