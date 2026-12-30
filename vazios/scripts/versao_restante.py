"""versao_restante.py - comparação entre a versão anterior (perda relativa) e a ADOTADA pelo Mario em 30/12/2026 (D14): mede "perdido" pelo que RESTA de nativa, não pela fração perdida desde 1985.
Uso: python versao_restante.py <pasta_do_projeto> <pasta_dados_vazios> <pasta_figuras>   Lê a versão anterior guardada em <pasta_figuras>/historico_perda_relativa/. Requer: pandas, geopandas, matplotlib."""
import sys, json, hashlib, numpy as np, pandas as pd, geopandas as gpd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
P, D, S = sys.argv[1:4]; arq = f'{S}/historico_perda_relativa/hexagonos_coleta_perda.csv'; d = pd.read_csv(arq); assert len(d) == 21851
NOME = {'c1': '1. Convertido sem registro', 'c2': '2. Conhecimento anterior a 1985', 'c3': '3. Perdido sem registro', 'c4b': '4. Primeiros registros em 1985–1999', 'c5': '5. Bem amostrado desde 2000',
        'c6': '6. Vazio com potencial de coleta', 'c7': '7. Registrado antes da perda', 'c8': '8. Vazio em conversão', 'g': 'À parte: perdeu 30% ou mais, sem coleta, ainda acima do corte'}
# 1. Classes pelo que resta. R = corte de nativa restante (%); mx = eventos aceitos como "sem registro" (0 é o decidido, D13); pmin = perda mínima em pontos
def classes(R=30, fim=2024, mx=0, pmin=0):
    nat, n85 = d[f'pct{fim}'], d.pct1985; jan = d.n_85_99 + d.n_00_25
    cv = n85 <= R                                         # já convertido em 1985: mesmo corte usado no fim
    pe = (n85 > R) & (nat <= R) & (n85 - nat >= pmin)     # perdido: estava acima do corte em 1985 e terminou nele ou abaixo
    l1, l2 = d.nat1985 - d.nat2000, d.nat2000 - d[f'nat{fim}']; rel = 100 * (1 - d[f'nat{fim}'] / d.nat1985.where(d.nat1985 > 0))
    ant = np.where(l1 >= l2, d.n_ate84 > mx, d.n_ate84 + d.n_85_99 > mx)       # registro anterior ao período em que se perdeu mais
    return pd.DataFrame({'c1': cv & (d.n_ate84 <= mx), 'c2': d.n_ate84 > mx, 'c3': pe & (jan <= mx), 'c4b': (d.n_85_99 > mx) & (d.n_ate84 <= mx), 'c5': d.cob_00_25 >= .7,
        'c6': (nat >= 50) & (d.n <= mx),                                       # potencial: só o que resta importa, então não se exclui quem perdeu muito
        'c7': pe & ant, 'c8': (jan <= mx) & (nat > R) & (n85 > R) & (l2 >= .1 * d.nat2000),
        'g': (jan <= mx) & (n85 > R) & (nat > R) & (rel >= 30)})
N = classes(); K = list(NOME)
atual = {k: d[k].astype(bool) for k in K if k != 'g'}
bio = sorted(d.bioma.unique()); linhas = []
for v, src in (('atual', atual), ('restante 30%', {k: N[k] for k in K})):
    for k, m in src.items():
        x = d[m]; linhas.append({'versao': v, 'classe': NOME[k], 'hexagonos': len(x), 'mil_km2': x.ter2024.sum()/1e5, 'nativa_1985_mil_km2': x.nat1985.sum()/1e5, 'nativa_2024_mil_km2': x.nat2024.sum()/1e5} | {b: int((x.bioma == b).sum()) for b in bio})
t = pd.DataFrame(linhas).round(1); t.to_csv(f'{D}/restante_comparacao.csv', index=False, encoding='utf-8-sig'); print(t.to_string())
# 2. Sensibilidade
ALT = {'30% (proposta)': {}, 'resta 20% ou menos': {'R': 20}, 'resta 40% ou menos': {'R': 40}, 'fim em 2025': {'fim': 2025}, 'perda mínima de 10 pontos': {'pmin': 10}, 'perda mínima de 20 pontos': {'pmin': 20}, 'até 4 eventos (D13)': {'mx': 4}}
s = pd.DataFrame({a: classes(**k).sum() for a, k in ALT.items()}).rename(index=NOME); s.to_csv(f'{D}/restante_sensibilidade.csv', encoding='utf-8-sig'); print(s.T.to_string())
# 3. O que aconteceu com a classe 3 atual e o que a proposta traz
a, p = atual['c3'], d.pct2024; print('classe 3 atual por restante:', pd.cut(p[a], [-1, 20, 30, 50, 101]).value_counts(sort=False).to_dict()); print('nas duas', (a & N.c3).sum(), '| só atual', (a & ~N.c3).sum(), '| só proposta', (N.c3 & ~a).sum())
print('só atual com 20-30% em 1985:', (a & ~N.c3 & (d.pct1985 <= 30)).sum(), '| nunca registrados na classe 3 proposta:', (N.c3 & (d.n == 0)).sum(), '| proposta c3 e c8 juntas', (N.c3 & N.c8).sum(), '| à parte e c8', (N.g & N.c8).sum())
print(pd.Series({q: ((d.pct1985-d.pct2024)[N.c3]).quantile(q) for q in (.05, .25, .5)})); print(d[N.c3].groupby(['nm_dominio', 'bioma']).size().sort_values(ascending=False).head(6))
d[['hex_id']].join(N.rename(columns=lambda c: 'restante_' + c)).to_csv(f'{D}/hexagonos_restante.csv', index=False)
# 4. Mapas lado a lado das classes que mudam
m = gpd.read_parquet(f'{P}/biomas_2025/grade_regenerada/hex_40k_albers.parquet')[['hex_id', 'geometry']]; m = d[['hex_id', 'bioma']].merge(m, on='hex_id', validate='1:1'); m = gpd.GeoDataFrame(m, geometry='geometry')
u = m[['bioma', 'geometry']].copy(); u['geometry'] = u.buffer(20); u = u.dissolve('bioma'); mil = lambda v: f'{v:,}'.replace(',', '.')
fig, ax = plt.subplots(2, 4, figsize=(15, 8), dpi=150)
for j, k in enumerate(('c1', 'c3', 'c7', 'c8')):
    for i, (rot, v) in enumerate((('versão anterior', atual[k]), ('adotada, pelo que resta', N[k]))):
        z = v.to_numpy(); e = ax[i, j]; m.plot(ax=e, color='#e6e6e6', lw=0, rasterized=True)
        if z.any(): m[z].plot(ax=e, color='#2370cd' if k == 'c7' else '#b8481a', lw=0, rasterized=True)
        u.boundary.plot(ax=e, color='#555', lw=.4); e.set_axis_off(); e.set_title(f'{NOME[k]}\n{rot}: {mil(int(z.sum()))} hexágonos', loc='left', fontsize=10.5)
fig.subplots_adjust(wspace=.02, hspace=.32); fig.savefig(f'{S}/comparacao_restante.png', facecolor='white', bbox_inches='tight', pad_inches=.15)
json.dump({'entrada_sha256': hashlib.sha256(open(arq, 'rb').read()).hexdigest(), 'corte_restante': 30, 'pandas': pd.__version__}, open(f'{D}/proveniencia_restante.json', 'w'), indent=1)
# O que pode quebrar: arquivo de hexágonos de outra versão: o assert para o script, ou o hash em proveniencia_restante.json fica diferente.
