"""figura_duas_bases.py - mapas lado a lado: eventos de plantas nativas (base _6) e % de vegetação nativa em 2024, por hexágono.
Uso: python figura_duas_bases.py <pasta_do_projeto> <saida.png>   Requer: geopandas, pyarrow, matplotlib."""
import sys, geopandas as gpd, pandas as pd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
P, saida = sys.argv[1:3]
# 1. Junta as três tabelas pela chave hex_id
g = gpd.read_parquet(f'{P}/biomas_2025/grade_regenerada/hex_40k_albers.parquet')
o = pd.read_parquet(f'{P}/d10_base6/mapas/mapa_flora_integrada_base6_por_hex.parquet')[['hex_id', 'n']]
p = pd.read_csv(f'{P}/colecao11/dados/perfil_hexagonos.csv'); p = p[p.ano == 2024][['hex_id', 'nativa_pct']]
m = g.merge(o, on='hex_id').merge(p, on='hex_id'); assert len(m) == 21884
b = pd.read_parquet(f'{P}/biomas_2025/dados/hex_biomas_2019_2025.parquet')[['hex_id', 'bioma_2025']]
m = m.merge(b, on='hex_id'); m = m[(m.frac_brasil > 0) & (m.bioma_2025 != 'Ilhas Oceânicas') & m.bioma_2025.notna()]
# margem de 20 m fecha as frestas de arredondamento entre colunas de hexágonos antes de unir por bioma
u = m.copy(); u['geometry'] = u.buffer(20); bio = u.dissolve('bioma_2025')
# 2. Desenha os dois painéis com classes discretas; cinza = zero evento ou sem dado
fig, ax = plt.subplots(1, 2, figsize=(13, 6.6), dpi=170)
def painel(a, col, lim, cores, rot, tit, zero):
    cm, nm = ListedColormap(cores), BoundaryNorm(lim, len(cores))
    m[zero].plot(ax=a, color='#d9d9d9', lw=0, rasterized=True)
    v = m[~zero]; v.plot(ax=a, color=cm(nm(v[col])), lw=0, rasterized=True)
    bio.boundary.plot(ax=a, color='#333', lw=.6)
    a.set_title(tit, loc='left', fontsize=12.5); a.set_axis_off()
    a.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=c) for c in ['#d9d9d9']+cores], labels=rot, loc='lower left', fontsize=9.5, frameon=False, bbox_to_anchor=(0, 0))
painel(ax[0], 'n', [1, 20, 100, 500, 1e9], ['#c6dbef', '#6baed6', '#2171b5', '#08306b'],
       ['zero na base', '1 a 19', '20 a 99', '100 a 499', '500 ou mais'], 'Plantas: eventos de espécies nativas', m.n == 0)
painel(ax[1], 'nativa_pct', [0, 20, 40, 60, 80, 100.1], ['#f6e8c3', '#c7e5b4', '#7fbf7b', '#3a924a', '#00441b'],
       ['sem dado', 'até 20%', '20 a 40%', '40 a 60%', '60 a 80%', 'mais de 80%'], 'Ambiente: vegetação nativa em 2024 (% da área terrestre)', m.nativa_pct.isna())
fig.savefig(saida, facecolor='white', bbox_inches='tight', pad_inches=.15)
# O que pode quebrar: se uma tabela perder hexágonos, o assert para o script.
