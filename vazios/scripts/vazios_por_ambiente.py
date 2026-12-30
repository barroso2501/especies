"""vazios_por_ambiente.py - classifica os vazios de conhecimento sobre plantas nativas por hexágono e cruza com ambiente e conversão até 2024.
Uso: python vazios_por_ambiente.py <pasta_do_projeto> <pasta_saida>
Requer: pandas, numpy, pyarrow, duckdb (versões usadas gravadas em proveniencia.json).
É descrição, não teste de hipótese: não há valores de p, e nada aqui explica por que se coletou onde se coletou.
"""
import sys, json, hashlib, platform, duckdb, numpy as np, pandas as pd
P, S = sys.argv[1:3]
MIN_EV, ANO = 20, 2000           # limites de trabalho (propostos, não decididos): vizinhos testados no passo 6
SEMENTE = 20261230
F = {'eventos': 'familias_especies/base_6/ocorrencias_flora_integrada_6.parquet',
     'dominio': 'd10_base6/representatividade/hex_dominio_padronizavel.parquet',
     'regiao': 'biomas_2025/dados/hex_biomas_2019_2025.parquet',
     'cobertura': 'd10_base6/niveis/hex_cobertura_base5_base6.parquet',
     'uso': 'colecao11/dados/perfil_hexagonos.csv',
     'ambiente': 'colecao11/dados/ambiente_hexagonos_limpo.csv',
     'degradacao': 'degradacao/dados/metricas_degradacao_d11_2024.csv'}
A = {k: f'{P}/{v}' for k, v in F.items()}

# 1. Conta, por hexágono, os eventos de espécies nativas em análise: total, sem ano e a partir de cada ano de corte
con = duckdb.connect()
cortes = (1985, 2000, 2010)
ev = con.sql(f"""SELECT hex_id, count(*) n, count(*) FILTER (ano IS NULL) sem_ano, max(ano) ultimo_ano,
  {','.join(f'count(*) FILTER (ano>={a}) n{a}' for a in cortes)}
  FROM '{A['eventos']}' WHERE em_analise AND origem='nativa' GROUP BY 1""").df()

# 2. Monta a tabela de hexágonos. Universo: bioma continental e alguma área terrestre em 2024
d = pd.read_parquet(A['dominio'])[['hex_id', 'q', 'r', 'bioma', 'cd_dominio', 'nm_dominio', 'frac_dominio']]
d = d.merge(pd.read_parquet(A['regiao'])[['hex_id', 'cd_regiao', 'nm_regiao']], on='hex_id', validate='1:1')
d = d.merge(pd.read_parquet(A['cobertura'])[['hex_id', 'cob_2n_base_6']], on='hex_id', validate='1:1')
u = pd.read_csv(A['uso'])
c24 = ['hex_id', 'terrestre_ha', 'nativa_ha', 'nativa_pct', 'nativa_sem_29_32_pct', 'n1_agropecuaria_ha']
d = d.merge(u[u.ano == 2024][c24], on='hex_id', validate='1:1')
d = d.merge(u[u.ano == 1985][['hex_id', 'terrestre_ha', 'nativa_ha']].rename(columns={'terrestre_ha': 'terrestre_1985_ha', 'nativa_ha': 'nativa_1985_ha'}), on='hex_id', validate='1:1')
d = d.merge(pd.read_csv(A['ambiente'])[['hex_id', 'deficit_anual', 'temp_media', 'declividade_media']], on='hex_id', validate='1:1')
d = d.merge(pd.read_csv(A['degradacao'])[['hex_id', 'nativa_FSC_ha', 'sec_pct']], on='hex_id', validate='1:1')
d = d.merge(ev, on='hex_id', how='left', validate='1:1')
cont = ['n', 'sem_ano'] + [f'n{a}' for a in cortes]; d[cont] = d[cont].fillna(0).astype(int)
assert len(d) == 21864, len(d)
d = d[d.terrestre_ha > 0].copy()

# 3. Tipos de vazio, exclusivos e em ordem: zero; menos de MIN_EV no total; MIN_EV ou mais no total mas menos de MIN_EV desde ANO; e o que não é vazio (dividido pela cobertura amostral 0,7 da D10)
TIPOS = ['sem registro', 'pouco coletado', 'pouca coleta desde 2000', 'coleta recente, incompleto', 'coleta recente, padronizável']
VAZIO = TIPOS[:3]
def tipo(n, nrec, cob, k):
    return np.select([n == 0, n < k, nrec < k, ~(cob >= .7)], TIPOS[:4], TIPOS[4])
