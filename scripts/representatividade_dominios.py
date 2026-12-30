"""
representatividade_dominios.py

TESTE EXPLORATÓRIO (28/12/2026): os hexágonos padronizáveis (D10) se distribuem entre os domínios naturais do IBGE
na mesma proporção que os hexágonos do bioma? Os domínios entram só como estrato do teste, não como unidade de análise.

Medidas, por bioma:
  - D (dissimilaridade) = metade da soma de |fração dos padronizáveis no domínio - fração do bioma no domínio|.
    Lê-se como a parte dos padronizáveis que teria de mudar de domínio para reproduzir o bioma (0 = igual).
  - razão de representação por domínio = fração dos padronizáveis / fração do bioma (1 = proporcional).
  - eficiência = tamanho efetivo / tamanho real da amostra se os domínios fossem reponderados para reproduzir o bioma
    (Kish); só considera domínios com algum padronizável, e a fração do bioma sem nenhum sai à parte.

Nulo espacial: hexágonos vizinhos não são independentes. Em vez de sorteio simples, geram-se mapas aleatórios tão
agregados quanto o observado: mistura de ruído puro com ruído suavizado por um núcleo gaussiano, da qual se tomam os n
maiores valores do bioma. O peso e o alcance do componente suavizado são ajustados para reproduzir o número de pares de
padronizáveis a 1, 2, 4, 8 e 16 hexágonos de distância. (Um núcleo só, ajustado aos vizinhos imediatos, foi testado antes e
descartado: gerava mapas menos agregados que o real a partir de 3 hexágonos.) O nulo é conservador: se a agregação em
larga escala for causada pelos próprios domínios, ela também entra no nulo. O sorteio simples sai ao lado, para comparação.

Uso:
    python representatividade_dominios.py <hex_40k_albers.parquet> <regioes_v2025.shp> <biomas2025_flora_hex_bioma.parquet>
           <ocorrencias_flora_integrada.parquet> <pasta_saida>
Requer: geopandas, shapely 2, duckdb, pandas, numpy, scipy; biomas_hexagonos_2019_vs_2025.py na mesma pasta.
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
from scipy import fft
sys.path.insert(0, str(Path(__file__).parent))
from biomas_hexagonos_2019_vs_2025 import fracoes, ALBERS   # mesma função de recorte já conferida

SEMENTE = 20261228
N_SIM = 999                 # mapas nulos no caso principal
N_SIM_SENS = 299            # mapas nulos em cada análise de sensibilidade (p mínimo possível: 0,003)
N_MIN_DOMINIO = 30          # abaixo disso a proporção do domínio é instável: aparece marcada
BIOMAS = ["Amazônia", "Caatinga", "Cerrado", "Mata Atlântica", "Pampa", "Pantanal"]
JANELAS = {"todos os anos": 0, "a partir de 1985": 1985, "a partir de 2000": 2000}
NIVEIS = [0.6, 0.7, 0.8]
PRINCIPAL = (0.7, "todos os anos", "todos")
PESOS = [0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8, 0.95]      # peso do componente suavizado (0 = sorteio simples)
ESCALAS = [1, 1.5, 2, 3, 4.5, 6.5, 9, 13]                          # alcance do núcleo, em hexágonos
DISTANCIAS = (1, 2, 4, 8, 16)


def cobertura2n(n, f1, f2):
    """Cobertura de Chao extrapolada ao dobro da amostra (mesma fórmula da D10)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(f2 > 0, (n - 1) * f1 / ((n - 1) * f1 + 2 * f2), (n - 1) * (f1 - 1) / ((n - 1) * (f1 - 1) + 2))
        a = np.clip(np.nan_to_num(a, nan=0.0), 0, 1)
        return np.clip(1 - (f1 / n) * a ** (n + 1), 0, 1)


def dissim(dom, sel, k):
    """D para uma ou várias seleções (linhas = seleções). dom: código 0..k-1 de cada hexágono."""
    q = np.bincount(dom, minlength=k) / len(dom)
    m = np.stack([np.bincount(dom, weights=s, minlength=k) for s in np.atleast_2d(sel).astype(float)])
    return 0.5 * np.abs(m / m.sum(1, keepdims=True) - q).sum(1)


