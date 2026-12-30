"""
estado_hexagonos_especie.py - estado (cobertura, fogo, secundária, esforço de coleta) dos hexágonos com registro de UMA espécie.
Compara com hexágonos da mesma região: dentro do polígono convexo dos registros, mesmo bioma, sem registro da espécie.
A comparação principal pareia por esforço (nº de eventos de nativas), porque só há registro onde alguém coletou.

Uso: python estado_hexagonos_especie.py "<Nome aceito na FFB>" <base_6.parquet> <hex_40k_albers.parquet> <perfil_hexagonos.csv>
            <metricas_degradacao_d11_2024.csv> <hex_cobertura_base5_base6.parquet> <pasta_saida>
Requer: duckdb, numpy, pandas, geopandas.
"""
import sys, json, hashlib
import duckdb, numpy as np, pandas as pd, geopandas as gpd
nome, base, grade, perfil, degr, cob, saida = sys.argv[1:8]
SEMENTE, SORTEIOS = 20261230, 4999

# 1. Registros da espécie por hexágono: quantos, primeiro e último ano
oc = duckdb.execute(f"""SELECT hex_id, count(*) registros, min(ano) primeiro_ano, max(ano) ultimo_ano,
    count(*) FILTER (WHERE ano>=2000) registros_desde_2000, count(*) FILTER (WHERE ano IS NULL) sem_ano,
    count(*) FILTER (WHERE tipo_evidencia<>'especime') nao_especime
    FROM read_parquet('{base}') WHERE nome_aceito_ffb=? AND em_analise GROUP BY 1""", [nome]).df()

# 2. Cobertura nativa por ano (Coleção 11), uma linha por hexágono
p = pd.read_csv(perfil)
w = p.pivot(index="hex_id", columns="ano", values="nativa_pct").add_prefix("nativa_").reset_index()
p24 = p[p.ano == 2024].copy()
for a, b in (("agro", "n1_agropecuaria_ha"), ("lavoura_temp", "lavoura_temporaria_ha")): p24[f"{a}_pct"] = 100 * p24[b] / p24.terrestre_ha
for g in "FSC": p24[f"p{g}"] = 100 * p24[f"p{g}"]
t = gpd.read_parquet(grade)[["hex_id", "geometry"]].merge(w, on="hex_id").merge(
    p24[["hex_id", "bioma", "tipologia", "agro_pct", "lavoura_temp_pct", "pF", "pS", "pC"]], on="hex_id")
t["perda_85_24"] = t.nativa_1985 - t.nativa_2024
t["perda_00_24"] = t.nativa_2000 - t.nativa_2024
d = pd.read_csv(degr)[["hex_id", "sec_pct", "fogo_pct_S", "fogo_freq_S", "fogo_pct_C", "fogo_freq_C", "sec_pct_S"]]
c = pd.read_parquet(cob)[["hex_id", "eventos_base_6", "cob_2n_base_6"]].rename(columns={"eventos_base_6": "eventos_flora", "cob_2n_base_6": "cobertura_2n"})
t = t.merge(d, on="hex_id", how="left").merge(c, on="hex_id", how="left").merge(oc, on="hex_id", how="left")
t["tem"] = t.registros.notna()
assert t.tem.sum() == len(oc), "hexágono com registro ficou fora da grade ou do perfil"

# 3. Região de comparação: polígono convexo dos hexágonos com registro
casco = t[t.tem].union_all().convex_hull
reg = t[t.representative_point().within(casco) | t.tem].copy()
reg = reg[reg.bioma.isin(reg[reg.tem].bioma.unique())]
METR = ["nativa_1985", "nativa_2000", "nativa_2024", "perda_85_24", "perda_00_24", "agro_pct", "lavoura_temp_pct", "pF", "pS", "pC", "sec_pct", "fogo_pct_S", "fogo_freq_S", "fogo_pct_C"]
com, sem = reg[reg.tem], reg[~reg.tem & (reg.eventos_flora > 0)]
faixas = [0, 20, 100, 300, 1000, 1e9]                          # faixas de esforço para o pareamento
fc, fs = pd.cut(com.eventos_flora, faixas), pd.cut(sem.eventos_flora, faixas)
rng = np.random.default_rng(SEMENTE); linhas = []
for m in METR:
    obs = com[m].median(); sims = np.empty(SORTEIOS)
    grupos = [(sem.loc[fs == f, m].dropna().values, int((fc == f).sum())) for f in fc.cat.categories]
    for i in range(SORTEIOS): sims[i] = np.median(np.concatenate([rng.choice(v, k) for v, k in grupos if k and len(v)]))
    linhas.append({"medida": m, "com_registro_mediana": obs, "com_registro_q25": com[m].quantile(.25), "com_registro_q75": com[m].quantile(.75),
        "sem_registro_mediana": sem[m].median(), "pareado_mediana": np.median(sims), "pareado_p2.5": np.quantile(sims, .025), "pareado_p97.5": np.quantile(sims, .975)})
r = pd.DataFrame(linhas); r.round(2).to_csv(f"{saida}/comparacao_com_a_regiao.csv", index=False)
reg.loc[reg.tem].drop(columns=["geometry", "tem"]).sort_values("nativa_2024").round(2).to_csv(f"{saida}/hexagonos_com_registro.csv", index=False)
reg[["hex_id", "tem", "nativa_2024", "eventos_flora"]].to_csv(f"{saida}/regiao_de_comparacao.csv", index=False)
json.dump({"especie": nome, "semente": SEMENTE, "sorteios": SORTEIOS, "sha256": {a.split("/")[-1]: hashlib.sha256(open(a, "rb").read()).hexdigest() for a in (base, grade, perfil, degr, cob)}},
          open(f"{saida}/proveniencia.json", "w"), indent=1)

# 4. Resumo na tela
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 100)
print(len(com), "com registro;", len(sem), "da região com flora e sem a espécie;", reg.bioma.value_counts().to_dict())
print(r.round(1).to_string())
print("faixas de esforço, com:", fc.value_counts(sort=False).to_dict(), "\nsem:", fs.value_counts(sort=False).to_dict())
print(com.drop(columns=["geometry", "tem", "bioma"]).sort_values("nativa_2024").round(1).to_string())

# O que pode quebrar / como perceber:
# - Hexágono com registro fora da grade: o assert para o script.
# - O pareamento usa faixas largas e não corrige a proximidade entre hexágonos: leia a faixa pareada como referência, não como teste formal.
