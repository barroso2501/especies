# Mede o efeito da área mínima do grupo no hexágono: o que fica fora e se o resultado muda com cortes vizinhos (2024).
# Uso: python area_minima_grupo.py METRICAS_D11_COMPLETA.csv SAIDA.csv
import sys
import pandas as pd
pd.set_option('display.width', 230, 'display.max_columns', 40, 'display.max_rows', 200)
r = pd.read_csv(sys.argv[1])
x = r[r.ano == 2024]
CORTES = [100, 200, 400, 800, 1200]
G = {'F': 'fogo_pct_F', 'S': 'fogo_freq_S', 'C': 'fogo_freq_C', '77': 'fogo_freq_77', 'Csem77': 'fogo_freq_Csem77'}
lin = []
for b, z in x.groupby('bioma'):
    if len(z) < 100: continue
    for g, fogo in G.items():
        if g in ('77', 'Csem77') and b != 'Caatinga': continue
        n = z[f'nat_{g}_ha']
        base = z[n > 1]                       # grupo presente (mais de 1 ha)
        if len(base) == 0: continue
        for c in CORTES:
            k = base[base[f'nat_{g}_ha'] >= c]
            lin.append(dict(bioma=b, grupo=g, corte=c, hex_presentes=len(base), hex_ficam=len(k), hex_fora_pct=100 * (1 - len(k) / len(base)),
                            area_fora_pct=100 * (1 - k[f'nat_{g}_ha'].sum() / base[f'nat_{g}_ha'].sum()),
                            fogo_mediana=k[fogo].median(), fogo_p90=k[fogo].quantile(.9), sec_mediana=k[f'sec_pct_{g}'].median(), sec_p90=k[f'sec_pct_{g}'].quantile(.9)))
o = pd.DataFrame(lin); o.round(3).to_csv(sys.argv[2], index=False)
print(o[o.corte == 400].round(2).to_string(index=False))
print('\nMedianas por corte'); print(o.pivot(index=['bioma', 'grupo'], columns='corte', values=['hex_ficam', 'fogo_mediana', 'sec_mediana']).round(2).to_string())
# Instabilidade: quanto a porcentagem de secundária muda de 2024 para 2025, por faixa de área do grupo.
print('\nMudança 2024-2025 da % secundária (pontos, em módulo): mediana e percentil 95 por faixa de área')
p = r[r.ano == 2024].merge(r[r.ano == 2025], on='hex_id', suffixes=('', '_25'))
for g in ['F', 'S', 'C']:
    q = p[p[f'nat_{g}_ha'] > 1]
    f = pd.cut(q[f'nat_{g}_ha'], [1, 100, 200, 400, 800, 1200, 1e9])
    print(g, (q[f'sec_pct_{g}'] - q[f'sec_pct_{g}_25']).abs().groupby(f, observed=True).quantile([.5, .95]).unstack().round(2).T.to_string())
print('\nHexágonos com nativa_FSC < 400 ha:', x[x.nativa_FSC_ha < 400].groupby('bioma').size().to_dict(), '| com frac_br < 0,5:', ((x.nativa_FSC_ha < 400) & (x.frac_br < .5)).sum())