class Campo:
    """Gera campos aleatórios suavizados na grade hexagonal, usando os índices axiais q, r e a métrica hexagonal real."""
    def __init__(self, q, r):
        self.i, self.j = q - q.min(), r - r.min()
        self.forma = (self.i.max() + 60, self.j.max() + 60)     # folga: evita que lados opostos se toquem
        a = fft.fftfreq(self.forma[0]) * self.forma[0]; b = fft.fftfreq(self.forma[1]) * self.forma[1]
        A, B = np.meshgrid(a, b, indexing="ij")
        self.d2 = A**2 + A * B + B**2                             # distância² entre centros, em nº de hexágonos

    def suave(self, escala, rng, n):
        """n campos com núcleo gaussiano de alcance `escala` (em hexágonos), padronizados no bioma."""
        K = fft.rfft2(np.exp(-self.d2 / (2 * escala**2)).astype(np.float32)); dp = K_dp(K, self.forma)
        for _ in range(n):
            z = fft.irfft2(fft.rfft2(rng.standard_normal(self.forma, dtype=np.float32)) * K, s=self.forma)[self.i, self.j]
            yield z / dp

    def gerar(self, peso, escala, rng, n):
        """Mistura: raiz(peso) x campo suave + raiz(1 - peso) x ruído puro (variância total 1)."""
        for z in self.suave(escala, rng, n):
            yield np.sqrt(peso) * z + np.sqrt(1 - peso) * rng.standard_normal(len(z), dtype=np.float32)


def K_dp(K, forma):
    """Desvio-padrão teórico do campo suavizado (raiz da soma dos quadrados do núcleo)."""
    return np.sqrt((fft.irfft2(K, s=forma) ** 2).sum())


def topo(z, n):
    """Seleciona os n maiores valores."""
    s = np.zeros(len(z), bool); s[np.argpartition(-z, n - 1)[:n]] = True
    return s


def pares(q, r, dist):
    """Pares de hexágonos do conjunto separados por `dist` passos nos três eixos da grade."""
    pos = {(a, b): i for i, (a, b) in enumerate(zip(q, r))}
    p = [(i, pos[(a + da * dist, b + db * dist)]) for (a, b), i in pos.items()
         for da, db in ((1, 0), (0, 1), (1, -1)) if (a + da * dist, b + db * dist) in pos]
    return np.array(p).reshape(-1, 2).T


