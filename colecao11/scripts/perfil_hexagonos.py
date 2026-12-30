"""
perfil_hexagonos.py

O QUE FAZ: lê os CSV exportados por colecao11_por_hexagono.js, confere se as somas fecham e calcula, por hexágono:
  1. perfil_hexagonos.csv: cobertura nativa, grupos florestal (F), savânico (S) e campestre (C), perfil composto, tipologia
     e diversidade, em cada ano exportado.
  2. perda_por_grupo.csv (se houver o CSV de transições): para onde foi a nativa de cada grupo.
  3. estabilidade.csv (se houver o CSV de trajetória): nativa estável, troca entre grupos e média de mudanças por pixel.
  4. conferencia.txt: o resultado das checagens. LEIA ESTE ARQUIVO ANTES DE USAR OS OUTROS.

Os cortes e os grupos ficam no bloco PARÂMETROS. Mudar um deles exige só rodar este script de novo, nunca o GEE.

Uso:
  python perfil_hexagonos.py <pasta_com_os_csv_do_drive> <pasta_saida>
Requer: pandas e numpy.
"""
import sys
import json
import hashlib
import platform
from pathlib import Path
import numpy as np
import pandas as pd

# ---------------------------------------------- PARÂMETROS ----------------------------------------------
CORTE_PRESENTE = 0.10     # provisório: o grupo entra no perfil composto se tiver 10% ou mais da nativa
CORTE_PURO = 0.70         # provisório: o hexágono é "puro" se um grupo tiver 70% ou mais da nativa
CORTE_CLASSE = 0.01       # uma classe nativa conta na diversidade se tiver 1% ou mais da nativa
GRUPOS = {"F": [3, 5, 6, 49], "S": [4, 7], "C": [12, 77, 50, 11, 84, 29, 32]}      # D11; em aberto: 29 e 32 na nativa
SEM_NO_MODULO = [29, 32]  # classes que o módulo de degradação não conta como nativas (coluna de sensibilidade)
NIVEL1 = {"n1_floresta": [3, 4, 5, 6, 7, 49], "n1_herbacea_arbustiva": [11, 12, 29, 32, 50, 77, 84],
          "n1_agropecuaria": [15, 9, 21, 39, 20, 40, 62, 41, 46, 47, 35, 48], "n1_nao_vegetada": [23, 24, 25, 30, 75, 91],
          "n1_agua": [33, 31]}
NIVEL3 = {"lavoura_temporaria": [39, 20, 40, 62, 41], "lavoura_perene": [46, 47, 35, 48]}
DESTINOS = {"pastagem": [15], "agricultura": NIVEL3["lavoura_temporaria"] + NIVEL3["lavoura_perene"], "silvicultura": [9],
            "urbano_mineracao_outros": [24, 25, 30, 75, 91, 31], "mosaico_21": [21], "agua_praia": [23, 33], "sem_mapa": [0]}
# Bits da trajetória, iguais aos do script do GEE. Unir ou separar grupos se faz aqui
BITS = {"F": 1, "S": 2, "C": 4 + 8 + 16 + 32}
BIT_21, BIT_USO, BIT_AGUA, BIT_VAZIO = 64, 128, 256, 512
TOLERANCIA_PCT = 0.5      # diferença aceita entre a soma das classes e os 40.000 ha do hexágono
# ---------------------------------------------------------------------------------------------------------

NATIVAS = sum(GRUPOS.values(), [])


def ler(pasta, padrao):
    """Junta todos os CSV do tipo (anos ou lotes separados) e ignora os do teste."""
    arqs = [f for f in sorted(Path(pasta).glob(padrao)) if "_teste" not in f.name]
    return pd.concat([pd.read_csv(f) for f in arqs], ignore_index=True) if arqs else None


def shannon(p):
    """Índice de Shannon de cada linha; proporção zero não contribui."""
    return -(p * np.log(np.where(p > 0, p, 1))).sum(axis=1)


