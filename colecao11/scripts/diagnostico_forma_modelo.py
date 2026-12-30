"""
diagnostico_forma_modelo.py
Mede o que condiciona a FORMA do modelo de riqueza por hexágono. NÃO ajusta modelo e NÃO cruza a riqueza com
nativa, fogo ou secundária: assim a escolha da forma não é contaminada pelo resultado.

Uso: python diagnostico_forma_modelo.py <raiz do projeto> <pasta de saída>
Requer: duckdb, numpy, pandas, scipy.
"""
import os, sys, json, hashlib, platform
from multiprocessing import Pool
import duckdb, numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from riqueza_cobertura import riqueza, erro, ALVO
raiz, saida = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
MIN_HA, REPET, SEMENTE = 400, 100, 20261230   # cobertura da D10, área mínima da D11, reamostragens, semente
ARQ = {"base": f"{raiz}/familias_especies/base_6/ocorrencias_flora_integrada_6.parquet",
       "dominio": f"{raiz}/d10_base6/representatividade/hex_dominio_padronizavel.parquet",
       "perfil": f"{raiz}/colecao11/dados/perfil_hexagonos.csv",
       "d11": f"{raiz}/degradacao/dados/metricas_degradacao_d11.csv"}

# ---------- 1. eventos por espécie e hexágono (mesmo filtro da D10) ----------
con = duckdb.connect()
filtro = "em_analise AND origem='nativa' AND nome_aceito_ffb IS NOT NULL"
fs = con.execute(f"SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM read_parquet('{ARQ['base']}') WHERE {filtro} GROUP BY 1,2 ORDER BY 1,2").df()
anos = con.execute(f"""SELECT hex_id, median(ano) ano_mediano, avg((ano<1985)::int) frac_antes_1985
                       FROM read_parquet('{ARQ['base']}') WHERE {filtro} GROUP BY 1""").df()

# ---------- 2. riqueza a 70% de cobertura, com erro (funções em riqueza_cobertura.py) ----------
def um_hexagono(arg):
    i, h, f = arg
    if f.sum() < 20 or len(f) < 10: return None           # mínimos da D10
    s, m, c2 = riqueza(f)
    if c2 < ALVO: return None
    # semente própria por hexágono: o resultado não depende da ordem nem do número de processos
    return h, f.sum(), len(f), s, m, "rarefeito" if m <= f.sum() else "extrapolado", erro(f, np.random.default_rng([SEMENTE, i]), REPET)
with Pool() as pool:
    linhas = [x for x in pool.map(um_hexagono, [(i, h, g.values) for i, (h, g) in enumerate(fs.groupby("hex_id", sort=True).f)], chunksize=50) if x]
R = pd.DataFrame(linhas, columns=["hex_id", "eventos", "S_obs", "S_07", "m_07", "modo", "erro_log"])

# ---------- 3. junta domínio, nativa, fogo e secundária de 2024 ----------
dom = pd.read_parquet(ARQ["dominio"])[["hex_id", "q", "r", "frac_brasil", "bioma", "cd_dominio", "nm_dominio"]]
per = pd.read_csv(ARQ["perfil"], encoding="utf-8-sig"); per = per[per.ano == 2024][["hex_id", "nativa_pct"]]
d = pd.read_csv(ARQ["d11"], encoding="utf-8-sig"); d = d[d.ano == 2024].drop(columns=["bioma", "frac_br", "ano"], errors="ignore")
d["fogo_total"] = sum((d[f"fogo_pct_{g}"]*d[f"nat_{g}_ha"]).fillna(0) for g in "FSC")/d.nativa_FSC_ha.where(d.nativa_FSC_ha > 0)
for g in "FSC":                                           # regra da D11: grupo com menos de 400 ha fica sem valor
    d.loc[d[f"nat_{g}_ha"] < MIN_HA, [f"fogo_pct_{g}", f"sec_pct_{g}"]] = np.nan
