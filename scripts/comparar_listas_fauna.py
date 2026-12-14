"""
Compara a fauna da Portaria 148/2022 (Anexos 2 e 3) com a fauna de 2026
(Portaria 1.704/2026, terrestre + extintas; Portaria 1.667/2026, aquáticos).

Uso:
    python comparar_listas_fauna.py <lista_fauna_portaria_148_2022.csv> \
        <lista_fauna_ameacada_2026.csv> <saida.csv>

Requer: Python >= 3.8, só biblioteca padrão.

A comparação é feita sobre o CONJUNTO das listas, não anexo a anexo, para captar
táxons que mudaram de lista (ex.: da 444 para a lista de aquáticos). A coluna
`mudou_de_lista` sinaliza isso.

Classes (`tipo_mudanca`): mantida_mesma_categoria, mantida_categoria_subiu,
mantida_categoria_desceu, provavel_mudanca_nome, agregacao_subespecies (várias
subespécies de 2022 → espécie em 2026, ou o inverso), entrou, saiu.

Regras de pareamento (HIPÓTESES; conferir em Taxonomic Catalog of the Brazilian Fauna /
CBRO / SBH / SBMz):
  (a) mesmo epíteto, gênero diferente, mesma família OU mesma ordem
  (b) mesmo gênero e grafia com similaridade ≥ 0,90
  (c) gênero+epíteto concatenados iguais (erro de diagramação)
  (d) binômio de 2026 = dois primeiros termos de trinômio(s) de 2022 (ou o inverso)
Candidatos marcados com asterisco na 1.704 (= "não constava na 148") são descartados
dos pareamentos (a) e (b), porque o MMA os declara novos.

O que pode quebrar e como perceber: epítetos comuns (ex.: "brasiliensis") podem
gerar pares falsos via regra (a) quando família/ordem coincidem; todos os pares saem
listados para revisão. Gravidade: VU<EN<CR<EW<RE<EX (EW/RE/EX só aparecem em extintas).
"""
import csv
import difflib
import sys
from collections import Counter, defaultdict

f22, f26, out = sys.argv[1:4]
ler = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
A = {r["nome_cientifico"]: r for r in ler(f22)}
B = {r["nome_cientifico"]: r for r in ler(f26)}

GRAV = {"VU": 1, "EN": 2, "CR": 3, "EW": 4, "RE": 5, "EX": 6}
# lista equivalente para detectar mudança de anexo
EQUIV = {"aquaticos_ameacados_445": "aquaticos_ameacados"}

linhas, usA, usB = [], set(), set()

def reg(tipo, ra, rb, obs=""):
    la = EQUIV.get(ra["lista"], ra["lista"]) if ra else ""
    lb = rb["lista"] if rb else ""
    linhas.append({
        "tipo_mudanca": tipo,
        "grupo": (rb or ra)["grupo"],
        "nome_2022": ra["nome_cientifico"] if ra else "",
        "familia_2022": ra["familia"] if ra else "",
        "lista_2022": ra["lista"] if ra else "",
        "categoria_2022": ra["categoria_original"] if ra else "",
        "nome_2026": rb["nome_cientifico"] if rb else "",
        "familia_2026": rb["familia"] if rb else "",
        "lista_2026": lb,
        "portaria_2026": rb["portaria"] if rb else "",
        "categoria_2026": rb["categoria_original"] if rb else "",
        "asterisco_2026": rb["asterisco"] if rb else "",
        "mudou_de_lista": "sim" if (ra and rb and la != lb) else "",
        "observacao": obs,
    })

def cat_tipo(ra, rb):
    ca, cb = GRAV[ra["categoria"]], GRAV[rb["categoria"]]
    return ("mantida_mesma_categoria" if ca == cb else
            "mantida_categoria_subiu" if cb > ca else "mantida_categoria_desceu")

# 1) idênticos
for n in sorted(set(A) & set(B)):
    obs = ""
    if A[n]["provavelmente_extinta"] == "sim" and B[n]["possivelmente_extinta"] != "sim":
        obs = "perdeu a marcação de possivelmente extinta"
    if A[n]["provavelmente_extinta"] != "sim" and B[n]["possivelmente_extinta"] == "sim":
        obs = "passou a possivelmente extinta"
    reg(cat_tipo(A[n], B[n]), A[n], B[n], obs)
    usA.add(n); usB.add(n)

soA = {n: r for n, r in A.items() if n not in usA}
soB = {n: r for n, r in B.items() if n not in usB}
novo = lambda rb: rb["portaria"] == "1704/2026" and rb["asterisco"] == "sim"

# 2) regra (d): agregação/desagregação de subespécies
bin2 = lambda n: " ".join(n.split()[:2])
for nb, rb in sorted(soB.items()):
    if nb in usB or len(nb.split()) != 2:
        continue
    filhos = [na for na in soA if na not in usA and len(na.split()) == 3 and bin2(na) == nb]
    if filhos:
        for na in filhos:
            usA.add(na)
            reg("agregacao_subespecies", soA[na], rb,
                f"{len(filhos)} subespécie(s) de 2022 → espécie em 2026")
        usB.add(nb)
