"""coleta_e_perda_1985_2025.py - cruza a história da coleta de plantas nativas com a trajetória da vegetação nativa, por hexágono,
e mede as oito classes combinadas com o Mario em 30/12/2026 (as classes são dele; os cortes são proposta, passo 0). Descrição, sem teste de hipótese.
Uso: python coleta_e_perda_1985_2025.py <pasta_do_projeto> <pasta_saida>     Requer: pandas, numpy, pyarrow, duckdb."""
import sys, json, hashlib, platform, duckdb, numpy as np, pandas as pd
P, S = sys.argv[1:3]
# 0. Decidido pelo Mario (30/12/2026): sem registro = zero evento (mx=0 no passo 5); 'até 4' sai ao lado como sensibilidade.
#    Decidido por ele no mesmo dia (D14): "perdido" = RESTA 30% ou menos de nativa em 2024. A versão anterior, por perda relativa, está em historico_perda_relativa/.
#    POT e COB são propostos, não decididos; os vizinhos são testados no passo 6
RESTA, PERDA, POT, COB, FIM, SEMENTE = 30, 30, 50, .7, 2024, 20261230
#  RESTA: 30% ou menos em 1985 = já convertido; acima disso em 1985 e 30% ou menos no fim = perdido
#  PERDA: perdeu 30% ou mais da área nativa de 1985, mas ainda tem mais que RESTA = grupo à parte
#  POT: 50% ou mais de nativa hoje = potencial para coleta | COB: cobertura amostral mínima, a mesma fórmula da D10
F = {'eventos': 'familias_especies/base_6/ocorrencias_flora_integrada_6.parquet', 'dominio': 'd10_base6/representatividade/hex_dominio_padronizavel.parquet',
     'uso': 'colecao11/dados/perfil_hexagonos.csv'}
A = {k: f'{P}/{v}' for k, v in F.items()}; con = duckdb.connect(); W = "WHERE em_analise AND origem='nativa'"

# 1. Eventos por período. 2000 entra no período recente; 2026 fica fora da janela; sem ano fica à parte
ev = con.sql(f"""SELECT hex_id, count(*) n, count(*) FILTER (ano<1985) n_ate84, count(*) FILTER (ano BETWEEN 1985 AND 1999) n_85_99,
  count(*) FILTER (ano BETWEEN 2000 AND 2025) n_00_25, count(*) FILTER (ano IS NULL OR ano>2025) n_fora FROM '{A['eventos']}' {W} GROUP BY 1""").df()
# 2. Cobertura amostral só com 2000-2025, até o dobro dos eventos, exigindo 20 eventos e 10 espécies (regra da D10; Chao et al. 2014)
f = con.sql(f"""WITH s AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM '{A['eventos']}' {W} AND nome_aceito_ffb IS NOT NULL AND ano BETWEEN 2000 AND 2025 GROUP BY 1,2)
  SELECT hex_id, sum(f)::DOUBLE m, count(*) s, sum((f=1)::INT)::DOUBLE f1, sum((f=2)::INT)::DOUBLE f2 FROM s GROUP BY 1""").df()
with np.errstate(divide='ignore', invalid='ignore'):
    a = np.where(f.f2 > 0, (f.m-1)*f.f1/((f.m-1)*f.f1+2*f.f2), (f.m-1)*(f.f1-1)/((f.m-1)*(f.f1-1)+2)); a = np.clip(np.nan_to_num(a, nan=0.), 0, 1)
    f['cob_00_25'] = np.where((f.m >= 20) & (f.s >= 10), np.clip(1-(f.f1/f.m)*a**(f.m+1), 0, 1), np.nan)
