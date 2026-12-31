"""preparar_relevo_leve.py - versão leve do relevo nacional para a primeira tela (metade das linhas e colunas, altitude arredondada a 10 m).
Uso: python preparar_relevo_leve.py     A versão completa continua a servir às fichas das chapadas."""
import base64, gzip, json
from pathlib import Path
import numpy as np
S = Path(__file__).resolve().parent.parent/'pagina'; j = json.load(open(S/'relevo_nacional.json')); ab = lambda k: gzip.decompress(base64.b64decode(j[k])); fe = lambda v: base64.b64encode(gzip.compress(v.tobytes(), 9, mtime=0)).decode(); nx, ny = j['nx'], j['ny']
z = j['zmin']+np.cumsum(np.frombuffer(ab('z'), '<i2').reshape(ny, nx).astype(int), axis=1)*j['zesc']; z = z[::2, ::2]; o = {k: j[k] for k in ('oeste', 'norte', 'fonte', 'sha256_grade')}; Z = np.round((z-z.min())/10).astype(int)
o |= {'nx': z.shape[1], 'ny': z.shape[0], 'dx': 2*j['dx'], 'dy': 2*j['dy'], 'grau': 2*j['grau'], 'zmin': float(z.min()), 'zesc': 10., 'z': fe(np.diff(Z, axis=1, prepend=0).astype('<i2'))}
for k in ('cod', 'uid', 'uso', 'ap', 'cev'): o[k] = fe(np.frombuffer(ab(k), 'u1').reshape(ny, nx)[::2, ::2])
u = lambda q, c: set(np.unique(np.frombuffer(gzip.decompress(base64.b64decode(q['uid'])), 'u1')))-{255}; assert u(o, 0) == u(j, 0), ('chapada sumiu na versão leve', u(j, 0)-u(o, 0))
(S/'relevo_leve.json').write_text(json.dumps(o, separators=(',', ':'), ensure_ascii=False), encoding='utf-8'); print((S/'relevo_leve.json').stat().st_size)
