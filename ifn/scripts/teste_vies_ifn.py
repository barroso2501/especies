"""
teste_vies_ifn.py

PERGUNTA: dentro de cada domínio natural do IBGE, os hexágonos padronizáveis (D10, cobertura amostral 0,7) têm vegetação
lenhosa diferente da dos não padronizáveis? A régua é o Inventário Florestal Nacional (IFN), que mede árvores numa malha
sistemática e por isso não segue estradas, cidades nem herbários. O IFN continua fora das métricas de riqueza (D7).

O QUE O TESTE NÃO MEDE: distância a estradas ou a cidades. Ele diz se a vegetação difere, não por quê.

MEDIDAS, por ponto do IFN (só pontos na malha nacional; fustes vivos com DAP >= 10 cm nas subparcelas 1 a 10, que formam a
mesma área de 0,4 ha em todos os biomas; as subparcelas 11 a 20 só existem na Amazônia, para DAP >= 40, e ficam fora):
  - area_basal: soma das seções dos troncos, m2/ha, sem eucalipto e pinus (medida principal)
  - densidade: fustes/ha, sem eucalipto e pinus
  - altura_p90: altura que só 10% dos fustes ultrapassam, m
  - ocupacao: % das 40 subparcelas com pelo menos um fuste vivo (continuidade do componente arbóreo)
  - plantada: % da área basal que é eucalipto ou pinus
  - sem_registro: % de pontos da malha sem árvore registrada (só em UFs com a malha bem coberta). Mistura "não havia árvore"
    e "não foi medido": os arquivos não separam os dois casos.

FALHAS DA MALHA (nós sem DAP >= 10): os arquivos de DAP não listam pontos sem árvores. Uso DAP 5 e coletas botânicas como
prova de visita e classifico cada falha:
  - zero: medido (há DAP 5) ou visitado só com coleta de herbáceas (F9) ou bambu (F7). Conta como zero árvore com DAP >= 10.
  - regeneracao: visitado, com coleta de regeneração (F8), sem F6 nem DAP 5. Provável zero, mas não provado: só na variação.
  - indefinida: sem prova de visita, ou com coleta de árvore (F6) sem medida nos arquivos, ou formulário sem definição (F12, vazio).

COMO COMPARA: chance de superioridade (PS) = probabilidade de um hexágono padronizável, sorteado ao acaso, ter valor maior que
um não padronizável DO MESMO DOMÍNIO. 50% = iguais. Calcula-se em cada domínio e tira-se a média ponderada no bioma.

NULO ESPACIAL: hexágonos vizinhos se parecem, e isso infla a evidência. Por isso a PS observada é comparada com a de mapas
aleatórios de padronizáveis tão agregados quanto o real e com o mesmo número de padronizáveis em cada domínio.

Uso:
  python teste_vies_ifn.py <pasta_dap10> <hex_dominio_padronizavel.parquet> <hex_40k_albers.parquet>
         <ocorrencias_flora_integrada_5.parquet> <ufs_geobr.parquet>
         <pasta_dap5> <coletas_botanicas_ifn.csv> <pasta_saida>
Requer: representatividade_dominios.py e biomas_hexagonos_2019_vs_2025.py na mesma pasta ou em knowledge/scripts.
"""
import sys
import json
import hashlib
import platform
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import geopandas as gpd
import duckdb
import scipy
from scipy.stats import rankdata

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent.parent / "knowledge" / "scripts")]
from representatividade_dominios import Campo, pares, cobertura2n, BIOMAS, PESOS, ESCALAS, DISTANCIAS

SEMENTE = 20261228
N_SIM, N_SIM_SENS = 1999, 499
PASSO = 0.18                # a malha nacional do IFN cai em múltiplos exatos de 0,18 grau
TOL = 0.02                  # tolerância (graus) para dizer que o ponto está na malha
AREA_HA = 0.4               # 4 subunidades de 20 x 50 m (folder do IFN, 2016)
MIN_BIOMA = 20              # bioma com menos de 20 hexágonos com IFN em um dos grupos não é testado (caso do Pantanal)
MIN_POR_LADO = 3            # domínio só entra com pelo menos 3 padronizáveis e 3 não padronizáveis com IFN
COBERTURA_UF = 0.60         # UF entra na análise "sem_registro" se 60% ou mais dos pontos da malha têm árvore registrada
PRINCIPAL = "pad_0.7_todos os anos"
METRICAS = ["area_basal", "densidade", "altura_p90", "ocupacao", "plantada"]


