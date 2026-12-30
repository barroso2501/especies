"""
teste_vies_cobertura.py

PERGUNTA: dentro do mesmo domínio natural, os hexágonos padronizáveis (D10, cobertura amostral 0,7, base _6) têm cobertura
nativa diferente da dos não padronizáveis? Repete a pergunta do teste do IFN com outra régua: a Coleção 11 do MapBiomas, que
cobre o hexágono inteiro e não depende das falhas da malha do IFN.

COMO COMPARA: igual ao teste do IFN (as funções são importadas de lá).
  - PS = chance de um padronizável, sorteado ao acaso, ter valor maior que um não padronizável do mesmo domínio. 50% = iguais.
  - O acaso é medido com mapas aleatórios de padronizáveis tão agregados quanto o real, com o mesmo número por domínio.

MEDIDAS (% da área terrestre mapeada, sem rios e lagos): nativa em 2024 (principal), 1985 e 2000; perda de 1985 a 2024, em
pontos percentuais; florestal, savânica e campestre em 2024; mosaico de usos; área urbanizada.

Uso:
  python teste_vies_cobertura.py <raiz_do_projeto> <pasta_saida>
Requer: pandas, geopandas, numpy, scipy, duckdb.
"""
import sys
import json
import hashlib
import platform
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

RAIZ, SAIDA = Path(sys.argv[1]), Path(sys.argv[2])
sys.path[:0] = [str(RAIZ / "ifn/scripts"), str(RAIZ / "knowledge/scripts")]
from teste_vies_ifn import testar_bioma, holm, BIOMAS, PRINCIPAL, SEMENTE, N_SIM, N_SIM_SENS

PERFIL = RAIZ / "colecao11/dados/perfil_hexagonos.csv"
BRUTOS = sorted((RAIZ / "colecao11/brutos").glob("area_classes_*.csv"))
ANO = 2024                 # ano principal da cobertura (decisão do Mario, 29/12/2026); 1985 é a sensibilidade
PADRON = RAIZ / "d10_base6/representatividade/hex_dominio_padronizavel.parquet"      # base _6 (D12)


def montar():
    """Uma linha por hexágono: padronizável ou não, domínio e as medidas de cobertura."""
    p = pd.read_csv(PERFIL).merge(pd.concat([pd.read_csv(f, usecols=["hex_id", "ano", "c24"]) for f in BRUTOS]), on=["hex_id", "ano"])
    terra = p.terrestre_ha.where(p.terrestre_ha > 0)
    p["urbana_pct"] = 100 * p.c24 / terra
    for g in "FSC":
        p[f"{g}_pct"] = 100 * p[f"{g}_ha"] / terra
    w = p.pivot(index="hex_id", columns="ano", values=["nativa_pct", "nativa_pct_da_mapeada", "nativa_sem_29_32_pct", "mosaico_21_pct",
                                                        "F_pct", "S_pct", "C_pct", "urbana_pct"])
    w.columns = [f"{a.replace('_pct', '')}_{b}" for a, b in w.columns]
    w["perda_pp"] = w["nativa_1985"] - w[f"nativa_{ANO}"]
    # Cota para a classe 21: supõe que todo o mosaico de usos seja nativo (extremo oposto ao do teste principal)
    w[f"nativa_mais_21_{ANO}"] = w[f"nativa_{ANO}"] + w[f"mosaico_21_{ANO}"]
    h = pd.read_parquet(PADRON).merge(w.reset_index(), on="hex_id", how="left", validate="1:1")
    h["tudo"] = True; h["terra50"] = h.frac_brasil >= .5; h["dom75"] = h.frac_dominio >= .75
    h["urb1"] = h[f"urbana_{ANO}"] < 1
    return h


