# Confere o CSV da classe 77 e monta a tabela final de métricas de degradação da D11, uma linha por hexágono e ano.
# Uso: python montar_metricas_d11.py CSV_PAIS CSV_77 CSV_AREAS_COL11 PASTA_SAIDA
# Para se alguma conferência falhar: nada é gravado e a mensagem diz qual foi.
import hashlib, json, sys
import numpy as np
import pandas as pd
pais, c77, areas, saida = sys.argv[1:5]
d, h, a = pd.read_csv(pais), pd.read_csv(c77), pd.read_csv(areas)
K = ['hex_id', 'ano']
TOL = 0.05   # ha; tolerância de arredondamento

def exige(ok, texto):
    print(('ok     ' if ok else 'FALHOU ') + texto)
    if not ok: sys.exit(1)

# ----- 1. Conferências -----
caa = d[d.bioma == 'Caatinga']
exige(not h.duplicated(K).any() and set(map(tuple, h[K].values)) == set(map(tuple, caa[K].values)), f'mesmos hexágonos-ano da Caatinga do CSV do país ({len(h)})')
num = h.select_dtypes('number').drop(columns=['sec_77'])
exige(num.notna().all().all() and (num >= 0).all().all(), 'sem vazios nem negativos')
exige(h.sec_77.isna().eq(h.ano == 1985).all(), 'secundária vazia só em 1985')
m = h.merge(a[K + ['c77']], on=K)
dif = (m.nat_77 - m.c77).abs().max()
exige(len(m) == 3 * h.hex_id.nunique() and dif < TOL, f'área da 77 bate com a tabela de cobertura (dif. máx. {dif:.4f} ha; 2024 sem par)')
exige(h.semfogo_77.max() == 0, 'toda a 77 tem dado de fogo')
j = h.merge(d, on=K, suffixes=('', '_p'))
for x in ['nat', 'fogo1', 'fogosoma', 'frag50', 'frag100', 'frag1000m', 'semfrag', 'sec']:
    exc = (j[x + '_77'] - j[x + '_C']).max()
    exige(exc < TOL, f'{x}: 77 não passa do grupo C (excesso máx. {exc:.4f} ha)')
exige((h.fogo1_77 <= h.nat_77 + TOL).all() and (h.sec_77.fillna(0) <= h.nat_77 + TOL).all() and (h.frag100_77 + h.frag1000m_77 + h.semfrag_77 <= h.nat_77 + TOL).all(), 'nenhuma métrica passa da área da 77')

# ----- 2. Tabela final -----
t = d.merge(h[K + ['nat_77', 'fogo1_77', 'fogosoma_77', 'sec_77']], on=K, how='left', validate='one_to_one')
fora = t.bioma != 'Caatinga'
for x in ['nat', 'fogo1', 'fogosoma', 'sec']:
    t.loc[fora & t[f'{x}_C'].notna(), f'{x}_77'] = 0.0               # fora da Caatinga a 77 não ocorre
    t[f'{x}_Csem77'] = (t[f'{x}_C'] - t[f'{x}_77']).clip(lower=0)
div = lambda n, dn: n / dn.where(dn > 1)                             # sem valor se o grupo tem até 1 ha
r = t[['hex_id', 'bioma', 'frac_br', 'ano']].copy()
fsc = t.nat_F + t.nat_S + t.nat_C
r['nativa_FSC_ha'] = fsc
r['sec_pct'] = 100 * div(t[['sec_F', 'sec_S', 'sec_C']].sum(axis=1, min_count=3), fsc)
for g in ['F', 'S', 'C', '77', 'Csem77']:
    r[f'nat_{g}_ha'] = t[f'nat_{g}']
    r[f'fogo_pct_{g}'] = 100 * div(t[f'fogo1_{g}'], t[f'nat_{g}'])   # % do grupo que queimou ao menos uma vez desde 1985
    r[f'fogo_freq_{g}'] = div(t[f'fogosoma_{g}'], t[f'nat_{g}'])     # nº médio de queimas desde 1985
    r[f'sec_pct_{g}'] = 100 * div(t[f'sec_{g}'], t[f'nat_{g}'])
nr = fsc + t.nat_R
soma = lambda p: t[[f'{p}_{g}' for g in 'FSCR']].sum(axis=1)
r['desc_frag100_pct'] = 100 * div(soma('frag100') + soma('semfrag'), nr)   # só descrição
r['desc_frag1000m_pct'] = 100 * div(soma('frag1000m'), nr)                 # só descrição
pc = [c for c in r if '_pct' in c]
exige(len(r) == 87536 and r[pc].max().max() < 100.01, 'tabela final com 87.536 linhas e porcentagens até 100')
r[pc] = r[pc].clip(upper=100)
arq = f'{saida}/metricas_degradacao_d11.csv'
r.round(4).to_csv(arq, index=False)
# Ano decidido para as métricas (Mario, 29/12/2026): 2024. O arquivo completo guarda os quatro anos.
arq24 = f'{saida}/metricas_degradacao_d11_2024.csv'
# Área mínima (Mario, 30/12/2026): fogo e secundária só valem onde o grupo tem 400 ha ou mais. Abaixo disso a célula
# fica VAZIA, o que quer dizer "sem valor utilizável", não zero. As áreas (nat_*_ha) continuam preenchidas.
MIN_GRUPO = 400
f = r[r.ano == 2024].copy()
for g in ['F', 'S', 'C', '77', 'Csem77']:
    f.loc[f[f'nat_{g}_ha'] < MIN_GRUPO, [f'fogo_pct_{g}', f'fogo_freq_{g}', f'sec_pct_{g}']] = np.nan
f.loc[f.nativa_FSC_ha < MIN_GRUPO, ['sec_pct', 'desc_frag100_pct', 'desc_frag1000m_pct']] = np.nan   # mesma regra no total
f.round(4).to_csv(arq24, index=False)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
json.dump({'entradas': {p.split('/')[-1]: sha(p) for p in (pais, c77, areas)}, 'saida': {'metricas_degradacao_d11.csv': sha(arq), 'metricas_degradacao_d11_2024.csv': sha(arq24)},
           'area_minima_grupo_ha': MIN_GRUPO, 'pandas': pd.__version__, 'numpy': np.__version__}, open(f'{saida}/proveniencia_metricas_d11.json', 'w'), indent=1)

# ----- 3. Resumo da Caatinga -----
z = t[t.bioma == 'Caatinga'].groupby('ano')
o = pd.DataFrame({f'{n}_{g}': f(z, g) for g in ['F', 'S', '77', 'Csem77'] for n, f in {
    'Mha': lambda z, g: z[f'nat_{g}'].sum() / 1e6, 'fogo%': lambda z, g: 100 * z[f'fogo1_{g}'].sum() / z[f'nat_{g}'].sum(),
    'freq': lambda z, g: z[f'fogosoma_{g}'].sum() / z[f'nat_{g}'].sum(), 'sec%': lambda z, g: 100 * z[f'sec_{g}'].sum() / z[f'nat_{g}'].sum()}.items()})
print(o.round(3).T.to_string())
q = t[(t.bioma == 'Caatinga') & (t.nat_77 > 0)].groupby('ano').nat_77
print(q.agg(['count', lambda v: (v >= 400).sum(), lambda v: v.nlargest(20).sum() / v.sum()]))
