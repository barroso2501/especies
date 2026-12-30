"""troca_de_hexagono.py - chance de um registro cair no hexágono errado, dado o erro da localização.
Supõe pontos uniformes na grade e erro de tamanho fixo em direção ao acaso. Uso: python troca_de_hexagono.py <gerar_grade_hex_40k_albers.py>"""
import sys, importlib.util, numpy as np
s = importlib.util.spec_from_file_location('g', sys.argv[1]); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
a = np.random.default_rng(20261230); n = 1_000_000                       # semente fixa
x, y = g.X0 + a.uniform(0, 1e6, n), g.Y0 + a.uniform(0, 1e6, n); t = a.uniform(0, 2*np.pi, n)
q0, r0 = g.xy_para_hex(x, y)
for km in (0.5, 1, 3, 5, 10):
    q, r = g.xy_para_hex(x + km*1e3*np.cos(t), y + km*1e3*np.sin(t))
    print(f'erro de {km} km: {100*np.mean((q != q0) | (r != r0)):.1f}% trocam de hexágono')
# O que pode quebrar: grade com outro lado; confira se 1 km dá perto de 6%.
