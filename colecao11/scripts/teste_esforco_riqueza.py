"""
teste_esforco_riqueza.py
Pergunta: a riqueza a 70% de cobertura (S70) ainda depende do esforço? NÃO usa nativa, fogo nem secundária.
 1. Confere o cálculo: sorteia eventos sem reposição e compara com a fórmula.
 2. Reduz o esforço de hexágonos bem amostrados e recalcula S70 de duas formas:
      ao acaso  = sorteia eventos soltos (o que a teoria supõe);
      por ano   = sorteia ANOS inteiros de coleta (mais parecido com o que é coletar menos num hexágono).
    Se S70 cai só quando a redução é por ano, o método está certo e a coleta agrupada é que o torna dependente do esforço.
 3. Mede a seleção: quanto da relação com o esforço vem de só entrarem hexágonos com cobertura >= 0,7.

Uso: python teste_esforco_riqueza.py <raiz do projeto> <pasta de saída com riqueza_07_por_hexagono.csv>
"""
import os, sys
from multiprocessing import Pool
import duckdb, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from riqueza_cobertura import riqueza, ALVO
raiz, saida = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
SEMENTE, FRACOES, REPET, MIN_EVENTOS = 20261230, (0.5, 0.25, 0.1), 20, 500
R = pd.read_csv(f"{saida}/riqueza_07_por_hexagono.csv")
dom = pd.read_parquet(f"{raiz}/d10_base6/representatividade/hex_dominio_padronizavel.parquet")[["hex_id", "bioma"]]
R = R.merge(dom, how="left").dropna(subset=["bioma"])
alvo = R[(R.eventos >= MIN_EVENTOS) & (R.modo == "rarefeito")]
con = duckdb.connect(); con.register("alvo", alvo[["hex_id"]])
E = con.execute(f"""SELECT hex_id, coalesce(ano,-1) ano, nome_aceito_ffb sp FROM read_parquet('{raiz}/familias_especies/base_6/ocorrencias_flora_integrada_6.parquet')
  JOIN alvo USING (hex_id) WHERE em_analise AND origem='nativa' AND nome_aceito_ffb IS NOT NULL ORDER BY 1,2,3""").df()

def cont(sp): return np.bincount(sp)[np.bincount(sp) > 0]
def um(arg):
    i, h, sp, ano = arg; rng = np.random.default_rng([SEMENTE, i]); n = len(sp); cheio, m, _ = riqueza(cont(sp)); out = []
    # 1. conferência por sorteio: média de espécies em m eventos e chance de o evento seguinte ser de espécie já vista
    mi = int(round(m)); S = np.empty(200); C = np.empty(200)
    for k in range(200):
        p = rng.permutation(n); S[k] = len(np.unique(sp[p[:mi]])); C[k] = np.isin(sp[p[mi:]], sp[p[:mi]]).mean() if mi < n else np.nan
    conf = (h, cheio, S.mean(), C.mean())
    # 2. redução do esforço
    U = np.unique(ano)
    for fr in FRACOES:
        for tipo in ("ao acaso", "por ano"):
            for _ in range(REPET):
                if tipo == "ao acaso": idx = rng.permutation(n)[:int(n*fr)]
                else:                                      # junta anos inteiros, em ordem sorteada, até a fração pedida
                    guarda, tot = [], 0
                    for u in rng.permutation(U):
                        j = np.flatnonzero(ano == u); guarda.append(j); tot += len(j)
                        if tot >= n*fr: break
                    idx = np.concatenate(guarda)
                    if len(idx) > 1.5*n*fr: continue       # um único ano muito grande: não representa a fração
                f = cont(sp[idx])
                if f.sum() < 20 or len(f) < 10: continue
                s, _, c2 = riqueza(f)
                out.append((h, fr, tipo, len(idx), len(f), s/cheio if np.isfinite(s) else np.nan, c2 >= ALVO))
    return conf, out
if __name__ == "__main__":
    tarefas = [(i, h, pd.factorize(g.sp)[0], g.ano.values) for i, (h, g) in enumerate(E.groupby("hex_id", sort=True))]
    with Pool() as p: res = p.map(um, tarefas, chunksize=5)
    C = pd.DataFrame([r[0] for r in res], columns=["hex_id", "S70_formula", "S70_sorteio", "cobertura_sorteio"])
    print(f"hexágonos testados: {len(C)} | fórmula ÷ sorteio: {(C.S70_formula/C.S70_sorteio).describe()[['mean','min','max']].round(4).to_dict()} | cobertura no sorteio: {C.cobertura_sorteio.mean():.4f}")
    D = pd.DataFrame([x for r in res for x in r[1]], columns=["hex_id", "fracao", "tipo", "eventos", "S_obs", "razao", "padronizavel"]).merge(dom)
    # uma linha por hexágono: mediana das repetições, só com as que continuam padronizáveis e com todas
    todas = D.groupby(["bioma", "fracao", "tipo", "hex_id"]).agg(razao=("razao", "median"), pad=("padronizavel", "mean")).reset_index()
    so = D[D.padronizavel].groupby(["bioma", "fracao", "tipo", "hex_id"]).razao.median().rename("razao_pad").reset_index()
    J = todas.merge(so, how="left")
    def r(g): return pd.Series(dict(hexagonos=len(g), razao_todas=g.razao.median(), razao_se_padronizavel=g.razao_pad.median(), pct_continua_padronizavel=100*g["pad"].mean()))
    tab = pd.concat([J.groupby(["bioma", "fracao", "tipo"]).apply(r, include_groups=False), pd.concat({"Todos": J.groupby(["fracao", "tipo"]).apply(r, include_groups=False)}, names=["bioma"])]).reset_index()
    tab.round(3).to_csv(f"{saida}/forma_modelo_teste_esforco.csv", index=False); print(tab.round(2).to_string())
    # 3. inclinação de S70 com o esforço (log-log), por modo, e quantos eventos por espécie
    for b, g in R.groupby("bioma"):
        for nome, t in (("todos", g), ("rarefeito", g[g.modo == "rarefeito"]), (">=500 eventos", g[g.eventos >= 500])):
            print(b, nome, len(t), "Spearman", round(t.S_07.corr(t.eventos, method="spearman"), 2), "inclinação log-log", round(np.polyfit(np.log(t.eventos), np.log(t.S_07), 1)[0], 2))