for na, ra in sorted(soA.items()):
    if na in usA or len(na.split()) != 2:
        continue
    filhos = [nb for nb in soB if nb not in usB and len(nb.split()) == 3 and bin2(nb) == na]
    if filhos:
        for nb in filhos:
            usB.add(nb)
            reg("agregacao_subespecies", ra, soB[nb],
                f"espécie de 2022 → {len(filhos)} subespécie(s) em 2026")
        usA.add(na)

# 2b) regra (e): subespécie de 2022 elevada a espécie em 2026 (mesmo gênero; o epíteto
#     infraespecífico de 2022 vira epíteto específico em 2026), ex.:
#     Platyrinchus mystaceus niveigularis → Platyrinchus niveigularis;
#     Dendrexetastes rufigula paraensis → Dendrexetastes paraensis paraensis
for na, ra in sorted(soA.items()):
    if na in usA or len(na.split()) != 3:
        continue
    for nb, rb in sorted(soB.items()):
        if nb in usB or rb["genero"] != ra["genero"]:
            continue
        if rb["epiteto_especifico"] == ra["epiteto_infraespecifico"]:
            usA.add(na); usB.add(nb)
            reg("provavel_mudanca_nome", ra, rb,
                "subespécie elevada a espécie (epíteto infra de 2022 = específico de 2026)")
            break

# 3) regras (a), (b), (c)
idxB = defaultdict(list)
for nb, rb in soB.items():
    idxB[rb["epiteto_infraespecifico"] or rb["epiteto_especifico"]].append(nb)

for na, ra in sorted(soA.items()):
    if na in usA:
        continue
    ep = ra["epiteto_infraespecifico"] or ra["epiteto_especifico"]
    cand = []
    for nb in idxB.get(ep, []):
        rb = soB[nb]
        if nb in usB or novo(rb) or rb["genero"] == ra["genero"]:
            continue
        if rb["familia"] == ra["familia"] or rb["ordem"] == ra["ordem"]:
            # epíteto infraespecífico idêntico exige também o específico idêntico
            if len(na.split()) == 3 and ra["epiteto_especifico"] != rb["epiteto_especifico"]:
                continue
            cand.append((1.0, nb, "mesmo epíteto, outro gênero (transferência?)"))
    for nb, rb in soB.items():
        if nb in usB or novo(rb):
            continue
        if nb.replace(" ", "") == na.replace(" ", ""):
            cand.append((1.1, nb, "mesmo nome com espaçamento diferente"))
        elif rb["genero"] == ra["genero"]:
            s = difflib.SequenceMatcher(None, na, nb).ratio()
            if s >= 0.90:
                cand.append((s, nb, f"grafia parecida ({s:.2f})"))
    if cand:
        cand.sort(reverse=True)
        s, nb, obs = cand[0]
        if len(cand) > 1:
            obs += f" | {len(cand)} candidatos"
        usA.add(na); usB.add(nb)
        t = "provavel_mudanca_nome"
        if GRAV[ra["categoria"]] != GRAV[soB[nb]["categoria"]]:
            obs += f" | categoria {ra['categoria']}→{soB[nb]['categoria']}"
        reg(t, ra, soB[nb], obs)

# 3b) Pares de curadoria manual (HIPÓTESES, não verificadas em catálogo taxonômico).
#     Ficam no código para serem versionados; cada um vira "provavel_mudanca_nome".
MANUAIS = [
    ("Manta birostris", "Mobula birostris",
     "Manta sinonimizado em Mobula (família/ordem também mudaram no DOU)"),
    ("Pogonias cromis", "Pogonias courbina",
     "provável reconhecimento da população sul-atlântica como P. courbina"),
    ("Hypanus americanus", "Hypanus berthalutzae",
     "provável descrição de H. berthalutzae para a população brasileira"),
    ("Melanophryniscus dorsalis", "Melanophryniscus formosus",
     "provável separação/renomeação; M. formosus entrou sem asterisco e M. dorsalis saiu"),
]
for na, nb, obs in MANUAIS:
    if na in soA and nb in soB and na not in usA and nb not in usB:
        usA.add(na); usB.add(nb)
        o = "HIPÓTESE (curadoria manual): " + obs
        if GRAV[soA[na]["categoria"]] != GRAV[soB[nb]["categoria"]]:
            o += f" | categoria {soA[na]['categoria']}→{soB[nb]['categoria']}"
        reg("provavel_mudanca_nome", soA[na], soB[nb], o)

# 4) restantes
for na, ra in sorted(soA.items()):
    if na not in usA:
        reg("saiu", ra, None)
for nb, rb in sorted(soB.items()):
    if nb not in usB:
        obs = ""
        if rb["asterisco"] == "nao":
            obs = ("entrou sem asterisco: " +
                   ("1.704 declara que constava na 148, mas não há par" if rb["portaria"] == "1704/2026"
                    else "a 1.667 não define o asterisco; táxon ausente da 148 por nome"))
        reg("entrou", None, rb, obs)

with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
    w.writeheader()
    w.writerows(linhas)

print(dict(Counter(l["tipo_mudanca"] for l in linhas)))
# validação cruzada com o asterisco
for port in ("1704/2026", "1667/2026"):
    c = Counter((l["tipo_mudanca"] == "entrou", l["asterisco_2026"])
                for l in linhas if l["portaria_2026"] == port)
    print(port, "(entrou?, asterisco) →", dict(c))
print("mudaram de lista:", [(l["nome_2022"], l["lista_2022"], "→", l["lista_2026"])
                            for l in linhas if l["mudou_de_lista"]])
