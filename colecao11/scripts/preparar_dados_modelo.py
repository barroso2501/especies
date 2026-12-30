"""
preparar_dados_modelo.py
Monta a tabela única do modelo de riqueza: uma linha por hexágono em cada conjunto de dados.
Conjuntos: s70 (principal), s60 e s80 (outras coberturas), s70_1985 (só eventos desde 1985) e
observada (riqueza observada, sem o corte de cobertura; mínimos de 20 eventos e 10 espécies).

Uso: python preparar_dados_modelo.py <raiz do projeto> <arquivo de saída .csv>
"""
import os, sys, json, hashlib, platform
import duckdb, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import riqueza_cobertura as rc
raiz, saida = sys.argv[1].rstrip("/"), sys.argv[2]
ARQ = {"base": f"{raiz}/familias_especies/base_6/ocorrencias_flora_integrada_6.parquet",
       "dominio": f"{raiz}/d10_base6/representatividade/hex_dominio_padronizavel.parquet",
       "perfil": f"{raiz}/colecao11/dados/perfil_hexagonos.csv", "d11": f"{raiz}/degradacao/dados/metricas_degradacao_d11.csv"}
con = duckdb.connect()
def contagens(extra=""):
    return con.execute(f"""SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM read_parquet('{ARQ['base']}') WHERE em_analise AND origem='nativa'
                           AND nome_aceito_ffb IS NOT NULL {extra} GROUP BY 1,2 ORDER BY 1,2""").df().groupby("hex_id", sort=True).f
def conjunto(grupos, nome, alvo):
    rc.ALVO = alvo; out = []                              # cobertura-alvo usada pela função riqueza
    for h, g in grupos:
        f = g.values; n = f.sum()
        if n < 20 or len(f) < 10: continue                # mínimos da D10
        if nome == "observada": out.append((nome, h, len(f), n, "observada")); continue
        s, m, c2 = rc.riqueza(f)
        if c2 >= alvo and np.isfinite(s): out.append((nome, h, s, n, "rarefeito" if m <= n else "extrapolado"))
    return pd.DataFrame(out, columns=["conjunto", "hex_id", "S", "eventos", "modo"])
todos = contagens(); desde85 = contagens("AND ano>=1985")
R = pd.concat([conjunto(todos, "s70", .7), conjunto(todos, "s60", .6), conjunto(todos, "s80", .8),
               conjunto(desde85, "s70_1985", .7), conjunto(todos, "observada", 0)])
# covariáveis: nativa de 2024 e de 1985; secundária e fogo de 2024 sobre a nativa total e por grupo (mínimo de 400 ha)
dom = pd.read_parquet(ARQ["dominio"])[["hex_id", "q", "r", "frac_brasil", "bioma", "cd_dominio", "nm_dominio"]]
per = pd.read_csv(ARQ["perfil"], encoding="utf-8-sig")
n24 = per[per.ano == 2024][["hex_id", "nativa_pct", "terrestre_ha"]]; n85 = per[per.ano == 1985][["hex_id", "nativa_pct"]].rename(columns={"nativa_pct": "nativa_1985"})
d = pd.read_csv(ARQ["d11"], encoding="utf-8-sig"); d = d[d.ano == 2024].copy()
d["fogo"] = sum((d[f"fogo_pct_{g}"]*d[f"nat_{g}_ha"]).fillna(0) for g in "FSC")/d.nativa_FSC_ha.where(d.nativa_FSC_ha >= 400)
d["sec"] = d.sec_pct.where(d.nativa_FSC_ha >= 400)
for g in "FSC":
    ok = d[f"nat_{g}_ha"] >= 400; d[f"fogo_{g}"] = d[f"fogo_pct_{g}"].where(ok); d[f"sec_{g}"] = d[f"sec_pct_{g}"].where(ok)
d = d[["hex_id", "fogo", "sec"]+[f"{m}_{g}" for m in ("fogo", "sec") for g in "FSC"]]
T = R.merge(dom, on="hex_id").merge(n24, how="left").merge(n85, how="left").merge(d, how="left").dropna(subset=["bioma", "cd_dominio", "nativa_pct"])
# parte dos eventos que é da espécie mais registrada (levantamentos de uma espécie só derrubam a cobertura-alvo)
T = T.merge((todos.max()/todos.sum()).rename("dominante").reset_index(), how="left")
# coordenadas em km (hexágonos vizinhos a 21,5 km) e bloco de 5 x 5 hexágonos
T["x"], T["y"] = 21.5*(T.q+T.r/2), 21.5*np.sqrt(3)/2*T.r
T["bloco"] = (T.q//5).astype(str)+"_"+(T.r//5).astype(str)
T.to_csv(saida, index=False)
json.dump({"python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__, "duckdb": duckdb.__version__,
           "sha256": {k: hashlib.file_digest(open(v, "rb"), "sha256").hexdigest() for k, v in ARQ.items()}}, open(saida.replace(".csv", "_proveniencia.json"), "w"), indent=2)
print(T.pivot_table(index="bioma", columns="conjunto", values="S", aggfunc="size").to_string()); print(T[T.conjunto == "s70"].isna().sum()[lambda x: x > 0].to_dict(), T.terrestre_ha.min())
