"""
figura_vies_ifn.py: desenha o resultado de teste_vies_ifn.py.
Uso: python figura_vies_ifn.py <teste_vies_ifn_resultados.csv> <saida.png>
Requer: pandas, matplotlib.
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = pd.read_csv(sys.argv[1]); R = R[R.cenario == "principal"].set_index(["bioma", "medida"])
BIOMAS = ["Mata Atlântica", "Pampa", "Cerrado", "Caatinga", "Amazônia"]
TINTA, SEC, FAIXA, AZUL, FUNDO = "#0b0b0b", "#52514e", "#dddcd6", "#2a78d6", "#fcfcfb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TINTA, "axes.labelcolor": SEC,
                     "xtick.color": SEC, "ytick.color": TINTA})
fig, eixos = plt.subplots(1, 2, figsize=(12, 5), sharey=True, facecolor=FUNDO)
# (medida, título, inverter?, texto dos valores típicos). sem_registro é invertido para ler "tem árvore registrada"
paineis = [("area_basal", "Onde há árvores: quanta área basal nativa?", False, "{:.1f} × {:.1f} m²/ha"),
           ("sem_registro", "O ponto da malha tem árvore registrada?", True, "{:.0f}% × {:.0f}% dos pontos")]
for ax, (med, titulo, inv, fmt) in zip(eixos, paineis):
    ax.set_facecolor(FUNDO)
    for y, b in enumerate(BIOMAS):
        if (b, med) not in R.index:
            ax.text(50, y, "sem dados suficientes", ha="center", va="center", color=SEC, fontsize=9); continue
        r = R.loc[(b, med)]; ps, lo, hi, a, c = r.PS, r["nulo_p2.5"], r["nulo_p97.5"], r.tipico_pad, r.tipico_nao_pad
        if inv:
            ps, lo, hi, a, c = 100 - ps, 100 - hi, 100 - lo, 100 - a, 100 - c
        ax.barh(y, hi - lo, left=lo, height=.34, color=FAIXA)                      # faixa do acaso (95% dos mapas nulos)
        fora = ps < lo or ps > hi
        ax.plot(ps, y, "o", ms=10, mec=AZUL, mfc=AZUL if fora else FUNDO, mew=2)   # cheio = fora da faixa
        ax.text(62.5, y, fmt.format(a + 1e-6, c + 1e-6).replace(".", ","), va="center", fontsize=9, color=TINTA)
    ax.axvline(50, color=SEC, lw=.8, zorder=0); ax.set_xlim(38, 74); ax.set_ylim(len(BIOMAS) - .4, -.6)
    ax.set_xticks([40, 45, 50, 55, 60], ["40%", "45%", "50%\niguais", "55%", "60%"])
    ax.set_yticks(range(len(BIOMAS)), BIOMAS); ax.tick_params(length=0)
    ax.set_title(titulo, loc="left", fontsize=11, fontweight="bold")
    ax.text(62.5, -.5, "padronizável × não", fontsize=8.5, color=SEC)
    ax.set_xlabel("chance de o hexágono padronizável ter o valor maior", x=.31)
    [s.set_visible(False) for s in ax.spines.values()]
fig.suptitle("Hexágonos padronizáveis × não padronizáveis do mesmo domínio natural, medidos pelo IFN", x=.01, ha="left", fontsize=13, fontweight="bold")
fig.text(.01, .015, "Faixa cinza: 95% dos mapas aleatórios tão agregados quanto o real. Círculo cheio: fora dessa faixa. Pantanal: só 8 hexágonos com IFN, não testado.\n"
         "Direita: só UFs com 60% ou mais da malha com árvore registrada (sem MG, SP, SC, RS, MT, MS, PI e quase toda a Amazônia).",
         fontsize=8.5, color=SEC)
fig.tight_layout(rect=(0, .08, 1, .96)); fig.savefig(sys.argv[2], dpi=160, facecolor=FUNDO)

# O que pode quebrar: se a escala do IFN mudar e um valor passar de 60%, ele encosta no texto à direita; ajuste set_xlim e o 62.5.