def ler_dap10(pasta):
    """Junta os arquivos por UF (sem extensão, CSV com BOM)."""
    return pd.concat([pd.read_csv(f, encoding="utf-8-sig", low_memory=False, dtype={"UA": str})
                      for f in sorted(Path(pasta).iterdir()) if f.is_file()], ignore_index=True)


def medir_pontos(d):
    """Uma linha por conglomerado (UA), com as medidas de estrutura."""
    nome = d.Especie_campo.str.lower().str.strip()
    d = d.assign(vivo=~((d.SA == 4) | nome.str.match(r"mort[ao]\b")),            # SA 4 = árvore morta em pé (metadados)
                 plant=nome.str.contains(r"^euca|eucalip|eucalyp|^pinus|^pinheiro americano", regex=True),
                 ab=np.pi * (d.DAP / 200) ** 2,                                  # DAP em cm -> área da seção em m2
                 celula=d.Subunidade * 100 + d.Subparcela)
    base = d.groupby("UA").agg(uf=("uf", "first"), lon=("lon_pc", "first"), lat=("lat_pc", "first"))
    v = d[d.vivo & (d.Subparcela <= 10)]; nat = v[~v.plant]
    base["area_basal"] = nat.groupby("UA").ab.sum() / AREA_HA
    base["densidade"] = nat.groupby("UA").size() / AREA_HA
    base["ocupacao"] = 100 * nat.groupby("UA").celula.nunique() / 40
    base = base.fillna({"area_basal": 0, "densidade": 0, "ocupacao": 0})         # só mortas ou só plantio = zero nativo
    base["altura_p90"] = nat.groupby("UA").HT.quantile(.9)                       # sem fuste nativo: fica sem altura
    base["plantada"] = 100 * v[v.plant].groupby("UA").ab.sum() / v.groupby("UA").ab.sum()
    base["plantada"] = base.plantada.fillna(0)
    return base.reset_index()


class Postos:
    """Pré-calcula os postos (ranks) dentro de cada estrato para obter a PS de muitos mapas de uma vez."""
    def __init__(self, valor, estrato, sel):
        self.ok = ~np.isnan(valor); self.partes = []
        for e in np.unique(estrato[self.ok]):
            i = np.flatnonzero(self.ok & (estrato == e)); n1 = sel[i].sum()
            if min(n1, len(i) - n1) >= MIN_POR_LADO:
                self.partes.append((e, i, rankdata(valor[i])))

    def ps(self, S):
        """S: mapas x hexágonos (True = padronizável). Devolve a PS ponderada de cada mapa, em %."""
        num = np.zeros(len(S)); den = np.zeros(len(S))
        for _, i, r in self.partes:
            s = S[:, i]; n1 = s.sum(1).astype(float); n0 = len(i) - n1; ok = (n1 > 0) & (n0 > 0)
            u = s @ r - n1 * (n1 + 1) / 2                                         # estatística U de Mann-Whitney
            w = np.where(ok, n1 * n0 / (n1 + n0), 0)
            num += w * np.divide(u, n1 * n0, out=np.zeros_like(u), where=ok); den += w
        return 100 * np.divide(num, den, out=np.full(len(S), np.nan), where=den > 0)

    def resumo(self, valor, sel, f):
        """Valor típico (f = mediana ou média) dos dois grupos, com o mesmo peso por domínio usado na PS."""
        a = b = w = 0
        for _, i, _ in self.partes:
            s = sel[i]; p = s.sum() * (~s).sum() / len(i)
            a += p * f(valor[i][s]); b += p * f(valor[i][~s]); w += p
        return a / w, b / w


