"""preparar_recortes.py - números das fichas de Montanhas, Carste carbonático e Rochas ferruginosas, todos na mesma grade e com as mesmas contas da ficha das chapadas.

Uso: python preparar_recortes.py <pasta project-files> <especies_hex_chapadas.csv>     (rodar depois de preparar_montanhas.py)
Entra: a lista de hexágonos de cada recorte (50% ou mais da área) e as tabelas por hexágono do projeto. Sai: pagina/recortes.json.
Comparação: "resto" = demais hexágonos dos mesmos domínios naturais do IBGE, com peso para que cada domínio conte o mesmo que conta no recorte.
Sem esse peso, um domínio grande com pouco carste dominaria a comparação. Leva poucos segundos; requer pandas."""
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd
P, CHA = map(Path, sys.argv[1:3]); AQ = Path(__file__).resolve().parent.parent; C = P/'atlas_carste/dados'

# 1. uma linha por hexágono (as classes do MapBiomas viram u3, u4..., porque c1 a c9 já são as classes de coleta e perda)
F = {'coleta': P/'vazios/dados/hexagonos_coleta_perda.csv', 'ambiente': P/'colecao11/dados/ambiente_hexagonos_limpo.csv', 'uso': P/'colecao11/brutos/area_classes_2024.csv', 'degradacao': P/'degradacao_hexagonos.csv', 'dominio': P/'d10_base6/representatividade/hex_dominio_padronizavel.parquet', 'protecao': P/'atlas_piloto/dados/brutos/protecao_hexagonos.csv',
     'montanhas': AQ/'dados/montanhas/hexagonos_montanhas.csv', 'carste': C/'hex_carste_50.csv', 'ferro': C/'hex_ferro_50.csv', 'cav_carste': C/'carste_por_hexagono.csv', 'cav_ferro': C/'ferro_por_hexagono.csv', 'chapadas': CHA}
d = pd.read_csv(F['coleta'], encoding='utf-8-sig'); junta = lambda d, t: d.merge(t, on='hex_id', how='left', validate='1:1')
d = junta(d, pd.read_csv(F['ambiente']).drop(columns=['bioma', 'frac_br'])); u = pd.read_csv(F['uso']); u.columns = ['u'+c[1:] if c[0] == 'c' and c[1:].isdigit() else c for c in u.columns]
d = junta(d, u.drop(columns=['bioma', 'frac_br', 'ano', 'total_ha'])); g = pd.read_csv(F['degradacao']); d = junta(d, g[g.ano == 2024].drop(columns=['bioma', 'frac_br', 'ano']))
d = junta(d, pd.read_parquet(F['dominio'])[['hex_id', 'pad_0.7_todos os anos']]); d = junta(d, pd.read_csv(F['protecao']).drop(columns='bioma')).set_index('hex_id')
d['suf'] = np.select([d.cob_00_25 >= .7, d.n >= 20, d.n > 0], [3, 2, 1], 0); d['ep3'] = d.n_00_25 > 0
d['V'] = d.trajetoria.map({'sem perda grande': 0, 'perda grande, ainda acima de 30%': 1, 'perdido desde 1985': 2, 'já convertido em 1985': 2}); d['PL'] = d.historia.map({'nenhum registro': 0, 'bem amostrado 2000-2025': 2}).fillna(1).astype(int); assert d.V.notna().all()

