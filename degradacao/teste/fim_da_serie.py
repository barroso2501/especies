# Procura efeito do fim da série na vegetação secundária e compara 2024 com 2025 por hexágono.
# Uso: python fim_da_serie.py PASTA_TABELAS_11_1a CSV_METRICAS_D11
import sys
import pandas as pd
pd.set_option('display.width', 220, 'display.max_columns', 40)
v = pd.read_excel(sys.argv[1] + '/brazil-refined-biome-vegSec-11.1a.xlsx')
v.columns = [int(c) if str(c).isdigit() else c for c in v.columns]
A = list(range(2012, 2026))
um = v[(v.key == 'value') & (v.value == 1)]
print('Secundária com 1 ano de idade (entrada nova), mil ha:')
t = um.groupby('NAME')[A].sum(); t.loc['Brasil'] = t.sum(); print((t / 1e3).round(0).astype(int).to_string())
tot = v[(v.key == 'value') & (v.value >= 1)].groupby('NAME')[A].sum(); tot.loc['Brasil'] = tot.sum()
print('\nSecundária total, Mha:'); print((tot / 1e6).round(2).to_string())
r = pd.read_csv(sys.argv[2])
r = r[r.frac_br >= .5]
print('\nMudança 2024 para 2025 por hexágono (pontos; fogo é acumulado):')
for c, g in [('sec_pct', None), ('fogo_pct_F', 'nat_F_ha'), ('nativa_FSC_ha', None)]:
    x = r if g is None else r[r[g] >= 400]
    p = x[x.ano.isin([2024, 2025])].pivot(index='hex_id', columns='ano', values=c).dropna()
    q = (p[2025] - p[2024]) if c != 'nativa_FSC_ha' else (p[2025] / p[2024] - 1) * 100
    b = r.drop_duplicates('hex_id').set_index('hex_id').bioma.reindex(p.index)
    print(c, q.abs().groupby(b).describe(percentiles=[.5, .95])[['50%', '95%', 'max']].round(2).to_string())
