"""preparar_montanhas.py - mede as montanhas do IBGE na grade de hexágonos e grava os números do recorte Montanhas.

Uso: python preparar_montanhas.py <macrocompart_esc1mi.gpkg> <geom_area.shp> <pasta project-files> <especies_hex_chapadas.csv>
  1º arquivo: IBGE, macrocompartimentos de relevo 1:1.000.000, 2026 (geoftp, sbcr/dados_geoespaciais/geopackage)
  2º arquivo: IBGE, geomorfologia 1:250.000, versão 2026 (geoftp, vetores/escala_250_mil/versao_2026/geom_area.zip); dá o nome das unidades
Requer geopandas, pyogrio e shapely. Leva cerca de meio minuto."""
import hashlib, json, sys
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd, pyogrio, shapely
MAC, GEO, PF, CHA = map(Path, sys.argv[1:5]); AQ = Path(__file__).resolve().parent.parent
MIN = 0.5                                                   # parcela mínima do hexágono dentro da feição, a mesma regra das chapadas

# 1. grade e montanhas na mesma projeção de área igual
par = json.load(open(PF/'biomas_2025/grade_regenerada/hex_40k_albers_parametros.json')); crs = par['crs_proj4']
h = pd.read_parquet(PF/'biomas_2025/grade_regenerada/hex_40k_albers.parquet')
h = gpd.GeoDataFrame(h[['hex_id']], geometry=shapely.from_wkb(h.geometry.values), crs=crs)
mac = gpd.read_file(MAC, layer='macrocompart_esc1mi'); m = mac[mac.Compartime == 'Montanhas'][['geometry']].reset_index(drop=True)
mg = m.copy(); m = m.to_crs(crs); m['geometry'] = m.make_valid(); area_m = m.area.sum()/1e6

# 2. quanto de cada hexágono é montanha
o = gpd.overlay(h, m, how='intersection', keep_geom_type=True); mk = (o.area/1e6).groupby(o.hex_id).sum(); fr = mk/400
den = fr.index[fr >= MIN]

# 3. nome das unidades e sobreposição com as chapadas, pela geomorfologia 1:250.000
g = pyogrio.read_dataframe(GEO, columns=['nm_unidade', 'compartime']); g = g.iloc[np.unique(g.sindex.query(mg.geometry.values, predicate='intersects')[1])].to_crs(crs); g['geometry'] = g.make_valid()
u = gpd.overlay(m, g, how='intersection', keep_geom_type=True); u['km2'] = u.area/1e6; sobrep = u[u.compartime == 'Chapadas'].km2.sum()
uh = gpd.overlay(h[h.hex_id.isin(den)], u[['nm_unidade', 'geometry']], how='intersection', keep_geom_type=True); uh['km2'] = uh.area/1e6
nome = uh.groupby(['hex_id', 'nm_unidade']).km2.sum().reset_index().sort_values('km2').groupby('hex_id').nm_unidade.last()   # unidade com mais montanha no hexágono

# 4. vegetação, coletas (classes da D13 e D14) e proteção por hexágono
v = pd.read_csv(PF/'vazios/dados/hexagonos_coleta_perda.csv').set_index('hex_id')
v['V'] = v.trajetoria.map({'sem perda grande': 0, 'perda grande, ainda acima de 30%': 1, 'perdido desde 1985': 2, 'já convertido em 1985': 2}); v['P'] = v.historia.map({'nenhum registro': 0, 'bem amostrado 2000-2025': 2}).fillna(1).astype(int); assert v.V.notna().all()
p = pd.read_csv(PF/'atlas_piloto/dados/brutos/protecao_hexagonos.csv').set_index('hex_id'); FORA = [c for c in p if 'fora' in c.lower() or 'sem' in c.lower()]; print('colunas de proteção', list(p))
c = pd.read_csv(CHA); c = c[c.frac >= MIN].hex_id.unique()
def resumo(ids=None, peso=None):
    d = v if ids is None else v.loc[v.index.intersection(ids)]; w = 1. if peso is None else peso.reindex(d.index).fillna(0)
    t = d.ter2024*w; mat = [[round(100*t[(d.P == a) & (d.V == b)].sum()/t.sum(), 3) for b in range(3)] for a in range(3)]
    return {'hex': len(d), 'nat1985': round(100*(d.nat1985*w).sum()/(d.ter1985*w).sum(), 2), 'nat2024': round(100*(d.nat2024*w).sum()/t.sum(), 2), 'cruz': mat, 'sem_registro': round(sum(mat[0]), 2), 'bem': round(sum(mat[2]), 2)}