# 3. Junta tudo. Universo: bioma continental e terra em 1985 e 2024
d = pd.read_parquet(A['dominio'])[['hex_id', 'q', 'r', 'bioma', 'cd_dominio', 'nm_dominio']]; assert len(d) == 21864
d = d.merge(ev, on='hex_id', how='left', validate='1:1').merge(f[['hex_id', 'cob_00_25']], on='hex_id', how='left', validate='1:1')
c = ['n', 'n_ate84', 'n_85_99', 'n_00_25', 'n_fora']; d[c] = d[c].fillna(0).astype(int)
u = pd.read_csv(A['uso'])
for y in (1985, 2000, 2024, 2025):
    t = u[u.ano == y].set_index('hex_id'); d[f'nat{y}'] = d.hex_id.map(t.nativa_ha); d[f'ter{y}'] = d.hex_id.map(t.terrestre_ha); d[f'pct{y}'] = 100*d[f'nat{y}']/d[f'ter{y}'].where(d[f'ter{y}'] > 0)
d = d[(d.ter1985 > 0) & (d.ter2024 > 0)].copy()

# 4. Dois eixos, cada um com categorias que não se sobrepõem
def perda(d, fim=FIM): return 100*(1-d[f'nat{fim}']/d.nat1985.where(d.nat1985 > 0)).fillna(0)
def trajetoria(d, R=RESTA, fim=FIM):
    return np.select([d.pct1985 <= R, d[f'pct{fim}'] <= R, perda(d, fim) >= PERDA], ['já convertido em 1985', 'perdido desde 1985', 'perda grande, ainda acima de 30%'], 'sem perda grande')
def historia(d, cob=COB):
    return np.select([d.cob_00_25 >= cob, d.n_85_99+d.n_00_25 > 0, d.n_ate84 > 0, d.n_fora > 0],
        ['bem amostrado 2000-2025', 'coleta rala desde 1985', 'só antes de 1985', 'só sem data ou 2026'], 'nenhum registro')
d['perda_pct'] = perda(d); d['trajetoria'] = trajetoria(d); d['historia'] = historia(d)
sem = d.historia.eq('nenhum registro'); par = d.historia.isin(['só antes de 1985', 'só sem data ou 2026']); bem = d.historia.eq('bem amostrado 2000-2025')
cv, pe, gr = (d.trajetoria.eq(x) for x in ('já convertido em 1985', 'perdido desde 1985', 'perda grande, ainda acima de 30%'))
CL = ['01 já convertido em 1985, nenhum registro', '02 já convertido em 1985, algum registro', '03 perdido desde 1985, sem coleta no período', '04 perdido desde 1985, coleta rala',
      '05 perda grande, ainda acima de 30%, sem coleta no período', '06 perda grande, ainda acima de 30%, coleta rala', '07 sem perda grande, nenhum registro', '08 sem perda grande, só registro antigo ou sem data',
      '09 sem perda grande, coleta rala', '10 bem amostrado 2000-2025']
nj = sem | par                                                                 # nenhuma coleta datada em 1985-2025
d['classe'] = np.select([bem, cv & sem, cv, pe & nj, pe, gr & nj, gr, sem, par], [CL[9], CL[0], CL[1], CL[2], CL[3], CL[4], CL[5], CL[6], CL[7]], CL[8])

