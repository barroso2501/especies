"""figuras_vazios.py - mapa dos tipos de vazio, mapa da conversão nos vazios e gráfico dos domínios.
Uso: python figuras_vazios.py <pasta_do_projeto> <pasta_dados_vazios> <pasta_saida>   Requer: geopandas, pyarrow, matplotlib. Rode antes vazios_por_ambiente.py."""
import sys, textwrap, geopandas as gpd, pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
P, D, S = sys.argv[1:4]
# 1. Junta a geometria da grade com a classificação
g = gpd.read_parquet(f'{P}/biomas_2025/grade_regenerada/hex_40k_albers.parquet')[['hex_id', 'geometry']]
m = g.merge(pd.read_csv(f'{D}/hexagonos_vazios.csv'), on='hex_id', validate='1:1'); assert len(m) == 21852, len(m)
u = m[['bioma', 'geometry']].copy(); u['geometry'] = u.buffer(20); bio = u.dissolve('bioma')      # 20 m fecham as frestas entre hexágonos
def mapa(a, cores, chave, tit):
    for k, c in cores.items(): m[chave == k].plot(ax=a, color=c, lw=0, rasterized=True)
    bio.boundary.plot(ax=a, color='#333', lw=.6); a.set_axis_off(); a.set_title(tit, loc='left', fontsize=12.5)
    a.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=c) for c in cores.values()], labels=list(cores), loc='upper left', bbox_to_anchor=(0, .02), fontsize=9.5, frameon=False)
fig, ax = plt.subplots(1, 2, figsize=(13, 6.6), dpi=170)
# 2. Painel esquerdo: laranja = vazio (três tipos), azul = não vazio
rot = {'sem registro': 'vazio: sem registro válido', 'pouco coletado': 'vazio: 1 a 19 eventos', 'pouca coleta desde 2000': 'vazio: 20 ou mais, mas menos de 20 desde 2000',
       'coleta recente, incompleto': 'não vazio, cobertura abaixo de 0,7', 'coleta recente, padronizável': 'não vazio, cobertura de 0,7 ou mais'}
mapa(ax[0], dict(zip(rot.values(), ['#8a2f00', '#e8702a', '#f7c49b', '#b6d5f8', '#2370cd'])), m.tipo.map(rot), 'Tipos de vazio de conhecimento (plantas nativas)')
# 3. Painel direito: só os vazios, pela parte da terra já convertida; cinza = não vazio
cl = pd.cut(m.convertido_pct, [-1, 20, 40, 60, 80, 101], labels=['até 20% convertido', '20 a 40%', '40 a 60%', '60 a 80%', 'mais de 80%']).astype(str)
cl[~m.vazio] = 'não é vazio'
mapa(ax[1], dict(zip(['não é vazio', 'até 20% convertido', '20 a 40%', '40 a 60%', '60 a 80%', 'mais de 80%'], ['#e3e3e3', '#dcd6f7', '#b3a5ee', '#8a73e0', '#5b3fc4', '#2b1670'])), cl, 'Vazios: parte da terra convertida até 2024')
fig.savefig(f'{S}/mapa_vazios_conversao.png', facecolor='white', bbox_inches='tight', pad_inches=.15)
# 4. Domínios: quanto é vazio (x), quanto do vazio foi convertido (y), área de vazio (tamanho)
d = pd.read_csv(f'{D}/vazios_por_dominio.csv').dropna(subset=['convertido_pct_vazios'])
alvo = (d.vazio_pct_area >= 50) & (d.convertido_pct_vazios >= 50)
fig, a = plt.subplots(figsize=(10.5, 6.6), dpi=170)
a.axhspan(50, 100, xmin=50/104, color='#fdf0e6', zorder=0)
for s, c in ((~alvo, '#9aa7b5'), (alvo, '#d9571a')): a.scatter(d.vazio_pct_area[s], d.convertido_pct_vazios[s], s=d.vazio_km2[s] / 500 + 12, c=c, alpha=.8, edgecolor='white', lw=1)
NOMES = {'Savanas Tropicais dos Planaltos Meridionais do Brasil Central': ('Planaltos Meridionais (Cerrado)', 'left', 18, 0), 'Floresta Semidecidual do Oeste Meridional': ('Semidecidual do Oeste Meridional (Mata Atlântica)', 'left', 12, 0),
  'Savanas Tropicais dos Planaltos do Brasil Central': ('Planaltos do Brasil Central (Cerrado)', 'right', -12, 6), 'Savanas Tropicais das Depressões do Brasil Central': ('Depressões do Brasil Central (Cerrado)', 'left', 12, 6),
  'Estepes Subtropicais dos Planaltos e Depressões da Bacia Sedimentar do Paraná': ('Bacia do Paraná (Pampa)', 'right', -9, -12), 'Savanas Tropicais da Depressão e Patamares do Alto e Médio São Francisco': ('São Francisco (Cerrado)', 'left', -6, 14),
  'Floresta Estacional da Amazônia Sul-Ocidental': ('Estacional Sul-Ocidental (Amazônia)', 'center', 0, -13), 'Floresta Densa da Amazônia Centro-Ocidental': ('Densa Centro-Ocidental (Amazônia)', 'right', -20, 4),
  'Floresta Semidecidual do Sudeste Central': ('Semidecidual do Sudeste Central (Mata Atlântica)', 'center', -48, 17), 'Savanas Tropicais dos Chapadões Ocidentais do Brasil Central': ('Chapadões Ocidentais (Cerrado)', 'right', -9, 2)}
for _, l in d[d.nm_dominio.isin(NOMES)].iterrows():
    t, ha, dx, dy = NOMES[l.nm_dominio]; a.annotate(t, (l.vazio_pct_area, l.convertido_pct_vazios), (dx, dy), textcoords='offset points', ha=ha, va='center', fontsize=9, color='#222')
a.set(xlim=(0, 104), ylim=(-3, 100), xlabel='Parte da área do domínio que é vazio de conhecimento (%)', ylabel='Parte da terra dos vazios convertida até 2024 (%)')
a.spines[['top', 'right']].set_visible(False); a.grid(color='#ececec', lw=.7); a.set_axisbelow(True)
a.set_title('Sete domínios são vazios na maior parte da área e têm mais da metade dessa terra convertida', loc='left', fontsize=12)
for v in (50000, 300000): a.scatter([], [], s=v / 500 + 12, c='#9aa7b5', label=f'{v:,} km² de vazio'.replace(',', '.'))
a.legend(loc='upper left', frameon=False, fontsize=9, labelspacing=1.4)
fig.savefig(f'{S}/dominios_vazio_conversao.png', facecolor='white', bbox_inches='tight', pad_inches=.15)
assert alvo.sum() == 7, 'o título do gráfico diz sete domínios'
# O que pode quebrar: mudar os limites de vazio muda o título do gráfico; o último assert avisa.