d.loc[d.nativa_FSC_ha < MIN_HA, ["sec_pct", "fogo_total"]] = np.nan
T = dom.merge(per, how="left").merge(d, how="left").merge(anos, how="left").merge(R, on="hex_id", how="left")
T["pad"] = T.S_07.notna()
P = T[T.pad & T.bioma.notna() & T.cd_dominio.notna()].copy()

# ---------- 4. resumos por bioma ----------
def vif(t):
    """Fator de inflação da variância, em postos."""
    t = t.dropna(); X = t.apply(rankdata).values
    return dict(zip(t.columns, np.diag(np.linalg.inv(np.corrcoef(X.T))).round(1)))
def entre_dominios(v, g):
    """Fração da variação (em postos) que é diferença entre domínios."""
    x = pd.Series(rankdata(v), index=g.values); return 1-((x-x.groupby(level=0).transform("mean"))**2).sum()/((x-x.mean())**2).sum()
def moran(t, z, dist):
    """Índice de Moran entre pares separados por exatamente 'dist' hexágonos, nos três eixos da grade."""
    mapa = dict(zip(zip(t.q, t.r), z)); a = []
    for (q, r), v in mapa.items():
        for dq, dr in ((dist, 0), (0, dist), (dist, -dist)):
            w = mapa.get((q+dq, r+dr))
            if w is not None: a.append(v*w)
    return (np.mean(a)/np.var(z), len(a)) if a else (np.nan, 0)
