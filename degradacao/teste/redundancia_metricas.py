# Mede quanto as métricas de degradação repetem a % de vegetação nativa e umas às outras, por bioma (2024).
# Uso: python redundancia_metricas.py CSV_PAIS
import sys
import pandas as pd
pd.set_option('display.width', 220, 'display.max_columns', 40)
d = pd.read_csv(sys.argv[1])

def rho(a, b):  # Spearman = Pearson dos postos, só nos pares com valor nas duas
    v = a.notna() & b.notna()
    return a[v].rank().corr(b[v].rank())

s = lambda k, G='FSC': sum(d[f'{k}_{g}'] for g in G)
nat = s('nat')
p = pd.DataFrame({'hex_id': d.hex_id, 'bioma': d.bioma, 'ano': d.ano, 'frac_br': d.frac_br, 'nat': nat})
p['nativa'] = nat / (40000 * d.frac_br) * 100          # % da área brasileira do hexágono (inclui água)
p['frag50'] = (s('frag50') + s('semfrag')) / nat * 100  # semfrag = fragmentos < 0,5 ha
p['frag100'] = (s('frag100') + s('semfrag')) / nat * 100
p['frag1000m'] = s('frag1000m') / nat * 100
for m in (30, 150, 300):
    p[f'borda{m}'] = s(f'borda{m}') / nat * 100
p['fogoF'] = (d.fogo1_F / d.nat_F * 100).where(d.nat_F >= 400)      # denominador mínimo de 400 ha
sc = s('nat', 'SC')
p['fogoSC'] = (s('fogosoma', 'SC') / sc).where(sc >= 400)
p['sec'] = s('sec') / nat * 100
M = ['frag50', 'frag100', 'frag1000m', 'borda30', 'borda150', 'borda300', 'fogoF', 'fogoSC', 'sec']
for a in (1985, 2000, 2024):
    x = p[(p.ano == a) & (p.frac_br >= .5)]
    print(a, 'hexágonos com frac_br >= 0,5:', len(x), '| nativa < 400 ha:', (x.nat < 400).sum(), '| nativa < 2.000 ha:', (x.nat < 2000).sum())
x = p[(p.ano == 2024) & (p.frac_br >= .5) & (p.nat >= 400)]
B = [b for b in x.bioma.unique() if (x.bioma == b).sum() > 100]
print('\nn', x.bioma.value_counts().to_dict())
print('\nSpearman com % de nativa'); print(pd.DataFrame({b: {m: rho(x[x.bioma == b][m], x[x.bioma == b].nativa) for m in M} for b in B}).round(2))
print('\nSpearman entre métricas')
for i, j in [('frag50', 'frag100'), ('frag100', 'frag1000m'), ('frag100', 'borda150'), ('frag1000m', 'borda150'), ('borda30', 'borda150'), ('borda150', 'borda300'), ('fogoF', 'fogoSC'), ('sec', 'borda150')]:
    print(i, j, {b: round(float(rho(x[x.bioma == b][i], x[x.bioma == b][j])), 2) for b in B})
print('\nMediana'); print(x.groupby('bioma')[M + ['nativa']].median().round(1))
print('\nn com valor', x.groupby('bioma')[['fogoF', 'fogoSC']].count().T)
print('\n% de hexágonos com borda150 = 0 / > 90'); print(x.groupby('bioma').borda150.agg([lambda v: (v == 0).mean() * 100, lambda v: (v > 90).mean() * 100]).round(1))
sf = s('semfrag', 'FSCR') / s('nat', 'FSCR') * 100
print('\nsemfrag: % nacional por ano'); print((s('semfrag', 'FSCR').groupby(d.ano).sum() / s('nat', 'FSCR').groupby(d.ano).sum() * 100).round(3))
print('hex-anos com semfrag > 1% da nativa (nativa >= 400 ha):', ((sf > 1) & (nat >= 400)).sum(), 'máx.', sf[nat >= 400].max())
print('fogosoma/fogo1 acima do nº de anos:', sum(((d[f'fogosoma_{g}'] > d[f'fogo1_{g}'] * (d.ano - 1984) + .01)).sum() for g in 'FSC'))
c = d[(d.bioma == 'Caatinga') & (d.ano == 2025)]; print('C na Caatinga 2025 (hex dominante):', c.nat_C.sum())