def topo_por_dominio(z, dom, n_dom):
    """Em cada domínio, marca como padronizáveis os n maiores valores do campo (n = número observado)."""
    s = np.zeros(len(z), bool)
    for k, n in enumerate(n_dom):
        i = np.flatnonzero(dom == k)
        if n:
            s[i[np.argpartition(-z[i], n - 1)[:n]]] = True
    return s


def testar_bioma(args):
    """Ajusta o nulo do bioma e roda o caso principal e as sensibilidades."""
    b, x, cenarios = args
    rng = np.random.default_rng([SEMENTE, BIOMAS.index(b)])
    q, r = x.q.to_numpy(), x.r.to_numpy(); campo = Campo(q, r)
    dom = pd.factorize(x.cd_dominio, sort=True)[0]
    viz = {d: pares(q, r, d) for d in DISTANCIAS}
    conta = lambda s: np.array([(s[v[0]] & s[v[1]]).sum() for v in viz.values()])
    n_de = lambda s: np.bincount(dom, weights=s, minlength=dom.max() + 1).astype(int)
    # Ajuste: mistura de ruído suave e ruído puro que melhor reproduz os pares de padronizáveis a 1, 2, 4, 8 e 16 hexágonos
    s0 = x[PRINCIPAL].to_numpy(); obs = conta(s0); melhor = (np.inf,)
    for e in ESCALAS:
        suaves = list(campo.suave(e, rng, 12)); ruidos = [rng.standard_normal(len(x)) for _ in suaves]
        for w in PESOS:
            m = np.mean([conta(topo_por_dominio(np.sqrt(w) * a + np.sqrt(1 - w) * o, dom, n_de(s0)))
                         for a, o in zip(suaves, ruidos)], axis=0)
            melhor = min(melhor, ((np.log((m + 1) / (obs + 1)) ** 2).sum(), w, e))
    _, peso, esc = melhor
    linhas, ajuste, cache = [], [], {}
    for nome, col, estr, filtro, mets in cenarios:
        s = x[col].to_numpy(); n_sim = N_SIM if nome == "principal" else N_SIM_SENS
        if (col, n_sim) not in cache:                                             # mapas nulos reaproveitados entre medidas
            cache[(col, n_sim)] = np.array([topo_por_dominio(z, dom, n_de(s)) for z in campo.gerar(peso, esc, rng, n_sim)])
        S = cache[(col, n_sim)]
        if nome == "principal":
            med = np.median([conta(z) for z in S[:200]], axis=0)
            ajuste = [{"bioma": b, "distancia_hex": d, "pares_observados": o, "pares_nulo_mediana": m}
                      for d, o, m in zip(DISTANCIAS, obs, med)]
        estrato = x[estr].astype(str).to_numpy()
        for met in mets:
            v = x[met].to_numpy(float).copy(); v[~x[filtro].to_numpy()] = np.nan
            P = Postos(v, estrato, s)
            i = np.concatenate([p[1] for p in P.partes]) if P.partes else np.array([], int)
            if min(s[i].sum(), (~s[i]).sum()) < MIN_BIOMA:
                continue
            ps = P.ps(s[None, :])[0]; nulo = P.ps(S); nulo = nulo[~np.isnan(nulo)]
            simples = P.ps(np.array([_embaralha(P, s, rng) for _ in range(499)]))
            f = np.mean if met in ("plantada", "sem_registro", "sem_arvore_conhecido") else np.median
            t1, t0 = P.resumo(v, s, f); c = np.median(nulo)
            linhas.append({"bioma": b, "cenario": nome, "medida": met, "dominios": len(P.partes), "n_pad": int(s[i].sum()),
                           "n_nao_pad": int((~s[i]).sum()), "tipico_pad": round(t1, 2), "tipico_nao_pad": round(t0, 2),
                           "PS": round(ps, 1), "nulo_p2.5": round(np.quantile(nulo, .025), 1),
                           "nulo_p97.5": round(np.quantile(nulo, .975), 1),
                           "p_espacial": (1 + (np.abs(nulo - c) >= abs(ps - c) - 1e-9).sum()) / (len(nulo) + 1),
                           "p_sorteio_simples": (1 + (np.abs(simples - 50) >= abs(ps - 50) - 1e-9).sum()) / 500,
                           "peso_suave": peso, "alcance_hex": esc})
    return linhas, ajuste


