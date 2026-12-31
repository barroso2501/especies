"""preparar_especies.py - tabela de espécies de cada recorte e o mapa, por hexágono, de onde cada espécie foi coletada.

Uso: python preparar_especies.py <pasta project-files> <especies_hex_chapadas.csv>      (rodar depois de preparar_recortes.py)
Sai: pagina/esp/r_<recorte>.json  uma linha por espécie com registro no recorte (a página só baixa o do recorte aberto)
     pagina/esp/m_<00..63>.txt    hexágonos do país em que cada espécie tem registro (a página só baixa o pedaço da espécie escolhida)
Entram todas as espécies nativas com registro. As ameaçadas (Portaria GM/MMA 1.783/2026) aparecem com nome, categoria e mapa: decisão do Mario em 31/12/2026, porque a informação já é pública.
A posição é o hexágono de 400 km², nunca a coordenada. Mesmo universo da ficha: registros em análise de espécies nativas, base integrada versão 6."""
import base64, hashlib, json, sys
from pathlib import Path
import duckdb, geopandas as gpd, numpy as np, pandas as pd, shapely
P, CHA = map(Path, sys.argv[1:3]); AQ = Path(__file__).resolve().parent.parent; S = AQ/'pagina/esp'; S.mkdir(exist_ok=True); PED = 64
for v in S.glob('*'): v.unlink()                               # a pasta esp/ é só saída deste script
B = P/'familias_especies/base_6/ocorrencias_flora_integrada_6.parquet'; SP = P/'familias_especies/dados/especies.csv'
e = duckdb.connect().sql(f"""SELECT hex_id, nome_aceito_ffb sp, count(*) n, max(ano) ult, count(*) FILTER (ano BETWEEN 2000 AND 2025) n00, count(*) FILTER (ano BETWEEN 1985 AND 1999) n85, count(*) FILTER (ano < 1985) n84
  FROM '{B}' WHERE em_analise AND origem='nativa' AND nome_aceito_ffb IS NOT NULL GROUP BY 1,2""").df()
a = pd.read_csv(SP, encoding='utf-8-sig').set_index('especie'); assert set(e.sp) <= set(a.index); ame = set(a.index[a.ameacada.astype(str) == 'True'])