def perfil(d):
    soma = lambda cl: d[[f"c{c}" for c in cl]].sum(axis=1)
    r = d[["hex_id", "bioma", "frac_br", "ano", "total_ha"]].copy()
    r["mapeada_ha"] = d.total_ha - d.c0
    r["terrestre_ha"] = r.mapeada_ha - d.c33                    # denominador das porcentagens: mapeado, sem rio, lago e oceano
    for n, cl in {**NIVEL1, **NIVEL3}.items():
        r[n + "_ha"] = soma(cl)
    r["nativa_ha"] = soma(NATIVAS)
    terra = r.terrestre_ha.where(r.terrestre_ha > 0)
    r["nativa_pct"] = 100 * r.nativa_ha / terra
    # Em áreas alagáveis a água varia muito de ano para ano e muda o denominador acima; esta usa toda a área mapeada, que é fixa
    r["nativa_pct_da_mapeada"] = 100 * r.nativa_ha / r.mapeada_ha.where(r.mapeada_ha > 0)
    r["nativa_sem_29_32_pct"] = 100 * soma([c for c in NATIVAS if c not in SEM_NO_MODULO]) / terra
    r["mosaico_21_pct"] = 100 * d.c21 / terra                   # classe não resolvida: quanto maior, mais incerto o hexágono
    nat = r.nativa_ha.where(r.nativa_ha > 0)
    P = pd.DataFrame({g: soma(cl) / nat for g, cl in GRUPOS.items()}).fillna(0)
    for g in GRUPOS:
        r[f"{g}_ha"] = soma(GRUPOS[g]); r[f"p{g}"] = P[g]
    # Classe 77 (herbácea e arbustiva, só na Caatinga): continua no grupo C, mas aparece separada (decisão de 29/12/2026)
    r["c77_ha"] = d.c77; r["c77_pct_do_campo"] = 100 * d.c77 / r.C_ha.where(r.C_ha > 0)
    tem = nat.notna().to_numpy(); p = P.to_numpy(); letras = np.array(list(GRUPOS))
    ordem = np.argsort(-p, axis=1, kind="stable")
    # Código composto: do maior para o menor grupo, só os presentes (ex.: S>C>F)
    r["perfil_composto"] = [">".join(letras[j] for j in o if l[j] >= CORTE_PRESENTE) if t else "sem nativa"
                            for o, l, t in zip(ordem, p, tem)]
    r["grupo_dominante"] = np.where(tem, letras[ordem[:, 0]], "sem nativa")
    # Tipologia: puro (F, S ou C), mosaico de dois (FS, FC, SC) ou triplo (FSC)
    r["tipologia"] = np.where(~tem, "sem nativa", np.where(p.max(axis=1) >= CORTE_PURO, r.grupo_dominante,
                     ["".join(x for x, v in zip(letras, l) if v >= CORTE_PRESENTE) for l in p]))
    r["n_grupos"] = np.where(tem, (p >= CORTE_PRESENTE).sum(axis=1), 0)
    H = shannon(p); r["shannon_grupos"] = np.where(tem, H, np.nan)
    r["equitabilidade_grupos"] = r.shannon_grupos / np.log(len(GRUPOS))        # 0 = um grupo só; 1 = três grupos iguais
    q = d[[f"c{c}" for c in NATIVAS]].div(nat, axis=0).fillna(0).to_numpy()
    r["n_classes_nativas"] = (q >= CORTE_CLASSE).sum(axis=1)
    r["shannon_classes_nativas"] = np.where(tem, shannon(q), np.nan)
    return r.sort_values(["hex_id", "ano"])


def abrir(tab, coluna, nomes):
    """Desfaz o texto 'valor:área;valor:área' em uma linha por valor."""
    x = tab.assign(item=tab[coluna].str.split(";")).explode("item").reset_index(drop=True)
    partes = x.item.str.split(":", expand=True).astype(float); partes.columns = nomes
    return pd.concat([x.drop(columns=[coluna, "item"]), partes], axis=1)