def testar_bioma(args):
    """Roda o caso principal e as sensibilidades de um bioma."""
    b, h, casos, universos = args
    k_b = BIOMAS.index(b); linhas, ajuste = [], []
    for nv, jan, uni in casos:
        n_sim = N_SIM if (nv, jan, uni) == PRINCIPAL else N_SIM_SENS
        rng = np.random.default_rng([SEMENTE, k_b, int(nv * 10), JANELAS[jan], list(universos).index(uni)])
        x = h[(h.bioma == b) & universos[uni]]
        s = x[f"pad_{nv}_{jan}"].to_numpy(); n = int(s.sum())
        dom, nomes = pd.factorize(x.cd_dominio, sort=True); k = len(nomes)
        campo = Campo(x.q.to_numpy(), x.r.to_numpy())
        viz = {d: pares(x.q.to_numpy(), x.r.to_numpy(), d) for d in DISTANCIAS}
        conta = lambda sel, d: int((sel[viz[d][0]] & sel[viz[d][1]]).sum())
        # Ajuste do nulo no caso principal (primeiro da lista); as sensibilidades usam o mesmo peso e alcance
        if (nv, jan, uni) == PRINCIPAL:
            obs = np.array([conta(s, d) for d in DISTANCIAS]); melhor = (np.inf,)
            for e in ESCALAS:
                suaves = list(campo.suave(e, rng, 16)); ruidos = [rng.standard_normal(len(x)) for _ in suaves]
                for w in PESOS:
                    m = np.mean([[conta(sel, d) for d in DISTANCIAS] for sel in
                                 (topo(np.sqrt(w) * a + np.sqrt(1 - w) * o, n) for a, o in zip(suaves, ruidos))], axis=0)
                    erro = (np.log((m + 1) / (obs + 1)) ** 2).sum()
                    melhor = min(melhor, (erro, w, e))
            _, peso, esc = melhor
        sims = np.array([topo(z, n) for z in campo.gerar(peso, esc, rng, n_sim)])
        Dobs = dissim(dom, s, k)[0]; Desp = dissim(dom, sims, k)
        Dsim = dissim(dom, np.array([topo(rng.random(len(x)), n) for _ in range(n_sim)]), k)
        q = np.bincount(dom, minlength=k) / len(dom); p = np.bincount(dom, weights=s, minlength=k) / n
        c = p > 0
        linhas.append({"bioma": b, "nivel": nv, "janela": jan, "universo": uni, "hexagonos": len(x), "padronizaveis": n,
                       "dominios": k, "dominios_sem_padronizavel": int((~c).sum()), "pct_bioma_sem_padronizavel": round(100 * q[~c].sum(), 1),
                       "D": round(Dobs, 3), "D_nulo_espacial_mediana": round(np.median(Desp), 3),
                       "D_nulo_espacial_p95": round(np.quantile(Desp, .95), 3),
                       "p_espacial": round((1 + (Desp >= Dobs).sum()) / (n_sim + 1), 3),
                       "D_sorteio_simples_p95": round(np.quantile(Dsim, .95), 3),
                       "p_sorteio_simples": round((1 + (Dsim >= Dobs).sum()) / (n_sim + 1), 3),
                       "eficiencia_reponderacao": round((q[c].sum() ** 2) / (q[c] ** 2 / p[c]).sum(), 2),
                       "peso_suave": peso, "alcance_hex": esc})
        if (nv, jan, uni) == PRINCIPAL:
            for d in viz:
                ajuste.append({"bioma": b, "distancia_hex": d, "pares_observados": conta(s, d),
                               "pares_nulo_mediana": float(np.median([conta(z, d) for z in sims[:200]]))})
    return linhas, ajuste