# 5. Respostas às seis perguntas (cada uma com seu critério; podem se sobrepor) e duas classes a mais
def perguntas(d, R=RESTA, pot=POT, cob=COB, fim=FIM, mx=0, pmin=0):
    T = trajetoria(d, R, fim); nat = d[f'pct{fim}']; cv = T == 'já convertido em 1985'; pe = (T == 'perdido desde 1985') & (d.pct1985-nat >= pmin); jan = d.n_85_99+d.n_00_25
    l1, l2 = d.nat1985-d.nat2000, d.nat2000-d[f'nat{fim}']; ant = np.where(l1 >= l2, d.n_ate84 > mx, d.n_ate84+d.n_85_99 > mx)   # registro anterior ao período em que se perdeu mais
    # 8: sem coleta em 1985-2025, perdeu 10% ou mais da nativa de 2000 até o fim e ainda está acima do corte
    return {'1 Convertido sem registro (até 1984)': cv & (d.n_ate84 <= mx), '1b idem, e sem registro até hoje': cv & (d.n <= mx),
      '2 Conhecimento anterior a 1985': d.n_ate84 > mx, '2b idem, com 1 a 19 eventos': d.n_ate84.between(1, 19),
      '3 Perdido sem registro (em 1985-2025)': pe & (jan <= mx), '3b idem, sem registro de época alguma': pe & (d.n <= mx), '3d perdido e 1 a 19 eventos em 1985-2025': pe & jan.between(1, 19),
      '4 Registro em 1985-1999': d.n_85_99 > mx, '4b Primeiros registros em 1985-1999': (d.n_85_99 > mx) & (d.n_ate84 <= mx),
      '5 Bem amostrado desde 2000': d.cob_00_25 >= cob, '5b idem, perdido ou já convertido': (d.cob_00_25 >= cob) & (cv | pe),
      '6 Vazio com potencial de coleta': (nat >= pot) & (d.n <= mx), '6b idem, com 1 a 19 eventos': (nat >= pot) & d.n.between(1, 19),
      '7 Registrado antes da perda': pe & ant, '8 Vazio em conversão': (jan <= mx) & ~cv & (nat > R) & (l2 >= .1*d.nat2000),
      '9 À parte: perda grande sem coleta': (T == 'perda grande, ainda acima de 30%') & (jan <= mx)}
Q = perguntas(d)
def med(x):
    return {'hexagonos': len(x), 'terra_mil_km2': x.ter2024.sum()/1e5, 'nativa_1985_mil_km2': x.nat1985.sum()/1e5, 'nativa_2024_mil_km2': x.nat2024.sum()/1e5, 'eventos': int(x.n.sum())} | {b: int((x.bioma == b).sum()) for b in sorted(d.bioma.unique())}
def grava(t, nome): t.round(2).to_csv(f'{S}/{nome}.csv', encoding='utf-8-sig'); return t
q = grava(pd.DataFrame({k: med(d[v]) for k, v in Q.items()}).T, 'perguntas_1985_2025')
cl = grava(pd.DataFrame({k: med(d[d.classe == k]) for k in CL}).T, 'classes_1985_2025')
mz = grava(pd.crosstab(d.historia, d.trajetoria, margins=True), 'matriz_coleta_trajetoria')
dm = grava(pd.concat({k: d[v].groupby(['nm_dominio', 'bioma']).agg(hexagonos=('n', 'size'), terra_km2=('ter2024', lambda s: s.sum()/100)) for k, v in Q.items() if k[:2] in ('1 ', '3 ', '5 ', '6 ', '7 ', '8 ')}, names=['pergunta']), 'perguntas_por_dominio')
for k, v in Q.items():
    if k[1] == ' ' or k[:2] == '4b': d['c'+k[:2].strip()] = np.asarray(v)          # marca cada classe no arquivo de hexágonos
d.to_csv(f'{S}/hexagonos_coleta_perda.csv', index=False, encoding='utf-8-sig')

# 6. Sensibilidade dos cortes: hexágonos em cada pergunta sob cada alternativa
ALT = {'referência': {}, 'restam 20% ou menos': {'R': 20}, 'restam 40% ou menos': {'R': 40}, 'queda mínima de 10 pontos': {'pmin': 10}, 'queda mínima de 20 pontos': {'pmin': 20}, 'fim em 2025': {'fim': 2025},
       'potencial: 70% ou mais': {'pot': 70}, 'potencial: 80% ou mais': {'pot': 80}, 'cobertura 0,6': {'cob': .6}, 'cobertura 0,8': {'cob': .8}, 'até 4 eventos contam como nenhum': {'mx': 4}}