def _embaralha(P, s, rng):
    """Sorteio simples dentro do domínio, ignorando a vizinhança (só para mostrar quanto ele exagera)."""
    z = s.copy()
    for _, i, _ in P.partes:
        z[i] = rng.permutation(s[i])
    return z


def holm(p):
    """Correção de Holm: cobra mais evidência porque o mesmo teste é feito em vários biomas."""
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); a = np.empty(m)
    a[o] = np.minimum(1, np.maximum.accumulate(p[o] * (m - np.arange(m))))
    return a


def classificar_falhas(N, tem, c_dap5, c_col, uas_dap10):
    """Situação de cada nó da malha: com_arvore, zero, regeneracao ou indefinida."""
    def nos(t, lon, lat):
        i, j = (t[lon] / PASSO).round(), (t[lat] / PASSO).round()
        return pd.Series(list(zip(i, j)), index=t.index).where(np.hypot(t[lon] - i * PASSO, t[lat] - j * PASSO) < TOL)
    d5 = pd.concat([pd.read_csv(f, encoding="utf-8-sig", usecols=["lon_pc", "lat_pc"]) for f in sorted(Path(c_dap5).iterdir())])
    d5 = set(nos(d5.reset_index(drop=True), "lon_pc", "lat_pc").dropna())
    c = pd.read_csv(c_col, sep=";", encoding="utf-8-sig", dtype=str, low_memory=False)
    for a, b in (("lon", "decimalLongitude"), ("lat", "decimalLatitude")):
        c[a] = pd.to_numeric(c[b].str.replace(",", "."), errors="coerce")
    c["no"] = nos(c, "lon", "lat"); c = c[c.no.notna()]
    forms = c.groupby("no").isReferencedBy.agg(lambda s: frozenset(s.fillna("?").str.replace("Formulário ", "F")))
    # Conglomerado medido no DAP >= 10, mas com outra coordenada nesse arquivo: a falha não é real, fica indefinida
    trocado = set(c.no[c.identifier.isin(uas_dap10)])
    def situacao(n):
        if n in tem: return "com_arvore"
        if n in trocado: return "indefinida"
        if n in d5: return "zero"
        f = forms.get(n)
        if f is None or f & {"F6", "F12", "?"}: return "indefinida"
        return "regeneracao" if "F8" in f else "zero"
    return [situacao(n) for n in zip(N.i, N.j)], [n in d5 or n in forms.index for n in zip(N.i, N.j)]