d['tipo'] = tipo(d.n, d[f'n{ANO}'], d.cob_2n_base_6, MIN_EV)
d['vazio'] = d.tipo.isin(VAZIO)
d['convertido_pct'] = 100 - d.nativa_pct            # convertido = tudo o que não é nativo na área terrestre (inclui urbano e outras não vegetadas)

# 4. Segunda definição de ambiente, sem usar bioma: quartis de déficit hídrico x tercis de temperatura x tercis de declividade
ok = d[['deficit_anual', 'temp_media', 'declividade_media']].notna().all(axis=1)
lim = {}
for col, nq, rot in (('deficit_anual', 4, ['úmido', 'pouco seco', 'seco', 'muito seco']), ('temp_media', 3, ['fresco', 'quente', 'muito quente']), ('declividade_media', 3, ['plano', 'ondulado', 'íngreme'])):
    x, b = pd.qcut(d[col], nq, labels=rot, retbins=True); d['_' + col] = x.astype(object); lim[col] = [round(float(v), 2) for v in b]
d['classe_ambiental'] = np.where(ok, d._deficit_anual.astype(str) + ' | ' + d._temp_media.astype(str) + ' | ' + d._declividade_media.astype(str), None)
d = d.drop(columns=[c for c in d if c.startswith('_')])

# 5. Resumo de qualquer grupo de hexágonos: sempre com contagem e área, porque a porcentagem depende do tamanho do ambiente
def conv(x, a='nativa_ha', t='terrestre_ha'): return 100 - 100 * x[a].sum() / x[t].sum() if len(x) and x[t].sum() > 0 else np.nan
def resumo(x):
    T = x.terrestre_ha.sum(); v, nv = x[x.vazio], x[~x.vazio]; r = {'hexagonos': len(x), 'terra_km2': T / 100, 'eventos_nativas': x.n.sum(), 'eventos_por_1000km2': x.n.sum() / T * 1e5}
    for t in TIPOS: r[f'hex: {t}'] = (x.tipo == t).sum(); r[f'%área: {t}'] = 100 * x.terrestre_ha[x.tipo == t].sum() / T
    r |= {'vazio_hex': len(v), 'vazio_km2': v.terrestre_ha.sum() / 100, 'vazio_pct_area': 100 * v.terrestre_ha.sum() / T,
          'convertido_pct': conv(x), 'convertido_pct_vazios': conv(v), 'convertido_pct_nao_vazios': conv(nv), 'convertido_1985_pct_vazios': conv(v, 'nativa_1985_ha', 'terrestre_1985_ha'),
          'nativa_restante_vazios_km2': v.nativa_ha.sum() / 100, 'secundaria_pct_nativa_vazios': 100 * (v.sec_pct.fillna(0) / 100 * v.nativa_FSC_ha).sum() / v.nativa_FSC_ha.sum() if v.nativa_FSC_ha.sum() else np.nan,
          'vazio_com_menos_20pct_nativa_hex': (v.nativa_pct < 20).sum(), 'vazio_com_menos_20pct_nativa_km2': v.terrestre_ha[v.nativa_pct < 20].sum() / 100}
    return pd.Series(r)
def tabela(ch, x=None): return (d if x is None else x).groupby(ch, dropna=True).apply(resumo, include_groups=False)
def grava(t, nome, **k): t.round(2).to_csv(f'{S}/{nome}.csv', encoding='utf-8-sig', **k)
bio = tabela('bioma'); bio.loc['Brasil'] = resumo(d); grava(bio, 'vazios_por_bioma')
dom = tabela(['cd_dominio', 'nm_dominio', 'bioma']).sort_values('vazio_km2', ascending=False); grava(dom, 'vazios_por_dominio')
grava(tabela(['bioma', 'cd_regiao', 'nm_regiao']), 'vazios_por_regiao'); cla = tabela('classe_ambiental'); grava(cla, 'vazios_por_classe_ambiental')
def por_tipo(x):
    return pd.Series({'hexagonos': len(x), 'terra_km2': x.terrestre_ha.sum() / 100, 'eventos_nativas': x.n.sum(), 'convertido_pct': conv(x),
                      'convertido_1985_pct': conv(x, 'nativa_1985_ha', 'terrestre_1985_ha'), 'com_menos_20pct_nativa_hex': (x.nativa_pct < 20).sum()})