R = {'montanhas': resumo(den), 'chapadas': resumo(c), 'brasil': resumo()}
S = {'metade': R['montanhas'], 'um_terco': resumo(fr.index[fr >= 1/3]), 'toda_montanha_ponderada': resumo(fr.index, fr)}
# mesma comparação dentro de cada bioma, para saber se a diferença vem só de onde as montanhas estão
B = {b: [resumo([i for i in d.index if i in set(den)])['bem'], resumo([i for i in d.index if i not in set(den)])['bem']] for b, d in v[v.bioma.isin(['Mata Atlântica', 'Cerrado', 'Caatinga'])].groupby('bioma')}
un = u.groupby('nm_unidade').km2.sum(); tab = []
for n, k in nome.groupby(nome):
    r = resumo(k.index); tab.append({'nome': n, 'montanha_km2': round(un[n]), 'hex': len(k), 'nat1985': r['nat1985'], 'nat2024': r['nat2024'], 'bem_hex': int((v.loc[k.index].P == 2).sum())})
tab.sort(key=lambda r: -r['montanha_km2'])

# 5. mapa: contorno do Brasil (a própria grade, simplificada) e os hexágonos de montanha
br = h.geometry.buffer(50).union_all().simplify(15000); x0, y0, x1, y1 = br.bounds; E = 1000/(x1-x0); q = lambda x, y: [round((x-x0)*E, 1), round((y1-y)*E, 1)]
con = [[q(*a) for a in g_.exterior.coords] for g_ in getattr(br, 'geoms', [br]) if g_.area > 1e10]; ce = h.set_index('hex_id').loc[den].centroid
J = {'regra': MIN, 'poligonos': len(m), 'area_km2': round(area_m), 'pct_brasil': round(100*area_m/mac.area_km2.sum(), 2), 'coberta_pct': round(100*mk[den].sum()/area_m, 1), 'dentro_pct': round(100*mk[den].sum()/(400*len(den)), 1), 'sobrepoe_chapadas_km2': round(sobrep, 1), 'r': R, 'sensibilidade': S, 'bem_por_bioma': B, 'unidades': tab, 'unidades_total': int(un.size),
     'mapa': {'w': 1000, 'h': round((y1-y0)*E), 'lado': round(par['lado_m']*E, 2), 'brasil': con, 'hex': [[i, *q(ce[i].x, ce[i].y), nome.get(i), int(v.P[i]), int(v.V[i]), round(v.pct1985[i]), round(v.pct2024[i]), int(v.n[i]), round(100*fr[i])] for i in den]}}
(AQ/'pagina/montanhas.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
D = AQ/'dados/montanhas'; pd.DataFrame({'montanha_km2': mk.round(3), 'frac': fr.round(5), 'unidade': nome}).to_csv(D/'hexagonos_montanhas.csv'); un.round(1).sort_values(ascending=False).to_csv(D/'unidades_montanhas.csv')
json.dump({'entradas_sha256': {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in (MAC, GEO, PF/'vazios/dados/hexagonos_coleta_perda.csv', CHA)}, 'versoes': {k.__name__: k.__version__ for k in (gpd, pd, np, shapely, pyogrio)}}, open(D/'proveniencia.json', 'w'), indent=1)
print(json.dumps({k: J[k] for k in J if k not in ('mapa', 'unidades')}, indent=0, ensure_ascii=False)); print(pd.DataFrame(tab).head(25).to_string(), len(tab))