s = pd.DataFrame({k: {p: int(v.sum()) for p, v in perguntas(d, **a).items()} for k, a in ALT.items()})
# 7. Erro de localização de 3 km (segunda dose): move 17,4% dos blocos hexágono-ano para um vizinho, 20 vezes
g = con.sql(f"SELECT hex_id, coalesce(ano,9999) ano, count(*) k FROM '{A['eventos']}' {W} GROUP BY 1,2 ORDER BY 1,2").df()
qr = g.hex_id.str[1:].str.split('_', expand=True).astype(int).to_numpy(); V = np.array([(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]); rng = np.random.default_rng(SEMENTE)
cod = lambda q, r: (q+1000)*10000+r+1000; per = np.select([g.ano < 1985, g.ano < 2000, g.ano <= 2025], c[1:4], c[4]); R = []
for i in range(20):
    m = V[rng.choice(7, len(g), p=[1-.174]+[.174/6]*6)]; x = pd.DataFrame({'c': cod(qr[:, 0]+m[:, 0], qr[:, 1]+m[:, 1]), 'p': per, 'k': g.k}).pivot_table(index='c', columns='p', values='k', aggfunc='sum', fill_value=0).reindex(cod(d.q, d.r), fill_value=0)
    e = d.copy(); e[c[1:]] = x[c[1:]].to_numpy(); e['n'] = e[c[1:]].sum(axis=1); R.append({p: v.sum() for p, v in perguntas(e).items()})
s['erro de 3 km em blocos (média de 20)'] = pd.DataFrame(R).mean(); s.loc[[p for p in s.index if p[0] == '5'], s.columns[-1]] = np.nan   # a cobertura não é refeita na simulação
grava(s, 'sensibilidade_1985_2025')
json.dump({'cortes': {'resta': RESTA, 'perda_grupo_a_parte': PERDA, 'potencial': POT, 'cobertura': COB, 'fim': FIM}, 'semente': SEMENTE, 'hexagonos': len(d), 'sha256': {k: hashlib.sha256(open(v, 'rb').read()).hexdigest() for k, v in A.items()},
  'python': platform.python_version(), 'pandas': pd.__version__, 'numpy': np.__version__, 'duckdb': duckdb.__version__}, open(f'{S}/proveniencia_1985_2025.json', 'w'), indent=1, ensure_ascii=False)
pd.set_option('display.width', 250, 'display.max_columns', 40, 'display.max_colwidth', 60)
print(q.round(0).to_string()); print(cl.round(0).to_string()); print(mz.to_string()); print(s.T.round(0).to_string())
for k in dm.index.levels[0]: print(k, '\n', dm.loc[k].sort_values('hexagonos', ascending=False).head(5).round(0).to_string())
# O que pode quebrar: tabela de outra grade ou bioma: validate='1:1' e o assert param o script. Base de ocorrências trocada: compare a soma de eventos das classes
# com 2,47 milhões. Perfil sem 1985, 2000, 2024 ou 2025: as colunas de nativa ficam vazias e o universo cai muito abaixo de 21.851 hexágonos.
# 8. A localização resiste aos cortes? Biomas (parte dos hexágonos) e correlação entre domínios da parte de cada um na classe, contra a referência
r = []
nd = d.groupby('cd_dominio').size()
for k, a in ALT.items():
    for p, v in perguntas(d, **a).items():
        if p[1] == ' ': r.append({'alternativa': k, 'classe': p, 'spearman_dominios': (d[v].groupby('cd_dominio').size().reindex(nd.index, fill_value=0)/nd).corr(d[Q[p]].groupby('cd_dominio').size().reindex(nd.index, fill_value=0)/nd, method='spearman')} | (100*d.bioma[v].value_counts(normalize=True)).round(1).to_dict())
loc = pd.DataFrame(r); loc.to_csv(f'{S}/localizacao_1985_2025.csv', index=False, encoding='utf-8-sig'); print(loc.groupby('classe')[['spearman_dominios', 'Amazônia', 'Cerrado', 'Mata Atlântica']].agg(['min', 'max']).round(2).to_string())