tip = pd.concat([d.groupby(['bioma', 'tipo']).apply(por_tipo, include_groups=False), pd.concat({'Brasil': d.groupby('tipo').apply(por_tipo, include_groups=False)}, names=['bioma'])])
grava(tip, 'conversao_por_tipo')
d.to_csv(f'{S}/hexagonos_vazios.csv', index=False, encoding='utf-8-sig')

# 6. Sensibilidade: refaz a classificação com cada alternativa e compara com a de trabalho
def linha(nome, x, vz):
    x = x.assign(vazio=vz); g = x.groupby('cd_dominio').apply(lambda y: pd.Series({'p': 100 * y.terrestre_ha[y.vazio].sum() / y.terrestre_ha.sum(), 'a': conv(y[y.vazio]), 'b': conv(y[~y.vazio])}), include_groups=False)
    ref = dom.reset_index().set_index('cd_dominio').vazio_pct_area; j = g.join(ref)
    r = {'cenario': nome, 'hexagonos': len(x), 'vazio_hex': int(x.vazio.sum()), 'vazio_pct_area': 100 * x.terrestre_ha[x.vazio].sum() / x.terrestre_ha.sum(), 'conv_vazios': conv(x[x.vazio]), 'conv_nao_vazios': conv(x[~x.vazio])}
    r |= {'spearman_dominios': j.p.corr(j.vazio_pct_area, method='spearman'), 'dominios_vazio_mais_convertido': int((g.a > g.b).sum()), 'dominios_comparaveis': int((g.a.notna() & g.b.notna()).sum())}
    for b, y in x.groupby('bioma'): r[f'{b}: vazio %área'] = 100 * y.terrestre_ha[y.vazio].sum() / y.terrestre_ha.sum(); r[f'{b}: conv vazio - não vazio'] = conv(y[y.vazio]) - conv(y[~y.vazio])
    r['vazio_nativa_<20_hex'] = int((x.vazio & (x.nativa_pct < 20)).sum())
    return r
L = [linha('trabalho: 20 eventos, desde 2000', d, d.vazio)]
for k in (10, 20, 50):
    for a in cortes:
        if (k, a) != (MIN_EV, ANO): L.append(linha(f'{k} eventos, desde {a}', d, (d.n < k) | (d[f'n{a}'] < k)))
L.append(linha('20 eventos, sem exigir coleta recente', d, d.n < 20))
L.append(linha('eventos sem ano contados como recentes', d, d.n2000 + d.sem_ano < 20))
L.append(linha('limite proporcional à área de terra', d, d.n2000 < 20 * d.terrestre_ha / 40000))
x = d[d.terrestre_ha >= 20000]; L.append(linha('só hexágonos com metade ou mais de terra', x, x.vazio))
L.append(linha('nativa sem as classes 29 e 32', d.assign(nativa_ha=d.nativa_sem_29_32_pct / 100 * d.terrestre_ha, nativa_pct=d.nativa_sem_29_32_pct), d.vazio))