def main():
    SAIDA.mkdir(parents=True, exist_ok=True); h = montar(); n_ano = [f"nativa_{ANO}"]
    cen = [("principal", PRINCIPAL, "cd_dominio", "tudo", [f"nativa_{ANO}", "nativa_1985", "nativa_2000", "perda_pp", f"F_{ANO}", f"S_{ANO}",
                                                           f"C_{ANO}", f"mosaico_21_{ANO}", f"urbana_{ANO}", f"nativa_sem_29_32_{ANO}",
                                                           f"nativa_da_mapeada_{ANO}", f"nativa_mais_21_{ANO}"]),
           ("cobertura 0,6", "pad_0.6_todos os anos", "cd_dominio", "tudo", n_ano),
           ("cobertura 0,8", "pad_0.8_todos os anos", "cd_dominio", "tudo", n_ano),
           ("eventos desde 1985", "pad_0.7_a partir de 1985", "cd_dominio", "tudo", n_ano),
           ("eventos desde 2000", "pad_0.7_a partir de 2000", "cd_dominio", "tudo", n_ano),
           ("50% ou mais de terra", PRINCIPAL, "cd_dominio", "terra50", n_ano),
           ("75% ou mais no domínio", PRINCIPAL, "cd_dominio", "dom75", n_ano),
           ("menos de 1% de área urbana", PRINCIPAL, "cd_dominio", "urb1", n_ano)]
    with ProcessPoolExecutor() as ex:
        partes = list(ex.map(testar_bioma, [(b, h[h.bioma == b].reset_index(drop=True), cen) for b in BIOMAS]))
    R = pd.DataFrame([l for p in partes for l in p[0]])
    m = (R.cenario == "principal") & (R.medida == f"nativa_{ANO}"); R["p_holm"] = np.nan
    R.loc[m, "p_holm"] = holm(R.p_espacial[m])                  # correção entre os seis biomas, só na medida principal
    for k in ("p_espacial", "p_sorteio_simples", "p_holm"):
        R[k] = R[k].round(4)
    R.to_csv(SAIDA / "teste_vies_cobertura_resultados.csv", index=False, encoding="utf-8-sig")
    A = pd.DataFrame([l for p in partes for l in p[1]]); A.to_csv(SAIDA / "ajuste_nulo_espacial_cobertura.csv", index=False, encoding="utf-8-sig")
    # Descrição por domínio, sem teste
    D = (h.assign(grupo=np.where(h[PRINCIPAL], "pad", "nao_pad")).groupby(["bioma", "cd_dominio", "nm_dominio", "grupo"])
         .agg(**{"n": (f"nativa_{ANO}", "size"), f"nativa_{ANO}": (f"nativa_{ANO}", "median"), "nativa_1985": ("nativa_1985", "median")}).unstack("grupo").round(1))
    D.columns = ["_".join(c) for c in D.columns]; D.reset_index().to_csv(SAIDA / "cobertura_por_dominio.csv", index=False, encoding="utf-8-sig")
    # Descrição: % de padronizáveis por faixa de cobertura nativa
    f = pd.cut(h[f"nativa_{ANO}"], [0, 10, 25, 50, 75, 90, 100], include_lowest=True)
    F = h.groupby(["bioma", f], observed=True)[PRINCIPAL].agg(hexagonos="size", pct_padronizaveis=lambda s: round(100 * s.mean(), 1)).reset_index()
    F.to_csv(SAIDA / "padronizaveis_por_faixa_de_nativa.csv", index=False, encoding="utf-8-sig")
    (SAIDA / "proveniencia_teste_vies.json").write_text(json.dumps({
        "entradas_sha256": {c.name: hashlib.sha256(c.read_bytes()).hexdigest() for c in (PERFIL, *BRUTOS, PADRON)},
        "ano_principal": ANO,
        "semente": SEMENTE, "n_sim": N_SIM, "n_sim_sensibilidade": N_SIM_SENS, "python": platform.python_version(),
        "pandas": pd.__version__, "numpy": np.__version__}, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300)
    print(R.drop(columns=["p_sorteio_simples", "peso_suave", "alcance_hex"]).to_string(index=False))
    print(A.pivot(index="bioma", columns="distancia_hex").to_string()); print(F.to_string()); print(D.reset_index().drop(columns="cd_dominio").to_string())


if __name__ == "__main__":
    main()

# O que pode quebrar / como perceber:
# - Usar por engano a base _5: o total de padronizáveis por bioma ficaria perto do dobro (3.182 na _6, 5.5 mil na _5).
# - Perfil recalculado com outros grupos: muda F, S, C e nativa; conferir "grupos" em colecao11/dados/proveniencia.json.
# - Nulo mal ajustado: em ajuste_nulo_espacial_cobertura.csv, pares observados muito acima dos do nulo tornam o p otimista.