def perda(t):
    x = abrir(t, "transicoes", ["codigo", "ha"]); x["de"] = (x.codigo // 100).astype(int); x["para"] = (x.codigo % 100).astype(int)
    grupo = {c: g for g, cl in GRUPOS.items() for c in cl}
    destino = {c: d for d, cl in DESTINOS.items() for c in cl}
    x["grupo"] = x.de.map(grupo); x = x[x.grupo.notna()].copy()
    x["destino"] = [("mesmo_grupo" if grupo.get(b) == a else "outro_grupo_nativo" if b in grupo else destino.get(b, "desconhecido"))
                    for a, b in zip(x.grupo, x.para)]
    r = x.pivot_table(index=["hex_id", "ano_ini", "ano_fim", "grupo"], columns="destino", values="ha", aggfunc="sum", fill_value=0)
    for c in ["mesmo_grupo", "outro_grupo_nativo", *DESTINOS]:
        if c not in r: r[c] = 0.0
    r["inicio_ha"] = r.sum(axis=1)
    uso = r[["pastagem", "agricultura", "silvicultura", "urbano_mineracao_outros"]].sum(axis=1)
    # A classe 21 decide parte da perda: por isso saem as duas leituras
    r["perda_sem_21_pct"] = 100 * uso / r.inicio_ha
    r["perda_com_21_pct"] = 100 * (uso + r.mosaico_21) / r.inicio_ha
    return r.reset_index()


def estabilidade(t):
    x = abrir(t, "trajetorias", ["bits", "ha", "ha_mud"]); b = x.bits.astype(int)
    so = lambda permitido: (b & ~permitido) == 0                # o pixel só passou por esses grupos
    nativa = BITS["F"] | BITS["S"] | BITS["C"]
    for g, v in BITS.items():
        x[f"estavel_{g}_ha"] = x.ha.where(so(v), 0)
    x["troca_entre_nativas_ha"] = x.ha.where(so(nativa) & ~(so(BITS["F"]) | so(BITS["S"]) | so(BITS["C"])), 0)
    x["ha_mapeado"] = x.ha.where(b != BIT_VAZIO, 0)
    s = x.groupby("hex_id")[[c for c in x if c.startswith(("estavel", "troca", "ha"))]].sum()
    s["mudancas_por_pixel"] = s.ha_mud / s.ha_mapeado.where(s.ha_mapeado > 0)
    return s.drop(columns=["ha_mud", "ha"]).reset_index()


def main(pasta, saida):
    saida = Path(saida); saida.mkdir(parents=True, exist_ok=True); msg = []
    d = ler(pasta, "area_classes_*.csv")
    if d is None:
        sys.exit("Nenhum arquivo area_classes_*.csv na pasta (os que terminam em _teste são ignorados).")
    # Os anos de referência também estão na série completa: fica uma linha por hexágono e ano
    d = d.drop_duplicates(["hex_id", "ano"])
    classes = [c for c in d if c.startswith("c") and c[1:].isdigit()]
    checa = lambda nome, ruins, total: msg.append(f"{'OK   ' if ruins == 0 else 'ERRO '} {nome}: {ruins} de {total} linhas com problema")
    msg.append(f"Hexágonos: {d.hex_id.nunique()} (esperado no país: 21.884). Anos: {sorted(d.ano.unique().tolist())}")
    checa("todo hexágono tem todos os anos", int((d.groupby("hex_id").ano.nunique() != d.ano.nunique()).sum()), d.hex_id.nunique())
    checa(f"área total a até {TOLERANCIA_PCT}% de 40.000 ha", int(((d.total_ha / 40000 - 1).abs() * 100 > TOLERANCIA_PCT).sum()), len(d))
    checa("soma das classes igual ao total", int(((d[classes].sum(axis=1) + d.fora_da_legenda_ha - d.total_ha).abs() > 1).sum()), len(d))
    checa("nenhuma classe fora da legenda", int((d.fora_da_legenda_ha.abs() > 1).sum()), len(d))
    mapeado = 1 - d.c0 / d.total_ha
    checa("área mapeada não é menor que a parte no Brasil (folga de 2 pontos)", int((mapeado < d.frac_br - .02).sum()), len(d))
    r = perfil(d); r.round(4).to_csv(saida / "perfil_hexagonos.csv", index=False, encoding="utf-8-sig")
    t = ler(pasta, "transicoes*.csv")
    if t is not None:
        t = t.drop_duplicates(["hex_id", "ano_ini", "ano_fim"]); w = perda(t)
        w.round(2).to_csv(saida / "perda_por_grupo.csv", index=False, encoding="utf-8-sig")
        # A área inicial de cada grupo tem de ser a mesma nas transições e na tabela de áreas
        a = r.melt(["hex_id", "ano"], [f"{g}_ha" for g in GRUPOS], "grupo", "area").assign(grupo=lambda z: z.grupo.str[0])
        m = w.merge(a, left_on=["hex_id", "ano_ini", "grupo"], right_on=["hex_id", "ano", "grupo"])
        checa("área inicial das transições bate com a tabela de áreas", int(((m.inicio_ha - m.area).abs() > 1).sum()), len(m))
    j = ler(pasta, "trajetoria*.csv")
    if j is not None:
        e = estabilidade(j.drop_duplicates("hex_id")); e.round(3).to_csv(saida / "estabilidade.csv", index=False, encoding="utf-8-sig")
        m = e.merge(r.groupby("hex_id")[[f"{g}_ha" for g in GRUPOS]].min(), on="hex_id")
        ruim = sum((m[f"estavel_{g}_ha"] > m[f"{g}_ha"] + 1) for g in GRUPOS) > 0
        checa("nativa estável não passa da menor área anual do grupo", int(ruim.sum()), len(m))
    (saida / "conferencia.txt").write_text("\n".join(msg) + "\n", encoding="utf-8")
    (saida / "proveniencia.json").write_text(json.dumps({
        "entradas_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(Path(pasta).glob("*.csv"))},
        "corte_presente": CORTE_PRESENTE, "corte_puro": CORTE_PURO, "corte_classe": CORTE_CLASSE, "grupos": GRUPOS,
        "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(msg))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])

# O que pode quebrar / como perceber:
# - Falta de hexágonos: conferencia.txt mostra menos de 21.884; algum lote ou bloco de anos não foi baixado do Drive.
# - Dois CSV do mesmo ano de rodadas diferentes na mesma pasta: o script fica com o primeiro sem avisar. Use uma pasta por rodada.
# - Classe nova na legenda: aparece em "nenhuma classe fora da legenda"; acrescentar aqui e no script do GEE.