def main(c_grade, c_reg, c_bio, c_occ, saida):
    saida = Path(saida); saida.mkdir(parents=True, exist_ok=True)
    # 1. Universo: hexágonos com bioma dominante; domínio = o de maior área ENTRE OS DO PRÓPRIO BIOMA
    grade = gpd.read_parquet(c_grade)
    g = grade[grade.frac_brasil > 0][["hex_id", "q", "r", "frac_brasil", "geometry"]].to_crs(ALBERS).reset_index(drop=True)
    reg = gpd.read_file(c_reg).to_crs(ALBERS)
    fr = fracoes(g[["hex_id", "geometry"]], reg, "cd_reg_nat")
    dom_de = reg.set_index("cd_reg_nat").cd_dm_fito
    fd = fr.T.groupby(dom_de.reindex(fr.columns)).sum().T
    h = g.drop(columns="geometry").merge(pd.read_parquet(c_bio)[["hex_id", "bioma"]], on="hex_id")
    cod_bioma = {b: str(i + 1) for i, b in enumerate(BIOMAS)}
    fdh = fd.reindex(h.hex_id).to_numpy()
    mascara = np.array([[c[0] == cod_bioma[b] for c in fd.columns] for b in BIOMAS])[h.bioma.map(BIOMAS.index)]
    fdh = np.where(mascara, fdh, 0)
    h["cd_dominio"] = fd.columns.to_numpy()[fdh.argmax(1)]
    h["frac_dominio"] = fdh.max(1).round(4)
    nm = reg.drop_duplicates("cd_dm_fito").set_index("cd_dm_fito").nm_dm_fito
    h["nm_dominio"] = h.cd_dominio.map(nm)

    # 2. Padronizáveis por nível e janela (mesma regra da D10: n >= 20, S >= 10, cobertura(2n) >= C)
    con = duckdb.connect(); con.execute("SET threads=2")
    for jan, ano in JANELAS.items():
        filtro = f"AND ano >= {ano}" if ano else ""
        t = con.execute(f"""WITH fs AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM '{c_occ}'
              WHERE em_analise AND origem = 'nativa' AND nome_aceito_ffb IS NOT NULL {filtro} GROUP BY 1, 2)
              SELECT hex_id, sum(f)::DOUBLE n, count(*) S, sum((f=1)::int)::DOUBLE f1, sum((f=2)::int)::DOUBLE f2
              FROM fs GROUP BY 1""").df().set_index("hex_id")
        c = pd.Series(cobertura2n(t.n.values, t.f1.values, t.f2.values), index=t.index)
        c[(t.n < 20) | (t.S < 10)] = 0
        for nv in NIVEIS:
            h[f"pad_{nv}_{jan}"] = h.hex_id.map(c >= nv).fillna(False).astype(bool)
    h.to_parquet(saida / "hex_dominio_padronizavel.parquet", index=False)

    # 3. Teste por bioma (o caso principal vem primeiro porque ajusta o nulo). Principal: 0,7, todos os anos, todos os hexágonos. O resto é sensibilidade.
    universos = {"todos": h.index == h.index, "terra >= 25%": h.frac_brasil >= .25, "dominio >= 75%": h.frac_dominio >= .75}
    casos = [PRINCIPAL] + [(nv, jan, "todos") for jan in JANELAS for nv in NIVEIS if (nv, jan, "todos") != PRINCIPAL] + [(0.7, "todos os anos", u) for u in list(universos)[1:]]
    # Um processo por bioma: os sorteios têm semente própria, então o resultado não depende da ordem
    with ProcessPoolExecutor() as ex:
        partes = list(ex.map(testar_bioma, [(b, h, casos, {u: v for u, v in universos.items()}) for b in BIOMAS]))
    linhas = [l for p in partes for l in p[0]]; ajuste = [l for p in partes for l in p[1]]
    R = pd.DataFrame(linhas); R.to_csv(saida / "representatividade_resumo.csv", index=False, encoding="utf-8-sig")
    A = pd.DataFrame(ajuste); A.to_csv(saida / "ajuste_nulo_espacial.csv", index=False, encoding="utf-8-sig")

    # 4. Tabela por domínio (0,7) nas três janelas
    T = h.groupby(["bioma", "cd_dominio", "nm_dominio"]).size().rename("hexagonos").reset_index()
    for jan in JANELAS:
        m = h.groupby("cd_dominio")[f"pad_0.7_{jan}"].sum()
        T[f"pad_{jan}"] = T.cd_dominio.map(m).astype(int)
        T[f"pct_{jan}"] = (100 * T[f"pad_{jan}"] / T.hexagonos).round(1)
        tot = T.groupby("bioma")[[f"pad_{jan}", "hexagonos"]].transform("sum")
        T[f"razao_{jan}"] = (T[f"pad_{jan}"] / tot[f"pad_{jan}"] / (T.hexagonos / tot.hexagonos)).round(2)
    T["instavel"] = T.hexagonos < N_MIN_DOMINIO
    T.to_csv(saida / "representatividade_por_dominio.csv", index=False, encoding="utf-8-sig")
    sha = lambda c: hashlib.sha256(Path(c).read_bytes()).hexdigest()
    (saida / "proveniencia.json").write_text(json.dumps({
        "entradas_sha256": {Path(c).name: sha(c) for c in (c_grade, c_reg, c_bio, c_occ)}, "semente": SEMENTE, "n_sim": N_SIM, "n_sim_sensibilidade": N_SIM_SENS,
        "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__,
        "geopandas": gpd.__version__, "duckdb": duckdb.__version__}, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.set_option("display.width", 260); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)
    print(R.to_string(index=False)); print(A.pivot(index="bioma", columns="distancia_hex").to_string()); print(T.to_string(index=False))


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(*sys.argv[1:6])

# O que pode quebrar / como perceber:
# - Total de padronizáveis por bioma diferente da D10 (0,7, todos os anos): base ou camada de biomas trocada.
# - ajuste_nulo_espacial.csv: se os pares observados nas distâncias maiores forem muito maiores que os do nulo, o nulo
#   é menos agregado que a realidade em larga escala e o p espacial fica otimista (exagera a evidência).
# - Bioma com poucos padronizáveis (Pantanal, Pampa): o D esperado ao acaso já é alto; ler sempre contra o nulo.