# 2. descritores: somam área antes de dividir; w é o peso do hexágono (1 no recorte e no Brasil)
USO = {'soja': ['u39'], 'pastagem': ['u15'], 'outras lavouras': ['u20', 'u40', 'u62', 'u41', 'u46', 'u47', 'u35', 'u48'], 'mosaico de usos': ['u21'], 'silvicultura': ['u9']}
def ficha(x, w=None):
    w = pd.Series(1., x.index) if w is None else w; s = lambda c: (x[c].sum(axis=1)*w).sum() if isinstance(c, list) else (x[c]*w).sum()
    A = s('ter2024'); pa = lambda m: 100*(x.ter2024*w)[m].sum()/A; ph = lambda m: 100*(m*w).sum()/w.sum(); r = {}
    for c in ('altitude_media', 'declividade_media', 'prec_anual', 'deficit_anual', 'temp_media', 'prec_sazonalidade', 'areia_pct', 'argila_pct'):
        k = x[c].notna(); r['fisico.'+c] = np.average(x[c][k], weights=(x.ter2024*w)[k]); r[f'fisico.{c}_p10'], r[f'fisico.{c}_p90'] = x[c].quantile([.1, .9])
    for y in (1985, 2000, 2024): r[f'uso.nativa_{y}'] = 100*s(f'nat{y}')/s(f'ter{y}')
    r['uso.perda_relativa'] = 100*(1-s('nat2024')/s('nat1985'))
    for k, c in USO.items(): r['uso.'+k] = 100*s(c)/A
    r['uso.outros não nativos'] = 100-r['uso.nativa_2024']-sum(r['uso.'+k] for k in USO); N = s(['nat_F', 'nat_S', 'nat_C'])
    for k, c in {'florestal': 'nat_F', 'savanica': 'nat_S', 'campestre': 'nat_C'}.items(): r['uso.nativa_'+k] = 100*s(c)/N
    r['uso.fogo_1985_2024'] = 100*s(['fogo1_F', 'fogo1_S', 'fogo1_C'])/N; r['uso.fogo_vezes'] = s(['fogosoma_F', 'fogosoma_S', 'fogosoma_C'])/N; r['uso.secundaria'] = 100*s(['sec_F', 'sec_S', 'sec_C'])/N
    r['flora.com'] = pa(x.n > 0); r['conf.bem_todos_anos'] = pa(x['pad_0.7_todos os anos'].astype(bool)); r['flora.suf3_area'] = pa(x.suf == 3); r['flora.epoca3_area'] = pa(x.ep3); r['flora.eventos_por_1000km2'] = s('n')/(A/1e5)
    for k in ('1', '2', '3', '4b', '5', '6', '7', '8'): r['classes.c'+k] = ph(x['c'+k])
    n = s('nat2024'); r['prot.dentro'] = 100-100*s('ha_fora')/A; r['prot.nat'] = 100-100*s('nat2024_fora')/n; r['prot.rest'] = 100*(s('nat2024_integral')+s('nat2024_ti'))/n
    for k in ('integral', 'ti', 'uso_sust', 'apa'): r['prot.'+k] = 100*s('ha_'+k)/A
    r['prot.apa_nativa'] = 100*s('nat2024_apa')/s('ha_apa') if s('ha_apa') > 100 else np.nan; r['prot.fora_nativa'] = 100*s('nat2024_fora')/s('ha_fora')
    return {k: None if pd.isna(v) else round(float(v), 3) for k, v in r.items()}
def cruz(x, w=None):
    a = x.ter2024*(1 if w is None else w); return [[round(100*a[(x.PL == p) & (x.V == v)].sum()/a.sum(), 3) for v in range(3)] for p in range(3)]
conta = lambda x: [[int(((x.PL == p) & (x.V == v)).sum()) for v in range(3)] for p in range(3)]

