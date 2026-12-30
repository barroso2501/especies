"""figuras_1985_2025.py - oito mapas (um por classe combinada com o Mario) e um mapa-síntese com classes que não se sobrepõem.
Uso: python figuras_1985_2025.py <pasta_do_projeto> <pasta_dados_vazios> <pasta_saida>   Rode antes coleta_e_perda_1985_2025.py. Requer: geopandas, matplotlib."""
import sys, geopandas as gpd, pandas as pd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
P, D, S = sys.argv[1:4]
m = gpd.read_parquet(f'{P}/biomas_2025/grade_regenerada/hex_40k_albers.parquet')[['hex_id', 'geometry']].merge(pd.read_csv(f'{D}/hexagonos_coleta_perda.csv'), on='hex_id', validate='1:1'); assert len(m) == 21851
u = m[['bioma', 'geometry']].copy(); u['geometry'] = u.buffer(20); bio = u.dissolve('bioma')      # 20 m fecham as frestas entre hexágonos
mil = lambda v: f'{v:,.0f}'.replace(',', '.')
# 1. Um painel por classe. Laranja = perda ou falta; azul = conhecimento; verde = potencial
CL = [('c1', '1. Convertido sem registro', 'até 30% em 1985, sem coleta até 1984', '#b8481a'), ('c2', '2. Conhecimento anterior a 1985', 'algum registro até 1984', '#2370cd'),
      ('c3', '3. Perdido sem registro', 'restam até 30%, sem coleta em 1985–2025', '#b8481a'), ('c4b', '4. Primeiros registros em 1985–1999', 'sem registro anterior', '#2370cd'),
      ('c5', '5. Bem amostrado desde 2000', 'cobertura amostral de 0,7 ou mais', '#2370cd'), ('c6', '6. Vazio com potencial de coleta', 'nativa em metade ou mais, sem registro', '#008a17'),
      ('c7', '7. Registrado antes da perda', 'coleta anterior ao período de maior perda', '#2370cd'), ('c8', '8. Vazio em conversão', 'sem coleta, perdendo, ainda acima de 30%', '#b8481a')]
fig, ax = plt.subplots(2, 4, figsize=(15, 8.6), dpi=170)
for a, (c, t, sub, cor) in zip(ax.flat, CL):
    m[~m[c]].plot(ax=a, color='#e6e6e6', lw=0, rasterized=True); m[m[c]].plot(ax=a, color=cor, lw=0, rasterized=True); bio.boundary.plot(ax=a, color='#555', lw=.4); a.set_axis_off()
    a.set_title(f'{t}\n', loc='left', fontsize=11.5, fontweight='bold'); a.text(0, 1.015, f'{sub}\n{mil(m[c].sum())} hexágonos, {mil(m.ter2024[m[c]].sum()/1e5)} mil km²', transform=a.transAxes, fontsize=9, color='#444', va='bottom')
    a.title.set_position((0, 1)); a.title.set_y(1.06)
fig.subplots_adjust(wspace=.02, hspace=.3); fig.savefig(f'{S}/oito_classes_1985_2025.png', facecolor='white', bbox_inches='tight', pad_inches=.15)
# 2. Síntese: cada hexágono em uma só cor
N = {'01': ('convertido em 1985, nenhum registro', '#111111'), '02': ('convertido em 1985, algum registro', '#9a9a9a'), '03': ('perdido, sem coleta no período', '#7d1010'), '04': ('perdido, coleta rala', '#d9604c'),
     '05': ('perda grande, ainda acima de 30%, sem coleta', '#e08a00'), '06': ('perda grande, ainda acima de 30%, coleta rala', '#fbd9a5'), '07': ('sem perda grande, nenhum registro', '#0b6b2b'),
     '08': ('sem perda grande, só registro antigo ou sem data', '#54b36a'), '09': ('sem perda grande, coleta rala', '#cfe8cf'), '10': ('bem amostrado desde 2000', '#2370cd')}
fig, a = plt.subplots(figsize=(8.6, 8), dpi=170)
for k, (r, c) in N.items(): m[m.classe.str[:2] == k].plot(ax=a, color=c, lw=0, rasterized=True)
bio.boundary.plot(ax=a, color='#333', lw=.6); a.set_axis_off()
a.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=c) for _, c in N.values()], labels=[f'{r} ({mil((m.classe.str[:2] == k).sum())})' for k, (r, _) in N.items()], loc='upper left', bbox_to_anchor=(0, .02), ncol=2, fontsize=9, frameon=False)
fig.savefig(f'{S}/sintese_1985_2025.png', facecolor='white', bbox_inches='tight', pad_inches=.15)
# O que pode quebrar: arquivo de hexágonos de outra versão: o assert de 21.851 para o script.