def main(c_dap, c_hex, c_grade, c_occ, c_uf, c_dap5, c_col, saida):
    saida = Path(saida); saida.mkdir(parents=True, exist_ok=True)
    # 1. Medidas por conglomerado; fica só quem está na malha nacional
    P = medir_pontos(ler_dap10(c_dap))
    P["i"] = (P.lon / PASSO).round().astype(int); P["j"] = (P.lat / PASSO).round().astype(int)
    P["na_malha"] = np.hypot(P.lon - P.i * PASSO, P.lat - P.j * PASSO) < TOL
    funil = {"conglomerados_DAP10": len(P), "na_malha": int(P.na_malha.sum())}
    M = P[P.na_malha].copy()

    # 2. Malha esperada: todos os nós de 0,18 grau dentro das UFs; marca os que têm árvore registrada
    uf = gpd.read_parquet(c_uf).to_crs(4674)
    I, J = np.meshgrid(np.arange(-412, -190), np.arange(-190, 31))
    N = gpd.GeoDataFrame({"i": I.ravel(), "j": J.ravel()}, geometry=gpd.points_from_xy(I.ravel() * PASSO, J.ravel() * PASSO), crs=4674)
    N = N.sjoin(uf[["abbrev_state", "geometry"]], predicate="within").drop(columns="index_right").drop_duplicates(["i", "j"])
    tem = set(zip(M.i, M.j)); N["sem_registro"] = [100.0 * ((a, b) not in tem) for a, b in zip(N.i, N.j)]
    N["situacao"], N["visitado"] = classificar_falhas(N, tem, c_dap5, c_col, set(P.UA))
    cob = 1 - N.groupby("abbrev_state").sem_registro.mean() / 100
    pd.DataFrame({"nos_na_uf": N.groupby("abbrev_state").size(), "fracao_com_arvore": cob.round(3),
                  "entra_sem_registro": cob >= COBERTURA_UF}).to_csv(saida / "malha_por_uf.csv", encoding="utf-8-sig")

    # 3. Leva pontos e nós para os hexágonos (média quando há mais de um no mesmo hexágono)
    g = gpd.read_parquet(c_grade)[["hex_id", "geometry"]]
    para_hex = lambda t: t.to_crs(g.crs).sjoin(g, predicate="within").drop(columns=["geometry", "index_right"])
    MH = para_hex(gpd.GeoDataFrame(M, geometry=gpd.points_from_xy(M.lon, M.lat), crs=4674))
    porhex = MH.groupby("hex_id").agg(**{m: (m, "mean") for m in METRICAS}, n_pontos=("UA", "size"), uf=("uf", "first"))
    NH = para_hex(N[N.abbrev_state.map(cob) >= COBERTURA_UF])
    h = pd.read_parquet(c_hex).merge(porhex, on="hex_id", how="left")
    h["sem_registro"] = h.hex_id.map(NH.groupby("hex_id").sem_registro.mean())
    # Cota: nas UFs bem cobertas, supõe que todo nó sem registro tinha zero árvore (extremo oposto ao do teste principal)
    h["area_basal_cota"] = h.area_basal * (1 - h.sem_registro / 100)
    h.loc[(h.sem_registro == 100), "area_basal_cota"] = 0
    # Soma das áreas basais dos pontos com árvore e nº de nós por situação: base das sensibilidades sobre as falhas
    TH = para_hex(N); TH["malha_boa"] = TH.abbrev_state.map(cob) >= COBERTURA_UF
    for k in ("zero", "regeneracao", "indefinida"):
        h["n_" + k] = h.hex_id.map(TH[TH.situacao == k].groupby("hex_id").size()).fillna(0)
    n_ = h.n_pontos.fillna(0); soma = (h.area_basal * h.n_pontos).fillna(0)
    com_zeros = lambda z: (soma / (n_ + z)).where((n_ + z) > 0)
    h["ab_zeros"] = com_zeros(h.n_zero); h["ab_zeros_reg"] = com_zeros(h.n_zero + h.n_regeneracao)
    # Quanto as falhas indefinidas teriam de ser zero: sorteia uma fração delas como zero, 9 vezes, só nas UFs bem cobertas
    boa = h.sem_registro.notna(); rs = np.random.default_rng(SEMENTE); fr_cols = {}
    for f in (0, 25, 50, 75, 100):
        for k in range(1 if f in (0, 100) else 9):
            z = h.n_zero + h.n_regeneracao + rs.binomial(h.n_indefinida.astype(int), f / 100)
            fr_cols[f"ab_frac{f}_{k}"] = com_zeros(z).where(boa)
    h = pd.concat([h, pd.DataFrame(fr_cols)], axis=1)
    # Entre os nós com destino conhecido, % sem árvore com DAP >= 10
    kn = TH[TH.situacao.isin(["com_arvore", "zero", "regeneracao"])]
    h["sem_arvore_conhecido"] = h.hex_id.map(100.0 * (kn.situacao != "com_arvore").groupby(kn.hex_id).mean())
    q = TH.assign(bioma=TH.hex_id.map(h.set_index("hex_id").bioma), pad=TH.hex_id.map(h.set_index("hex_id")[PRINCIPAL]))
    q = q[q.situacao != "com_arvore"].groupby(["bioma", "malha_boa", "pad", "situacao"]).size().unstack(fill_value=0)
    q.to_csv(saida / "falhas_da_malha.csv", encoding="utf-8-sig")
    h["uf_no"] = h.hex_id.map(NH.groupby("hex_id").abbrev_state.first())
    h["uf"] = h.uf.fillna(h.uf_no).fillna("-"); h["malha_boa"] = h.sem_registro.notna()
    h["dom_uf"] = h.cd_dominio + "_" + h.uf
    funil["hexagonos_com_IFN"] = int(h.n_pontos.notna().sum())

    # 4. Circularidade: padronizáveis só com eventos até 2010, antes da primeira campanha do IFN nos arquivos (2011)
    t = duckdb.connect().execute(f"""WITH fs AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM '{c_occ}'
          WHERE em_analise AND origem='nativa' AND nome_aceito_ffb IS NOT NULL AND ano <= 2010 GROUP BY 1, 2)
          SELECT hex_id, sum(f)::DOUBLE n, count(*) S, sum((f=1)::int)::DOUBLE f1, sum((f=2)::int)::DOUBLE f2 FROM fs GROUP BY 1""").df()
    c = cobertura2n(t.n.values, t.f1.values, t.f2.values); c[(t.n < 20) | (t.S < 10)] = 0
    h["pad_ate2010"] = h.hex_id.isin(t.hex_id[c >= 0.7])
    x = h[h.n_pontos.notna()]
    funil |= {"padronizaveis_com_IFN": int(x[PRINCIPAL].sum()),
              "desses_ainda_padronizaveis_ate_2010": int((x[PRINCIPAL] & x.pad_ate2010).sum())}

    # 5. Cenários: (nome, definição de padronizável, estrato, filtro de hexágonos, medidas)
    h["tudo"] = True; h["terra50"] = h.frac_brasil >= .5; h["dom75"] = h.frac_dominio >= .75
    ab = ["area_basal"]
    cen = [("principal", PRINCIPAL, "cd_dominio", "tudo", METRICAS + ["sem_registro"]),
           ("ausência de registro = zero", PRINCIPAL, "cd_dominio", "tudo", ["area_basal_cota"]),
           ("mesmo domínio e mesma UF", PRINCIPAL, "dom_uf", "tudo", METRICAS),
           ("cobertura 0,6", "pad_0.6_todos os anos", "cd_dominio", "tudo", ab),
           ("cobertura 0,8", "pad_0.8_todos os anos", "cd_dominio", "tudo", ab),
           ("a partir de 1985", "pad_0.7_a partir de 1985", "cd_dominio", "tudo", ab),
           ("a partir de 2000", "pad_0.7_a partir de 2000", "cd_dominio", "tudo", ab),
           ("só eventos até 2010 (sem IFN)", "pad_ate2010", "cd_dominio", "tudo", METRICAS),
           ("50% ou mais de terra", PRINCIPAL, "cd_dominio", "terra50", ab),
           ("75% ou mais no domínio", PRINCIPAL, "cd_dominio", "dom75", ab)]
    # Presença de registro na malha: mesmas sensibilidades, porque o IFN pode ter ajudado a tornar o hexágono padronizável
    sr = ["sem_registro"]
    cen += [("mesmo domínio e mesma UF", PRINCIPAL, "dom_uf", "tudo", sr), ("só eventos até 2010 (sem IFN)", "pad_ate2010", "cd_dominio", "tudo", sr),
            ("cobertura 0,6", "pad_0.6_todos os anos", "cd_dominio", "tudo", sr), ("cobertura 0,8", "pad_0.8_todos os anos", "cd_dominio", "tudo", sr),
            ("a partir de 2000", "pad_0.7_a partir de 2000", "cd_dominio", "tudo", sr),
            ("só UFs com malha bem coberta", PRINCIPAL, "cd_dominio", "malha_boa", ab)]
    falha = ["ab_zeros", "ab_zeros_reg", "sem_arvore_conhecido"]
    cen += [("falhas resolvidas = zero", PRINCIPAL, "cd_dominio", "tudo", falha), ("falhas resolvidas, UFs bem cobertas", PRINCIPAL, "cd_dominio", "malha_boa", falha),
            ("falhas resolvidas, só eventos até 2010", "pad_ate2010", "cd_dominio", "tudo", falha),
            ("falhas resolvidas, mesma UF", PRINCIPAL, "dom_uf", "tudo", falha),
            ("fração das indefinidas = zero", PRINCIPAL, "cd_dominio", "tudo", list(fr_cols))]
    # Retira uma UF de cada vez: mostra se o resultado depende de um estado só
    for u in ["BA", "GO", "MA", "TO", "ES", "MS", "MT", "PI", "PR", "RJ", "RS", "SP", "PE"]:
        h[f"sem_{u}"] = h.uf != u; cen.append((f"sem a UF {u}", PRINCIPAL, "cd_dominio", f"sem_{u}", ab + sr))
    with ProcessPoolExecutor() as ex:
        partes = list(ex.map(testar_bioma, [(b, h[h.bioma == b].reset_index(drop=True), cen) for b in BIOMAS]))
    R = pd.DataFrame([l for p in partes for l in p[0]])
    # Correção de Holm: p_holm só na medida principal, entre biomas; p_holm_todas em todas as medidas e biomas do caso principal
    m = (R.cenario == "principal") & (R.medida == "area_basal"); R["p_holm"] = np.nan; R["p_holm_todas"] = np.nan
    t_ = (R.cenario == "principal"); R.loc[t_, "p_holm_todas"] = holm(R.p_espacial[t_]); R.loc[m, "p_holm"] = holm(R.p_espacial[m])
    for k in ("p_espacial", "p_sorteio_simples", "p_holm", "p_holm_todas"):
        R[k] = R[k].round(4)
    R.to_csv(saida / "teste_vies_ifn_resultados.csv", index=False, encoding="utf-8-sig")
    A = pd.DataFrame([l for p in partes for l in p[1]]); A.to_csv(saida / "ajuste_nulo_espacial_ifn.csv", index=False, encoding="utf-8-sig")

    # 6. Descrição por domínio (sem teste): medianas dos dois grupos
    D = (x.assign(grupo=np.where(x[PRINCIPAL], "pad", "nao_pad")).groupby(["bioma", "cd_dominio", "nm_dominio", "grupo"])
         .agg(n=("area_basal", "size"), area_basal=("area_basal", "median"), densidade=("densidade", "median"),
              altura_p90=("altura_p90", "median"), ocupacao=("ocupacao", "median")).unstack("grupo").round(1))
    D.columns = ["_".join(c) for c in D.columns]; D.reset_index().to_csv(saida / "por_dominio.csv", index=False, encoding="utf-8-sig")
    h[["hex_id", "bioma", "cd_dominio", "uf", "n_pontos", *METRICAS, "sem_registro", "area_basal_cota", PRINCIPAL, "pad_ate2010"]].to_parquet(
        saida / "ifn_estrutura_por_hex.parquet", index=False)
    sha = lambda c: hashlib.sha256(Path(c).read_bytes()).hexdigest()
    (saida / "proveniencia.json").write_text(json.dumps({
        "entradas_sha256": {Path(c).name: sha(c) for c in [*sorted(Path(c_dap).iterdir()), *sorted(Path(c_dap5).iterdir()), c_col, c_hex, c_grade, c_occ, c_uf]},
        "funil": funil, "semente": SEMENTE, "n_sim": N_SIM, "n_sim_sensibilidade": N_SIM_SENS, "python": platform.python_version(),
        **{m.__name__: m.__version__ for m in (np, pd, gpd, scipy, duckdb)}}, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300)
    print(funil); print(R.drop(columns=["peso_suave", "alcance_hex"]).to_string(index=False)); print(A.pivot(index="bioma", columns="distancia_hex").to_string())


if __name__ == "__main__":
    if len(sys.argv) != 9:
        sys.exit(__doc__)
    main(*sys.argv[1:])

# O que pode quebrar / como perceber:
# - Pontos fora da malha: se "na_malha" cair muito abaixo de 7,7 mil em proveniencia.json, o SFB mudou as coordenadas ou o passo.
# - Pasta do DAP >= 10 com arquivos estranhos: erro de coluna ausente na leitura.
# - Nulo mal ajustado: em ajuste_nulo_espacial_ifn.csv, pares observados muito acima dos do nulo tornam o p otimista demais.
# - Falhas da malha: se quase todas saírem "indefinida" em falhas_da_malha.csv, as coordenadas do CSV de coletas não foram lidas.
# - Pantanal: quase não há IFN; se aparecer nos resultados, conferir n_pad antes de ler qualquer coisa.