# 1. recortes: as 41 chapadas (as que alcançam a grade) e os três recortes medidos
at = {u['nome']: u for u in json.load(open(AQ/'pagina/atlas.json'))['unidades']}; c = pd.read_csv(CHA); c = c[c.frac >= .5]; RE = {str(at[n]['uid']): set(g.hex_id) for n, g in c.groupby('nm_unidade')}
rc = json.load(open(AQ/'pagina/recortes.json'))['recortes']
for k, b in rc.items(): RE[k] = {h[0] for h in b['hex']}
RE['brasil'] = set(e.hex_id)                                    # todas as espécies nativas da base, para a busca nacional
nomes = sorted(set(e.sp)); ix = {s: i for i, s in enumerate(nomes)}; fam = sorted(a.familia.dropna().unique()); fi = {s: i for i, s in enumerate(fam)}; tam = -(-len(nomes)//PED)

gr = pd.read_parquet(P/'biomas_2025/grade_regenerada/hex_40k_albers.parquet'); par = json.load(open(P/'biomas_2025/grade_regenerada/hex_40k_albers_parametros.json'))
ce = gpd.GeoSeries(shapely.centroid(shapely.from_wkb(gr.geometry.values)), crs=par['crs_proj4']).to_crs(4674); LL = {i: (round(p.x, 4), round(p.y, 4)) for i, p in zip(gr.hex_id, ce)}
co = pd.read_csv(P/'vazios/dados/hexagonos_coleta_perda.csv', encoding='utf-8-sig').set_index('hex_id')
PV = co.historia.map({'nenhum registro': 0, 'bem amostrado 2000-2025': 2}).fillna(1).astype(int), co.trajetoria.map({'sem perda grande': 0, 'perda grande, ainda acima de 30%': 1, 'perdido desde 1985': 2, 'já convertido em 1985': 2})
# 2. uma tabela por recorte: [nome, família, posição, eventos, hexágonos, eventos 2000-2025, último ano, endêmica do Brasil, categoria de ameaça (no ferro, mais uma coluna: hexágonos no Pará)]
CAT = {s: (c.strip() if s in ame and isinstance(c, str) else '') for s, c in a.categoria.items()}; q = {}; end = a.endemismo.fillna('').str.startswith('Endemica') | a.endemismo.fillna('').str.startswith('Endêmica'); print(a.endemismo.value_counts(dropna=False).to_dict())
for k, H in RE.items():
    x = e[e.hex_id.isin(H)]; g = x.groupby('sp').agg(n=('n', 'sum'), h=('hex_id', 'size'), n00=('n00', 'sum'), ult=('ult', 'max')); am = g.index.isin(list(ame))
    if k in at.values() or k.isdigit():
        u = next(u for u in at.values() if str(u['uid']) == k); assert len(g) == u['flora']['especies'] and am.sum() == u['flora']['ameacadas'], (u['nome'], len(g), u['flora']['especies'], am.sum())   # bate com o Atlas publicado
    extra = {}
    if k == 'ferro':                                            # Pará e Minas/Bahia separados: hexágonos de cada conjunto
        pa = set(pd.read_csv(P/'vazios/dados/hexagonos_coleta_perda.csv', encoding='utf-8-sig').query("bioma=='Amazônia'").hex_id); extra = x[x.hex_id.isin(pa)].groupby('sp').size().to_dict()
    L = [[s, fi.get(a.familia[s], -1), ix[s], int(r.n), int(r.h), int(r.n00), None if pd.isna(r.ult) else int(r.ult), int(end[s]), CAT[s]]+([int(extra.get(s, 0))] if k == 'ferro' else []) for s, r in g.iterrows() if s in ix]
    HX = [[i, *LL[i], int(co.n[i]), round(co.pct1985[i], 1), round(co.pct2024[i], 1), int(PV[0][i]), int(PV[1][i])] for i in sorted(H & set(co.index)) if k != 'brasil']   # hexágonos do recorte, com centro em graus, para quem usa SIG
    q[k] = {'especies': len(g), 'ameacadas': int(am.sum()), 'n_hex': len(H)}; (S/f'r_{k}.json').write_text(json.dumps({**q[k], 'fam': fam, 'H': HX, 'L': L}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

# 3. mapa nacional em pedaços. Cada hexágono vira um número pela posição na grade; guarda-se a diferença para o anterior e a época do registro mais recente
qr = e.hex_id.str[1:].str.split('_', expand=True).astype(int); Q0, R0 = int(qr[0].min()), int(qr[1].min()); NR = int(qr[1].max())-R0+1
e['cod'] = (qr[0]-Q0)*NR+qr[1]-R0; e['ep'] = np.select([e.n00 > 0, e.n85 > 0, e.n84 > 0], [2, 1, 0], 3)      # 0 antes de 1985, 1 1985-1999, 2 2000-2025, 3 sem data ou 2026
def var(v):                                                     # inteiro de tamanho variável: números pequenos ocupam 1 byte
    o = bytearray()
    for n in v:
        while n > 127: o.append(n & 127 | 128); n >>= 7
        o.append(n)
    return bytes(o)
x = e[e.sp.isin(ix)].sort_values('cod'); x['i'] = x.sp.map(ix); ped = [[None]*min(tam, max(0, len(nomes)-p*tam)) for p in range(PED)]
for i, g in x.groupby('i'):
    d = np.diff(g['cod'].to_numpy(), prepend=0); ped[i//tam][i % tam] = base64.b64encode(var((d*4+g.ep.to_numpy()).tolist())).decode()
for p, L in enumerate(ped): (S/f'm_{p:02d}.txt').write_text('\n'.join(L))
par = json.load(open(P/'biomas_2025/grade_regenerada/hex_40k_albers_parametros.json')); rj = json.load(open(AQ/'pagina/recortes.json')); hx = rj['recortes']['montanhas']['hex']
E_ = rj['mapa']['lado']; pq = lambda i: tuple(map(int, i[1:].split('_'))); X = lambda q_, r_: 1.5*q_*E_; Y = lambda q_, r_: 3**.5*(r_+q_/2)*E_
A_ = np.array([[*pq(h[0]), h[1], h[2]] for h in hx]); sy = 1 if np.corrcoef(Y(A_[:, 0], A_[:, 1]), A_[:, 3])[0, 1] > 0 else -1; ox = float(np.mean(A_[:, 2]-X(A_[:, 0], A_[:, 1]))); oy = float(np.mean(A_[:, 3]-sy*Y(A_[:, 0], A_[:, 1])))
assert np.abs(ox+X(A_[:, 0], A_[:, 1])-A_[:, 2]).max() < 1.6 and np.abs(oy+sy*Y(A_[:, 0], A_[:, 1])-A_[:, 3]).max() < 1.6, 'grade desalinhada'
kd = {str(u['uid']): sorted(((int(i[1:].split('_')[0])-Q0)*NR+int(i[1:].split('_')[1])-R0) for i in RE[str(u['uid'])]) for u in at.values() if str(u['uid']) in RE}
for k in rc: kd[k] = sorted((pq(i)[0]-Q0)*NR+pq(i)[1]-R0 for i in RE[k])
(S/'indice.json').write_text(json.dumps({'tam': tam, 'q0': Q0, 'r0': R0, 'nr': NR, 'ox': round(ox, 2), 'oy': round(oy, 2), 'sy': sy, 'lado': E_, 'total': len(nomes), 'recortes': q, 'hex': kd}, separators=(',', ':')))

# 4. conferências: nenhuma espécie ficou de fora, a categoria bate com a contagem e o mapa decodificado devolve a base
for k in q:
    L = json.load(open(S/f'r_{k}.json'))['L']; assert len(L) == q[k]['especies'] and sum(bool(l[8]) for l in L) == q[k]['ameacadas'], k
s = 'Chresta curumbensis' if 'Chresta curumbensis' in ix else nomes[7]; b = base64.b64decode(ped[ix[s]//tam][ix[s] % tam]); v, n, sh, cod = [], 0, 0, 0
for z in b:
    n |= (z & 127) << sh; sh += 7
    if z < 128: cod += n >> 2; v.append(f'H{cod//NR+Q0}_{cod % NR+R0}'); n = sh = 0
assert set(v) == set(e[e.sp == s].hex_id), 'decodificação falhou'; print(s, len(v), 'hexágonos')
(AQ/'dados/proveniencia_especies.json').write_text(json.dumps({f_.name: hashlib.sha256(f_.read_bytes()).hexdigest() for f_ in (B, SP, CHA)}, indent=1))
t = lambda g: [f_.stat().st_size for f_ in S.glob(g)]; print('categorias', pd.Series(CAT).value_counts().to_dict()); print('espécies', len(nomes), 'ameaçadas', len(set(e.sp) & ame), 'pares', len(e), '| tabelas', len(t('r_*')), sum(t('r_*')), max(t('r_*')), '| mapas', len(t('m_*')), sum(t('m_*')), max(t('m_*')), '| indice', t('indice.json')); print({k: q[k] for k in ('21', 'montanhas', 'carste', 'ferro')})
