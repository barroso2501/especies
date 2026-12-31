"""Prepara a página de início (página 0) do protótipo.

Uso, de dentro de atlas_prototipo:
    python3 scripts/preparar_inicio.py <pasta com as três imagens da Flora Brasiliensis> <pasta dados/ do repositório especies>

Gera pagina/inicio.json (mapas por hexágono e números citados) e pagina/img/*.webp (recortes das pranchas).
As pranchas NÃO são desenhadas de novo: são recortadas e reduzidas."""
import csv, glob, json, sys
from pathlib import Path
import duckdb, pandas as pd
from PIL import Image

AQ = Path(__file__).resolve().parent.parent; P = AQ.parent; S = AQ/'pagina'
FOTOS, FFB = Path(sys.argv[1]), Path(sys.argv[2])
IX = json.load(open(S/'esp/indice.json')); Q0, R0, NR = IX['q0'], IX['r0'], IX['nr']
BASE = P/'familias_especies/base_6/ocorrencias_flora_integrada_6.parquet'

# ---------- 1. Os mesmos hexágonos vistos por três informações ----------
def cod(h):                                                     # "H-22_52" -> número usado pela página
    q, r = map(int, h[1:].split('_')); return (q-Q0)*NR + (r-R0)

# cobertura que ocupa a maior área: 0 floresta, 1 savana, 2 campo e outras, 3 agropecuária, 4 água, área urbana e outras
u = pd.read_csv(P/'colecao11/dados/perfil_hexagonos.csv')
u['a'] = u.F_ha; u['b'] = u.S_ha; u['c'] = u.C_ha; u['d'] = u.n1_agropecuaria_ha; u['e'] = u.n1_agua_ha + u.n1_nao_vegetada_ha
u['k'] = u[list('abcde')].values.argmax(1); u.loc[u[list('abcde')].sum(axis=1) <= 0, 'k'] = 4
c85, c25 = (u[u.ano == y].set_index('hex_id').k for y in (1985, 2025))
# plantas nativas: 0 nenhuma coleta registrada, 1 alguma, 2 bem amostrada desde 2000 (mesma regra das fichas)
h = pd.read_csv(P/'vazios/dados/hexagonos_coleta_perda.csv', encoding='utf-8-sig').set_index('hex_id')
pl = (h.n > 0).astype(int) + h.c5.astype(int)
# paisagens: 1 chapadas, 2 montanhas, 3 carste, 4 ferro; onde há sobreposição, aparece a mais restrita
pa = {}
for k, v in [*[(1, IX['hex'][i]) for i in IX['hex'] if i.isdigit()], (2, IX['hex']['montanhas']), (3, IX['hex']['carste']), (4, IX['hex']['ferro'])]:
    for c in v: pa[c] = k
cs = sorted((cod(i), i) for i in c85.index); print('sem classe de coleta:', [i for i in c85.index if i not in pl.index][:9])
assert len(cs) == 21884
pl = pl.reindex(c85.index).fillna(0).astype(int)
B = duckdb.connect()
f = lambda q: B.sql(q.replace('BASE', f"'{BASE}'")).fetchall()
MURTA = 'Blepharocalyx salicifolius'
mu = {cod(r[0]) for r in f(f"SELECT DISTINCT hex_id FROM BASE WHERE nome_aceito_ffb='{MURTA}'")}
# cada mapa é um texto com um algarismo por hexágono, na mesma ordem; "pos" guarda as distâncias entre códigos, comprimidas em pares
pos, ant = [], 0
for c, _ in cs:
    d = c-ant; ant = c
    if pos and pos[-1][0] == d: pos[-1][1] += 1
    else: pos.append([d, 1])
M = {'c85': ''.join(str(c85[i]) for _, i in cs), 'c25': ''.join(str(c25[i]) for _, i in cs), 'pl': ''.join(str(pl[i]) for _, i in cs),
     'pa': ''.join(str(pa.get(c, 0)) for c, _ in cs), 'mu': ''.join(str(int(c in mu)) for c, _ in cs)}
assert M['mu'].count('1') == len(mu)

# ---------- 2. Números citados no texto, contados na base válida (_6) ----------
nat = "origem='nativa' AND em_analise"
n = dict(zip(('eventos', 'so_specieslink'), f("SELECT count(*), count(*) FILTER (fonte='speciesLink') FROM BASE")[0]))
n |= dict(zip(('nativas', 'especies', 'hexagonos'), f(f"SELECT count(*), count(DISTINCT nome_aceito_ffb), count(DISTINCT hex_id) FROM BASE WHERE {nat}")[0]))
n |= dict(zip(('mu_eventos', 'mu_hex', 'mu_desde', 'mu_2000', 'mu_sem_ano'), f(f"SELECT count(*), count(DISTINCT hex_id), min(ano), count(*) FILTER (ano>=2000), count(*) FILTER (ano IS NULL) FROM BASE WHERE nome_aceito_ffb='{MURTA}'")[0]))
n |= {'copias': json.load(open(P/'familias_especies/base_6/proveniencia.json'))['retirados'], 'grade': len(cs), 'agro85': M['c85'].count('3'), 'agro25': M['c25'].count('3')}
si = [x for x in csv.DictReader(open(FFB/'ffb_393.434_sinonimos.csv', encoding='utf-8-sig')) if x['nome_aceito'] == MURTA]
outros = {x['sinonimo'] for x in si if len(x['sinonimo'].split()) == 2}     # só nomes de espécie, sem variedades
n['mu_nomes'] = len(outros)
for v in ('apiculatus', 'villosus', 'canescens', 'acuminatus', 'acuminatissimus', 'sessilifolius'):  # os nomes que a página mostra
    assert f'Blepharocalyx {v}' in outros, v