# 7. Erro de localização: move 17,4% dos eventos para um dos 6 vizinhos (equivale a erro de 3 km) e reclassifica.
#    'soltos' move evento a evento; 'em blocos' move juntos os eventos do mesmo hexágono e ano (coletas da mesma viagem tendem a errar juntas).
#    Hexágonos fora do universo recebem e perdem eventos, mas não entram no resumo. O dado real já contém erro: isto soma uma segunda dose.
g = con.sql(f"SELECT hex_id, ano, count(*) k FROM '{A['eventos']}' WHERE em_analise AND origem='nativa' GROUP BY 1,2 ORDER BY 1,2").df()
qr = g.hex_id.str[1:].str.split('_', expand=True).astype(int).to_numpy(); rec = (g.ano >= ANO).to_numpy()
VZ = np.array([(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]); rng = np.random.default_rng(SEMENTE)
cod = lambda q, r: (q + 1000) * 10000 + (r + 1000); alvo = cod(d.q.to_numpy(), d.r.to_numpy())
def simula(blocos):
    pr = [1 - .174] + [.174 / 6] * 6
    m = rng.multinomial(1, pr, len(g)) * g.k.to_numpy()[:, None] if blocos else rng.multinomial(g.k.to_numpy(), pr)
    ch = np.concatenate([cod(qr[:, 0], qr[:, 1])] + [cod(qr[:, 0] + a, qr[:, 1] + b) for a, b in VZ]); val = m.T.reshape(-1); rr = np.tile(rec, 7)
    s = pd.DataFrame({'c': ch, 'n': val, 'r': val * rr}).groupby('c').sum().reindex(alvo, fill_value=0)
    return s.n.to_numpy(), s.r.to_numpy()
troca = []
for nome, bl in (('soltos', False), ('em blocos de hexágono e ano', True)):
    R = []
    for i in range(20):
        n, r = simula(bl); vz = (n < MIN_EV) | (r < MIN_EV); R.append(linha(f'erro de 3 km, eventos {nome} (média de 20)', d, vz))
        troca.append({'modo': nome, 'pct_hex_mudam_vazio_ou_nao': 100 * np.mean(vz != d.vazio.to_numpy()), 'pct_dos_zeros_que_ganham_evento': 100 * np.mean(n[d.n.to_numpy() == 0] > 0)})
    m = pd.DataFrame(R); L.append({**m.drop(columns='cenario').mean().to_dict(), 'cenario': m.cenario[0]})
sen = pd.DataFrame(L).set_index('cenario'); grava(sen, 'sensibilidade'); t2 = pd.DataFrame(troca).groupby('modo').mean(); grava(t2, 'erro_localizacao_trocas')

# 8. A conclusão muda com outra definição de ambiente? Compara as três: domínios, regiões e classes de clima e relevo.
#    Diferença interna = conversão nos vazios menos nos não vazios DENTRO de cada ambiente, média ponderada pela área de vazio.
C = []
for nome, ch in (('sem separar (país)', None), ('bioma', 'bioma'), ('domínio do IBGE', 'cd_dominio'), ('região do IBGE', 'cd_regiao'), ('clima e relevo', 'classe_ambiental')):
    t = tabela(ch) if ch else resumo(d).to_frame().T
    k = t[t.convertido_pct_vazios.notna() & t.convertido_pct_nao_vazios.notna()]; dif = k.convertido_pct_vazios - k.convertido_pct_nao_vazios
    crit = t[(t.vazio_pct_area >= 50) & (t.convertido_pct_vazios >= 50)]
    C.append({'definicao': nome, 'ambientes': len(t), 'comparaveis': len(k), 'dif_interna_pp': np.average(dif, weights=k.vazio_km2), 'ambientes_vazio_mais_convertido': int((dif > 0).sum()),
              'maioria_vazia_e_vazio_metade_convertido': len(crit), 'area_vazio_nesses_km2': crit.vazio_km2.sum()})
com = pd.DataFrame(C).set_index('definicao'); grava(com, 'comparacao_definicoes_ambiente')
json.dump({'min_eventos': MIN_EV, 'ano': ANO, 'semente': SEMENTE, 'limites_classes_ambientais': lim, 'hexagonos_sem_classe_ambiental': int((~ok).sum()),
  'sha256': {k: hashlib.sha256(open(v, 'rb').read()).hexdigest() for k, v in A.items()}, 'python': platform.python_version(), 'pandas': pd.__version__, 'numpy': np.__version__, 'duckdb': duckdb.__version__}, open(f'{S}/proveniencia.json', 'w'), indent=1, ensure_ascii=False)
if True:                                            # resumo na tela, para conferência
    pd.set_option('display.width', 250, 'display.max_columns', 40, 'display.max_rows', 100)
    print(bio.T.round(1).to_string()); print(tip.loc['Brasil'].round(1).to_string()); print(sen.T.round(2).to_string()); print(t2.round(1)); print(com.round(1).to_string()); print(lim)
    print(dom.reset_index()[['nm_dominio', 'bioma', 'hexagonos', 'vazio_hex', 'vazio_km2', 'vazio_pct_area', 'convertido_pct_vazios', 'convertido_pct_nao_vazios', 'convertido_1985_pct_vazios', 'nativa_restante_vazios_km2', 'vazio_com_menos_20pct_nativa_hex']].round(0).to_string())
    print(cla[['hexagonos', 'vazio_km2', 'vazio_pct_area', 'convertido_pct_vazios', 'convertido_pct_nao_vazios']].round(0).to_string())
# O que pode quebrar: (1) tabela com outra grade ou bioma: validate='1:1' e o assert de 21.864 param o script;
# (2) base de ocorrências trocada: o total do Brasil em vazios_por_bioma deixa de dar cerca de 2,47 milhões de eventos;
# (3) quartis e tercis dependem do universo de hexágonos: mudar o filtro de terra muda as classes de clima e relevo.
