# Compara os totais do CSV do país com as tabelas por bioma 11.1a da equipe do módulo.
# Uso: python comparar_tabelas_11_1a.py CSV_PAIS PASTA_TABELAS CSV_FRACOES_DE_BIOMA SAIDA.csv
import sys
import pandas as pd
pd.set_option('display.width', 220, 'display.max_columns', 40, 'display.max_rows', 300)
csv, pasta, fracoes, saida = sys.argv[1:5]
d = pd.read_csv(csv)
B = ['Amazônia', 'Caatinga', 'Cerrado', 'Mata Atlântica', 'Pampa', 'Pantanal']
ANOS = [1985, 2000, 2024, 2025]
t = {k: pd.read_excel(f'{pasta}/brazil-refined-biome-{k}-11.1a.xlsx') for k in ['edges', 'patch', 'fire', 'vegSec']}
# As fisionomias do módulo: 77 já vem somada à savana (4) e 84 à área úmida (11).
GM = {3: 'F', 5: 'F', 6: 'F', 49: 'F', 4: 'S', 11: 'C', 12: 'C', 50: 'C', 29: 'R', 32: 'R'}
for k in t:
    t[k].columns = [int(c) if str(c).isdigit() else c for c in t[k].columns]
    t[k]['g'] = t[k].class_id.map(GM)

def soma(x):  # bioma x ano x fisionomia, em ha
    a = [c for c in ANOS if c in x.columns]
    return x.dropna(subset=['g']).melt(['NAME', 'g'], a, 'ano', 'ha').groupby(['NAME', 'ano', 'g']).ha.sum()

ed, pa, fi, ve = t['edges'], t['patch'], t['fire'], t['vegSec']
val = lambda x: x[x.key == 'value']
ff = fi[fi.theme == 'fireFrequency']
ref = {
    'nat': soma(pa[(pa.key == 'reference') & (pa.patch_size == 5)]),
    'frag50': soma(val(pa)[val(pa).patch_size == 50]),
    'frag100': soma(val(pa)[val(pa).patch_size == 100]),
    'le1000': soma(val(pa)[val(pa).patch_size == 1000]),
    # bordas: soma de todas as idades na mesma distância
    **{f'borda{m}': soma(val(ed)[val(ed).edge_size == m]) for m in (30, 150, 300)},
    'fogo1': soma(val(ff)[val(ff).value >= 1]),
    'sec': soma(val(ve)[val(ve).value >= 1]),
}
# Nosso lado: cada hexágono distribuído entre os biomas pela fração de área (aproximação nas divisas).
fr = pd.read_csv(fracoes).set_index('hex_id')
COL = dict(zip(B, ['amazonia', 'caatinga', 'cerrado', 'mata_atlantica', 'pampa', 'pantanal']))
W = fr[[f'frac_{COL[b]}_2025' for b in B]].set_axis(B, axis=1)
print('Soma das frações de bioma, mín. e máx.:', W.sum(axis=1).min(), W.sum(axis=1).max())
for g in 'FSCR':
    d['le1000_' + g] = d['nat_' + g] - d['frag1000m_' + g] - d['semfrag_' + g]
w = W.loc[d.hex_id].to_numpy()

lin = []
for m, r in ref.items():
    for g in 'FSCR':
        if f'{m}_{g}' not in d:
            continue
        tot = pd.DataFrame(w * d[[f'{m}_{g}']].to_numpy(), columns=B).groupby(d.ano).sum()
        for a in ANOS:
            if m == 'sec' and a == 1985:
                continue
            for b in B:
                lin.append((m, g, a, b, tot.loc[a, b], r.get((b, a, g), 0.0)))
x = pd.DataFrame(lin, columns=['metrica', 'fis', 'ano', 'bioma', 'hex_ha', 'tabela_ha'])
br = x.groupby(['metrica', 'fis', 'ano'], as_index=False)[['hex_ha', 'tabela_ha']].sum().assign(bioma='Brasil')
# Total das três fisionomias: não depende de onde a classe 77 foi posta (S no módulo, C na D11).
z = pd.concat([x, br])
tt = z[z.fis != 'R'].groupby(['metrica', 'ano', 'bioma'], as_index=False)[['hex_ha', 'tabela_ha']].sum().assign(fis='FSC')
z = pd.concat([z, tt])
z['dif_pct'] = (z.hex_ha / z.tabela_ha - 1) * 100
z.to_csv(saida, index=False)
print('\nDiferença %, Brasil');print(z[z.bioma == 'Brasil'].pivot(index=['metrica', 'fis'], columns='ano', values='dif_pct').round(3).to_string())
print('\nDiferença %, F+S+C por bioma')
print(z[z.fis == 'FSC'].pivot(index=['metrica', 'ano'], columns='bioma', values='dif_pct').round(2).to_string())
# A mesma diferença na área nativa é o ruído esperado das divisas; o que passa dela é da métrica.
print('\nPorcentagem da nativa (F+S+C), hexágonos e tabela')
k = z[z.fis == 'FSC'].set_index(['metrica', 'ano', 'bioma'])
n = k.loc['nat']
for c in ['hex_ha', 'tabela_ha']:
    k[c + '_pct'] = [v / n.loc[i[1:], c] * 100 for i, v in k[c].items()]
k['pp'] = k.hex_ha_pct - k.tabela_ha_pct
print(k.pp.unstack('bioma').round(3).to_string())
print(k.hex_ha_pct.unstack('bioma').round(1).to_string())