# 3. um bloco por recorte
br = {'r': ficha(d), 'cruz': cruz(d)}; m = json.load(open(AQ/'pagina/montanhas.json')); pos = m['mapa']; J = {'brasil': br, 'mapa': {k: pos[k] for k in ('w', 'h', 'lado', 'brasil')}, 'recortes': {}}; ids = {}
par = json.load(open(P/'biomas_2025/grade_regenerada/hex_40k_albers_parametros.json')); L = par['lado_m']; q0, r0, X0, Y0 = None, None, None, None
xy = lambda i: (1.5*int(d.q[i])*L, 3**.5*(int(d.r[i])+int(d.q[i])/2)*L)          # centro pelas coordenadas axiais; alinhado abaixo com o mapa das montanhas
h0, h1 = pos['hex'][0], pos['hex'][-1]; E = pos['lado']/L; sy = -1 if (xy(h1[0])[1]-xy(h0[0])[1])*(h1[2]-h0[2]) < 0 else 1; ox, oy = h0[1]-xy(h0[0])[0]*E, h0[2]-sy*xy(h0[0])[1]*E
pt = lambda i: [round(xy(i)[0]*E+ox, 1), round(sy*xy(i)[1]*E+oy, 1)]; assert max(abs(pt(h[0])[0]-h[1])+abs(pt(h[0])[1]-h[2]) for h in pos['hex']) < 1.5, 'posição dos hexágonos não bate com a grade'
for k in ('montanhas', 'carste', 'ferro'):
    t = pd.read_csv(F[k]); t = t[t.frac >= .5].set_index('hex_id'); assert t.index.is_unique and t.index.isin(d.index).all(); ids[k] = set(t.index); x = d.loc[t.index]
    doms = x.cd_dominio.dropna().unique(); y = d[d.cd_dominio.isin(doms) & ~d.index.isin(t.index)]; fa, ra = x.groupby('cd_dominio').ter2024.sum(), y.groupby('cd_dominio').ter2024.sum(); w = y.cd_dominio.map(fa/ra); assert w.notna().all()
    b = {'n': len(x), 'dominios': len(doms), 'frac_media': round(100*t.frac.mean(), 1), 'r': {'feicao': ficha(x), 'resto': ficha(y, w), 'brasil': br['r']}, 'cruz': {'feicao': cruz(x), 'resto': cruz(y, w), 'brasil': br['cruz']}}
    dif = {c: sum((ficha(d.loc[x.index[x.cd_dominio == q]])[c] < ficha(y[y.cd_dominio == q])[c]) for q in fa.index if q in ra.index) for c in ('uso.nativa_2024', 'flora.suf3_area')}; b['dominios_com_menos'] = dif
    if k != 'montanhas':                                                      # cavidades: só o total do recorte; nada por hexágono vai para a página
        c = pd.read_csv(F['cav_'+k]).set_index('hex_id').cavidades.reindex(t.index).fillna(0); b['cavidades'] = {'total': int(c.sum()), 'hex': int((c > 0).sum())}
    if k == 'ferro':                                                          # poucos hexágonos e dois conjuntos muito diferentes: Pará de um lado, Minas e Bahia do outro
        pa_ = x.bioma == 'Amazônia'; b['grupos'] = {n: {'n': len(z), 'r': ficha(z), 'conta': conta(z), 'cav': int(c[z.index].sum())} for n, z in {'todos': x, 'para': x[pa_], 'mgba': x[~pa_]}.items()}; print(x.groupby(['bioma', 'nm_dominio']).size())
    b['hex'] = [[i, *pt(i), t.unidade[i] if k == 'montanhas' else None, int(x.PL[i]), int(x.V[i]), round(x.pct1985[i]), round(x.pct2024[i]), int(x.n[i]), round(100*t.frac[i])] for i in t.index]; J['recortes'][k] = b
ch = pd.read_csv(CHA); ids['chapadas'] = set(ch[ch.frac >= .5].hex_id); J['comuns'] = {f'{a}_{b}': len(ids[a] & ids[b]) for a in ids for b in ids if a < b}

# 4. conferências contra as fichas já feitas na outra thread e contra a tabela das montanhas
for k, p in {'carste': 'ficha_50', 'ferro': 'ficha_ferro_50'}.items():
    v = pd.read_csv(C/p/'descritores.csv', encoding='utf-8-sig').set_index('descritor'); print(k, 'maior diferença para a ficha:', max((abs(J['recortes'][k]['r']['feicao'][c]-v.feicao[c]), c) for c in J['recortes'][k]['r']['feicao'] if c in v.index and pd.notna(v.feicao[c]) and not c.startswith('fisico.')))
    assert max(abs(br['r'][c]-v.brasil[c]) for c in br['r'] if c in v.index) < .01, 'Brasil não bate'
assert abs(J['recortes']['montanhas']['r']['feicao']['uso.nativa_2024']-m['r']['montanhas']['nat2024']) < .01
J['proveniencia'] = {k: hashlib.sha256(f.read_bytes()).hexdigest() for k, f in F.items()}
(AQ/'dados/proveniencia_recortes.json').write_text(json.dumps(J.pop('proveniencia'), indent=1)); (AQ/'pagina/recortes.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(J['comuns']); T = {}
for k, b in J['recortes'].items(): print(k, b['n'], b['dominios'], b['frac_media'], b['dominios_com_menos'], b.get('cavidades'), b['cruz']); T |= {(k, g): b['r'][g] for g in ('feicao', 'resto')}
T |= {('ferro', n): z['r'] for n, z in J['recortes']['ferro']['grupos'].items()}; T[('br', '')] = br['r']; pd.set_option('display.width', 250); print(pd.DataFrame(T).round(1).to_string()); print({n: (z['n'], z['conta'], z['cav']) for n, z in J['recortes']['ferro']['grupos'].items()})