(S/'inicio.json').write_text(json.dumps({'g': {k: IX[k] for k in ('q0', 'r0', 'nr', 'ox', 'oy', 'sy', 'lado')}, 'w': 1000, 'h': json.load(open(S/'recortes.json'))['mapa']['h'], 'pos': pos, 'm': M, 'n': n}, separators=(',', ':')))
tot = u[u.ano == 2025]; print('soma dos cinco grupos / área mapeada:', round(tot[list('abcde')].sum().sum()/tot.mapeada_ha.sum(), 4))
import hashlib
pv = {'gerado_por': 'scripts/preparar_inicio.py', 'numeros': n, 'pranchas': 'Flora Brasiliensis 14(1), estampas 6 e 47, colunas 425-426 (enviadas por Mario, 31/12/2026)',
      'sha256': {str(a.name): hashlib.sha256(a.read_bytes()).hexdigest() for a in (BASE, P/'colecao11/dados/perfil_hexagonos.csv', P/'vazios/dados/hexagonos_coleta_perda.csv', FFB/'ffb_393.434_sinonimos.csv')}}
(AQ/'dados/proveniencia_inicio.json').write_text(json.dumps(pv, ensure_ascii=False, indent=1))
print(n, (S/'inicio.json').stat().st_size, {k: {d: v.count(d) for d in sorted(set(v))} for k, v in M.items()})

# ---------- 3. Recortes das pranchas ----------
(S/'img').mkdir(exist_ok=True)
def corta(arq, cx, larg, nome, q=62, limpa=()):   # limpa: retângulos (em fração da imagem) onde aparece pedaço de outra figura; viram papel branco
    i = Image.open(glob.glob(str(FOTOS/f'*{arq}'))[0]).convert('RGB').crop(cx); i = i.resize((larg, round(larg*i.height/i.width)), Image.LANCZOS)
    # ponto branco por canal: o tom mais comum do papel vira branco, para a figura se fundir com o fundo da página
    hs = i.histogram(); br = [max(range(190, 256), key=lambda v: hs[c*256+v])-7 for c in range(3)]; i = i.point([min(255, round(v*255/br[c])) for c in range(3) for v in range(256)])
    for a, b, c, d in limpa: i.paste((255, 255, 255), (round(a*i.width), round(b*i.height), round(c*i.width), round(d*i.height)))
    i.save(S/f'img/{nome}.webp', quality=q, method=6); print(nome, i.size, (S/f'img/{nome}.webp').stat().st_size)
e = 3600/931; z = lambda *b: tuple(int(v*e) for v in b)
# a estampa aparece inteira na capa: o fundo é dividido pelo tom local do papel, para que a borda da foto não apareça. O traço não muda
from PIL import ImageFilter
import numpy as np
i = Image.open(glob.glob(str(FOTOS/'*P14P1N0047.jpg'))[0]).convert('L').crop(z(26, 120, 780, 1392)); i = i.resize((942, round(942*i.height/i.width)), Image.LANCZOS)
papel = i.resize((i.width//6, i.height//6)).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(12)).resize(i.size)
a = np.asarray(i, float)/np.asarray(papel, float); a = np.clip((a-.05)/.87, 0, 1)*255
y0, y1 = int(.83*a.shape[0]), int(.92*a.shape[0])      # sombra da dobra do livro, na margem esquerda; mais leve na altura da flor, para não apagar o traço
for l, k in ((slice(0, y0), 1.45), (slice(y0, y1), 1.12), (slice(y1, None), 1.45)): a[l, :45] = np.clip(a[l, :45]*k, 0, 255)
Image.fromarray(a.round().astype('uint8')).save(S/'img/prancha47.webp', quality=55, method=6); print('prancha47', i.size, (S/'img/prancha47.webp').stat().st_size)
corta('T14P1N0425-0426.jpg', (90, 817, 440, 839), 700, 'texto425', 60)
LIMPA = {'folha132': [(0, 0, .48, .08), (.8, 0, 1, .3)], 'folha133': [(0, .8, .33, 1), (.5, .92, .79, .98), (.84, 0, 1, .32), (.96, .86, 1, 1)], 'folha138': [(.85, .88, 1, 1), (0, 0, .07, .08)]}
for nome, b in {'folha132': (505, 508, 602, 706), 'folha133': (580, 392, 632, 598), 'folha138': (343, 612, 402, 738)}.items(): corta('P14P1N0006.jpg', z(*b), round((b[2]-b[0])*3), nome, 60, LIMPA[nome])
