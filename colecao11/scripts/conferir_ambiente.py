"""
conferir_ambiente.py
Confere o CSV de relevo, clima e solo exportado pelo GEE (ambiente_por_hexagono.js) e grava a tabela limpa.
NÃO compara com a riqueza: isso só acontece no modelo, seguindo plano_relevo_clima.md.

Uso: python conferir_ambiente.py <ambiente_hexagonos.csv> <perfil_hexagonos.csv> <pasta de saída>
     Aceita vários arquivos de lotes: coloque um asterisco no nome, entre aspas.
"""
import sys, glob, hashlib, json, platform
import numpy as np, pandas as pd
padrao, perfil, saida = sys.argv[1:4]
arquivos = sorted(glob.glob(padrao)); assert arquivos, "nenhum arquivo encontrado"
d = pd.concat([pd.read_csv(a) for a in arquivos], ignore_index=True)
p = pd.read_csv(perfil, encoding="utf-8-sig"); p = p[p.ano == 2024][["hex_id", "terrestre_ha", "total_ha"]]
linhas = []
def diz(ok, texto): linhas.append(("OK    " if ok else "ERRO  ")+texto)

# 1. hexágonos: quantidade e repetição
teste = len(d) <= 14
diz(len(d) == (14 if teste else 21884), f"{len(d)} hexágonos (esperado: {'14, rodada de teste' if teste else '21.884'})")
diz(d.hex_id.is_unique and d.hex_id.isin(p.hex_id).all(), "hex_id sem repetição e todos presentes no perfil")
# 2. a parte terrestre tem de bater com a já calculada na tabela de áreas (outra extração, outro tamanho de pixel)
j = d.merge(p, on="hex_id"); dif = (j.frac_terra-j.terrestre_ha/j.total_ha).abs()
diz(dif.quantile(.99) < .01, f"parte terrestre contra o perfil: diferença mediana {dif.median():.4f}, percentil 99 {dif.quantile(.99):.4f}, máxima {dif.max():.4f}")
# 3. faixas plausíveis para o Brasil: valor fora delas indica escala ou banda errada
FAIXA = {"altitude_media": (-20, 2500), "declividade_media": (0, 35), "prec_anual": (250, 5000), "deficit_anual": (0, 2000),
         "temp_media": (8, 30), "prec_sazonalidade": (0, 160), "areia_pct": (0, 100), "argila_pct": (0, 100)}
for c, (a, b) in FAIXA.items():
    if c not in d: linhas.append(f"AVISO {c}: coluna ausente"); continue
    v = d[c].dropna(); fora = ((v < a) | (v > b)).sum()
    diz(fora == 0 and len(v) > 0, f"{c}: de {v.min():.1f} a {v.max():.1f}, mediana {v.median():.1f}; fora da faixa: {fora}; vazios: {d[c].isna().sum()}")
if "areia_pct" in d: diz((d.areia_pct+d.argila_pct).max() <= 100.5, "areia + argila até 100%")
# 4. cobertura: hexágonos com menos de 80% da terra com dado ficam marcados, não apagados
d["altitude_desvio"] = np.sqrt((d.altitude2_media-d.altitude_media**2).clip(lower=0))
d["ambiente_ok"] = (d.cob_relevo >= .8) & (d.cob_clima >= .8)
linhas.append(f"INFO  hexágonos com dado suficiente: {d.ambiente_ok.sum()} de {len(d)}; por bioma, sem dado suficiente: {d[~d.ambiente_ok].bioma.value_counts().to_dict()}")
d.drop(columns="altitude2_media").to_csv(f"{saida}/ambiente_hexagonos_limpo.csv", index=False)
open(f"{saida}/conferencia_ambiente.txt", "w").write("\n".join(linhas)+"\n")
json.dump({"python": platform.python_version(), "pandas": pd.__version__, "sha256": {a.split("/")[-1]: hashlib.file_digest(open(a, "rb"), "sha256").hexdigest() for a in arquivos+[perfil]}},
          open(f"{saida}/proveniencia_ambiente.json", "w"), indent=2)
print("\n".join(linhas))
