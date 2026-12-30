# Quanto da borda (150 m) fica sem explicação quando a D11 usa só % de nativa, fogo e vegetação secundária (2024).
# Regressão linear sobre postos, dentro de cada bioma. Uso: python perda_sem_borda.py CSV_PAIS
import sys
import numpy as np
import pandas as pd
d = pd.read_csv(sys.argv[1])
d = d[(d.ano == 2024) & (d.frac_br >= .5)]
s = lambda k: sum(d[f'{k}_{g}'] for g in 'FSC')
nat = s('nat')
x = pd.DataFrame({'bioma': d.bioma, 'nat_ha': nat, 'nativa': nat / d.frac_br, 'borda': s('borda150') / nat, 'fogo': s('fogosoma') / nat,
                  'sec': s('sec') / nat, 'frag': (s('frag100') + s('semfrag')) / nat})
x = x[x.nat_ha >= 400]
def r2(g, cols):
    r = g[cols + ['borda']].rank().to_numpy()
    A = np.column_stack([np.ones(len(r)), r[:, :-1]]); y = r[:, -1]
    e = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
    return 1 - e.var() / y.var()
for b, g in x.groupby('bioma'):
    if len(g) < 100: continue
    print(f"{b:15s} n={len(g):6d}  R2 nativa={r2(g,['nativa']):.2f}  +fogo+sec={r2(g,['nativa','fogo','sec']):.2f}  +fragmento={r2(g,['nativa','fogo','sec','frag']):.2f}")