res, col, esp = [], [], []
for b, t in P.groupby("bioma"):
    c = t.groupby("cd_dominio").size(); todos = T[T.bioma == b]
    y = np.log(t.S_07); dentro = y-y.groupby(t.cd_dominio).transform("mean")
    res.append(dict(bioma=b, padronizaveis=len(t), dominios=todos.cd_dominio.nunique(), dominios_com_pad=len(c), dom_menos_10=(c < 10).sum(),
        dom_menos_20=(c < 20).sum(), menor=c.min(), blocos_5x5=t.assign(a=t.q//5, b=t.r//5).drop_duplicates(["a", "b"]).shape[0],
        pct_extrapolado=100*(t.modo == "extrapolado").mean(), S07_mediana=t.S_07.median(), S07_p5=t.S_07.quantile(.05), S07_p95=t.S_07.quantile(.95),
        assimetria=t.S_07.skew(), assimetria_log=y.skew(), erro_raref=t.erro_log[t.modo == "rarefeito"].median(), erro_extrap=t.erro_log[t.modo == "extrapolado"].median(),
        sem_erro=t.erro_log.isna().sum(), frac_erro_na_variancia=(t.erro_log**2).mean()/y.var(), rho_S07_eventos=spearmanr(t.S_07, t.eventos)[0],
        rho_S07_eventos_raref=spearmanr(*t.loc[t.modo == "rarefeito", ["S_07", "eventos"]].values.T)[0],
        rho_extrap_nativa=spearmanr(t.modo == "extrapolado", t.nativa_pct, nan_policy="omit")[0],
        ano_mediano=t.ano_mediano.median(), pct_eventos_antes_1985=100*t.frac_antes_1985.mean(), hex_maioria_antes_1985=(t.frac_antes_1985 > .5).sum(),
        S07_entre_dominios=entre_dominios(t.S_07, t.cd_dominio), nativa_entre_dominios=entre_dominios(t.nativa_pct, t.cd_dominio),
        hex_parciais=(t.frac_brasil < .9).sum()))
    tr = t[["fogo_pct_F", "fogo_pct_S", "fogo_pct_C"]].notna()
    v1, v2 = vif(t[["nativa_pct", "sec_pct", "fogo_total"]]), vif(t[["nativa_pct", "sec_pct_F", "fogo_pct_F"]])
    rho = lambda a, b_: t[[a, b_]].corr("spearman").iloc[0, 1]
    dd = t[["nativa_pct", "sec_pct"]].groupby(t.cd_dominio).rank(pct=True)
    col.append(dict(bioma=b, n=len(t), n_sec_total=t.sec_pct.notna().sum(), n_F=tr.fogo_pct_F.sum(), n_S=tr.fogo_pct_S.sum(), n_C=tr.fogo_pct_C.sum(), n_tres=tr.all(axis=1).sum(),
        vif_nat=v1["nativa_pct"], vif_sec=v1["sec_pct"], vif_fogo=v1["fogo_total"], vifF_nat=v2["nativa_pct"], vifF_sec=v2["sec_pct_F"], vifF_fogo=v2["fogo_pct_F"],
        rho_nat_sec=rho("nativa_pct", "sec_pct"), rho_nat_sec_dentro=dd.corr().iloc[0, 1], rho_nat_fogo=rho("nativa_pct", "fogo_total"), rho_nat_secF=rho("nativa_pct", "sec_pct_F")))
    for k in (1, 2, 3, 4, 6, 8, 12, 16):
        a, n = moran(t, (y-y.mean()).values, k); e, _ = moran(t, dentro.values, k)
        esp.append(dict(bioma=b, distancia_hex=k, km=round(21.5*k), pares=n, moran_log_S07=a, moran_dentro_do_dominio=e))
res, col, esp = map(pd.DataFrame, (res, col, esp))
T.loc[T.pad, ["hex_id", "eventos", "S_obs", "S_07", "m_07", "modo", "erro_log", "ano_mediano", "frac_antes_1985"]].to_csv(f"{saida}/riqueza_07_por_hexagono.csv", index=False)
for nome, t in (("resumo", res), ("colinearidade", col), ("espacial", esp)): t.round(3).to_csv(f"{saida}/forma_modelo_{nome}.csv", index=False)
json.dump({"alvo": ALVO, "area_minima_ha": MIN_HA, "reamostragens": REPET, "semente": SEMENTE, "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
  "duckdb": duckdb.__version__, "sha256": {k: hashlib.file_digest(open(v, "rb"), "sha256").hexdigest() for k, v in ARQ.items()}}, open(f"{saida}/proveniencia_forma_modelo.json", "w"), indent=2)
print("padronizáveis:", len(R), "| por modo:", R.modo.value_counts().to_dict())
for t in (res.T, col.T, esp): print(t.round(2).to_string())

# ---------- 5. alternativas: mínimo de eventos, e nativa dividida em primária e secundária (% do hexágono) ----------
P["primaria_hex"], P["secundaria_hex"] = P.nativa_pct*(1-P.sec_pct/100), P.nativa_pct*P.sec_pct/100
alt = []
for b, t in P.groupby("bioma"):
    x = dict(bioma=b)
    for lim in (20, 100, 200, 500):                       # quantos ficam e quanto a riqueza ainda acompanha o esforço
        g = t[t.eventos >= lim]; x[f"n_{lim}"] = len(g); x[f"rho_{lim}"] = spearmanr(g.S_07, g.eventos)[0]
        x[f"inclinacao_{lim}"] = np.polyfit(np.log(g.eventos), np.log(g.S_07), 1)[0]
    v = vif(t[["primaria_hex", "secundaria_hex", "fogo_total"]])
    x.update(vif_primaria=v["primaria_hex"], vif_secundaria=v["secundaria_hex"], vif_fogo=v["fogo_total"],
             rho_eventos_nativa=spearmanr(t.eventos, t.nativa_pct, nan_policy="omit")[0], rho_eventos_sec=spearmanr(t.eventos, t.sec_pct, nan_policy="omit")[0],
             rho_eventos_fogo=spearmanr(t.eventos, t.fogo_total, nan_policy="omit")[0],
             hex_20_eventos_10_especies=int((T.bioma[T.hex_id.isin(fs.groupby("hex_id").f.agg(["sum", "size"]).query("sum>=20 and size>=10").index)] == b).sum()))
    alt.append(x)
alt = pd.DataFrame(alt); alt.round(3).to_csv(f"{saida}/forma_modelo_alternativas.csv", index=False); print(alt.T.round(2).to_string())
