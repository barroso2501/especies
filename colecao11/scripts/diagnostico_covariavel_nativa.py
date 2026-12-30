"""
diagnostico_covariavel_nativa.py

Diagnóstico da decisão de usar a cobertura nativa como covariável da riqueza (D10, 29/12/2026). Não ajusta modelo de riqueza.
Responde, por bioma:
  1. sobreposição: que parte dos hexágonos do domínio tem cobertura nativa dentro da faixa coberta pelos padronizáveis do mesmo
     domínio (percentis 5 a 95, com folga de 2 pontos)? Fora dela, a covariável só extrapola;
  2. redundância: correlação (Spearman, dentro do domínio) entre a nativa de 2024, a de 1985 e a perda;
  3. seleção que sobra: entre padronizáveis, a cobertura amostral e o número de eventos ainda acompanham a nativa?
  4. peso da classe 77 na nativa.
Uso: python diagnostico_covariavel_nativa.py <raiz_do_projeto> <pasta_saida>
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

R, S = Path(sys.argv[1]), Path(sys.argv[2]); PAD = "pad_0.7_todos os anos"
ANO = 2024       # ano principal da covariável (decisão do Mario, 29/12/2026)
FOLGA = 2        # pontos percentuais: evita chamar de "fora da faixa" um hexágono com 100% de nativa quando a faixa vai até 99,5%
p = pd.read_csv(R / "colecao11/dados/perfil_hexagonos.csv")
p["c77"] = p.c77_ha; n = p.pivot(index="hex_id", columns="ano", values="nativa_pct").add_prefix("n")
n["n_ano"] = n[f"n{ANO}"]; n["perda"] = n.n1985 - n.n_ano
u = p[p.ano == ANO].set_index("hex_id")[["c77", "nativa_ha"]]
h = (pd.read_parquet(R / "d10_base6/representatividade/hex_dominio_padronizavel.parquet").set_index("hex_id").join(n).join(u)
     .join(pd.read_parquet(R / "d10_base6/niveis/hex_cobertura_base5_base6.parquet").set_index("hex_id")[["eventos_base_6", "cob_2n_base_6"]]))
h = h[h.n_ano.notna()]


def rho(x, a, c):
    """Spearman dentro do domínio: posto em cada domínio, menos a média do domínio."""
    y = x[[a, c, "cd_dominio"]].dropna(); g = y.groupby("cd_dominio")
    return (g[a].rank(pct=True) - .5).corr(g[c].rank(pct=True) - .5)


lin, dom = [], []
for bio, x in h.groupby("bioma"):
    dentro = pd.Series(False, x.index)
    for d, y in x.groupby("cd_dominio"):
        s = y.n_ano[y[PAD]]
        if len(s) >= 5:                                         # com menos de 5 padronizáveis não há faixa utilizável
            dentro[y.index] = y.n_ano.between(s.quantile(.05) - FOLGA, s.quantile(.95) + FOLGA)
        dom.append({"bioma": bio, "dominio": y.nm_dominio.iloc[0], "hexagonos": len(y), "padronizaveis": len(s),
                    "faixa_p5": round(s.quantile(.05), 1), "faixa_p95": round(s.quantile(.95), 1),
                    "pct_na_faixa": round(100 * dentro[y.index].mean(), 1)})
    q = x[x[PAD]]
    lin.append({"bioma": bio, "padronizaveis": len(q), "pct_hex_na_faixa": 100 * dentro.mean(),
                "pct_padronizaveis_acima_90": 100 * (q.n_ano > 90).mean(), "pct_hex_acima_90": 100 * (x.n_ano > 90).mean(),
                "rho_ano_1985": rho(x, "n_ano", "n1985"), "rho_ano_perda": rho(x, "n_ano", "perda"),
                "rho_nativa_eventos_pad": rho(q, "n_ano", "eventos_base_6"), "rho_nativa_cobertura_pad": rho(q, "n_ano", "cob_2n_base_6"),
                "pct_77_na_nativa": 100 * x.c77.sum() / x.nativa_ha.sum(), "hex_77_acima_10pct": int((x.c77 > .1 * x.nativa_ha).sum())})
L = pd.DataFrame(lin).round(2); D = pd.DataFrame(dom)
L.to_csv(S / "diagnostico_covariavel_nativa.csv", index=False, encoding="utf-8-sig")
D.to_csv(S / "diagnostico_covariavel_por_dominio.csv", index=False, encoding="utf-8-sig")
print(L.T.to_string()); print(D.sort_values("pct_na_faixa").head(16).to_string())
# O que pode quebrar: base errada de padronizáveis. A soma da coluna padronizaveis tem de dar 3.182 ou pouco menos.
