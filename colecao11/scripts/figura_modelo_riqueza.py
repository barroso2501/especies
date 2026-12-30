"""
figura_modelo_riqueza.py  Desenha o efeito da nativa sobre a riqueza, por bioma e versão do modelo.
Uso: python figura_modelo_riqueza.py <pasta modelo_riqueza>
"""
import sys, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
p = sys.argv[1]; e = pd.read_csv(f"{p}/modelo_efeitos.csv"); e = e[(e.modelo == "nativa_pct") & (e.variavel == "nativa_pct")]
biomas = ["Amazônia", "Caatinga", "Cerrado", "Mata Atlântica"]
# versões mostradas: (rótulo, recorte, com domínios, com termo espacial, cor)
V = [("Principal: com domínios", "principal", True, True, "#1b5e8a"), ("Sem domínios", "principal", False, True, "#1b5e8a"),
     ("Com domínios, sem termo espacial", "principal", True, False, "#1b5e8a"), ("500 eventos ou mais", "500 eventos ou mais", True, True, "#777777"),
     ("Riqueza observada, sem corte de cobertura", "riqueza observada, sem corte", True, True, "#777777"), ("Sem o esforço no modelo", "sem esforço no modelo", True, True, "#c0561f")]
fig, ax = plt.subplots(1, 4, figsize=(13, 3.8), sharey=True)
for a, b in zip(ax, biomas):
    g = e[e.bioma == b]
    for i, (rot, ver, dom, esp, cor) in enumerate(V):
        r = g[(g.versao == ver) & (g.dominios == dom) & (g.espacial == esp)].iloc[0]
        a.plot([100*(r.inf-1), 100*(r["sup"]-1)], [-i, -i], color=cor, lw=2); a.plot(100*(r.razao-1), -i, "o", color=cor)
    q = g[g.versao == "principal"].iloc[0]
    a.axvline(0, color="k", lw=.8); a.set_title(f"{b}\nnativa de {q.p25:.0f}% para {q.p75:.0f}%", fontsize=10); a.set_xlim(-50, 55); a.grid(axis="x", alpha=.3); a.set_xlabel("diferença na riqueza (%)")
ax[0].set_yticks([-i for i in range(len(V))], [v[0] for v in V])
fig.tight_layout(); fig.savefig(f"{p}/efeito_nativa_por_versao.png", dpi=160)
