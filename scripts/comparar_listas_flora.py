"""
Compara a lista da flora ameaçada da Portaria 148/2022 com a da 1.783/2026.

Uso:
    python comparar_listas_flora.py <csv_148_2022> <csv_1783_2026> <saida.csv>

Requer: Python >= 3.8, só biblioteca padrão (difflib para similaridade de nomes).

Classes de mudança (coluna `tipo_mudanca`):
  mantida_mesma_categoria   nome idêntico nas duas listas, categoria igual
  mantida_categoria_subiu   nome idêntico, categoria mais grave em 2026 (ex.: VU→EN)
  mantida_categoria_desceu  nome idêntico, categoria menos grave em 2026
  entrou                    só em 2026, sem par plausível em 2022
  saiu                      só em 2022, sem par plausível em 2026
  provavel_mudanca_nome     par 2022↔2026 sugerido por regra (mesmo epíteto em outro
                            gênero, ou grafia muito parecida no mesmo gênero).
                            HIPÓTESE: precisa ser confirmado na Flora e Funga do Brasil.

O que pode quebrar e como perceber:
- A heurística de par pode juntar duas espécies diferentes que compartilham epíteto
  (ex.: "glaziovii" é comum). Por isso só aceita par quando o epíteto é igual E a
  família é a mesma, ou quando a similaridade de grafia é ≥ 0,90 no mesmo gênero.
  Pares aceitos são listados na saída para revisão manual.
- PEX (2022) e PE (2026) são tratados como equivalentes a CR para a ordem de gravidade.
"""
import csv
import difflib
import sys
from collections import Counter, defaultdict

f148, f1783, out = sys.argv[1:4]
ler = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
a, b = ler(f148), ler(f1783)

GRAV = {"VU": 1, "EN": 2, "CR": 3}
A = {r["nome_cientifico"]: r for r in a}
B = {r["nome_cientifico"]: r for r in b}

linhas = []
def reg(tipo, ra, rb, obs=""):
    linhas.append({
        "tipo_mudanca": tipo,
        "nome_2022": ra["nome_cientifico"] if ra else "",
        "familia_2022": ra["familia"] if ra else "",
        "categoria_2022": ra["categoria_original"] if ra else "",
        "nome_2026": rb["nome_cientifico"] if rb else "",
        "familia_2026": rb["familia"] if rb else "",
        "categoria_2026": rb["categoria_original"] if rb else "",
        "asterisco_2026_nova": rb["nova_em_relacao_148_2022"] if rb else "",
        "observacao": obs,
    })

# 1) nomes idênticos
for nome in sorted(set(A) & set(B)):
    ca, cb = GRAV[A[nome]["categoria"]], GRAV[B[nome]["categoria"]]
    tipo = ("mantida_mesma_categoria" if ca == cb else
            "mantida_categoria_subiu" if cb > ca else "mantida_categoria_desceu")
    reg(tipo, A[nome], B[nome])

so_a = {n: A[n] for n in set(A) - set(B)}
so_b = {n: B[n] for n in set(B) - set(A)}

# 2) pares prováveis de mudança de nome
def epit(r):  # epíteto mais "terminal" (infra se houver, senão específico)
    return r["epiteto_infraespecifico"] or r["epiteto_especifico"]

usados_a, usados_b = set(), set()
idx_b_ep = defaultdict(list)
for n, r in so_b.items():
    idx_b_ep[epit(r)].append(n)

for na, ra in sorted(so_a.items()):
    if "ausente" in na:
        continue
    cand = []
    # (a) mesmo epíteto, mesma família, gênero diferente → transferência genérica
    for nb in idx_b_ep.get(epit(ra), []):
        rb = so_b[nb]
        if rb["familia"] == ra["familia"] and rb["genero"] != ra["genero"]:
            cand.append((1.0, nb, "mesmo epíteto, outro gênero (transferência?)"))
    # (b) mesmo gênero, grafia muito parecida → correção ortográfica
    for nb, rb in so_b.items():
        if rb["genero"] == ra["genero"]:
            s = difflib.SequenceMatcher(None, na, nb).ratio()
            if s >= 0.90:
                cand.append((s, nb, f"grafia parecida (similaridade {s:.2f})"))
    # descarta candidatos que a própria 1.783 marca como NOVOS (asterisco = não
    # constava na 148): se o MMA diz que é novo, não é renomeação de táxon antigo
    cand = [c for c in cand if c[1] not in usados_b
            and so_b[c[1]]["nova_em_relacao_148_2022"] != "sim"]
    if len(cand) >= 1:
        cand.sort(reverse=True)
        s, nb, obs = cand[0]
        if len(cand) > 1:
            obs += f" | {len(cand)} candidatos; escolhido o de maior escore"
        usados_a.add(na); usados_b.add(nb)
        reg("provavel_mudanca_nome", ra, so_b[nb], obs)

# 2b) Segunda passada guiada pelo asterisco oficial: táxons de 2026 SEM asterisco
#     (MMA afirma que já constavam na 148) e ainda sem par. Procura, na mesma
#     família, um órfão de 2022 cujo epíteto tenha o mesmo radical — cobre a troca
#     de terminação por concordância de gênero (biflorum→biflora, flexuosus→flexuosa)
#     e epíteto infraespecífico promovido (var. carajarum → Mimosa carajarum).
def radical_sim(x, y):
    return difflib.SequenceMatcher(None, x[:-2], y[:-2]).ratio() if min(len(x), len(y)) > 4 else 0

for nb, rb in sorted(so_b.items()):
    if nb in usados_b or rb["nova_em_relacao_148_2022"] == "sim":
        continue
    cand = []
    for na, ra in so_a.items():
        if na in usados_a or "ausente" in na or ra["familia"] != rb["familia"]:
            continue
        s = max(radical_sim(epit(ra), rb["epiteto_especifico"]),
                radical_sim(ra["epiteto_especifico"], rb["epiteto_especifico"]))
        if s >= 0.75:
            cand.append((s, na))
    if cand:
        cand.sort(reverse=True)
        s, na = cand[0]
        obs = (f"sem asterisco na 1.783 (MMA indica que já constava); radical do epíteto "
               f"similar ({s:.2f})" + (f" | {len(cand)} candidatos" if len(cand) > 1 else ""))
        usados_a.add(na); usados_b.add(nb)
        reg("provavel_mudanca_nome", so_a[na], rb, obs)

# 3) Hippeastrum com epíteto ausente no DOU de 2022
for na, ra in so_a.items():
    if "ausente" in na:
        usados_a.add(na)
        reg("saiu", ra, None,
            "epíteto ausente no DOU 2022; provavelmente H. papilio (CR) ou H. reginae (EN), "
            "que aparecem em 2026 com a mesma categoria — HIPÓTESE")

# 4) restantes
for na, ra in sorted(so_a.items()):
    if na not in usados_a:
        reg("saiu", ra, None)
for nb, rb in sorted(so_b.items()):
    if nb not in usados_b:
        if rb["nova_em_relacao_148_2022"] == "sim":
            reg("entrou", None, rb)
        else:
            # inconsistência: MMA diz que constava, mas não há par automático
            mesmos = sorted(n for n, r in so_a.items()
                            if n not in usados_a and r["familia"] == rb["familia"])
            reg("entrou_sem_asterisco_sem_par", None, rb,
                "MMA não marca como nova, mas nenhum par automático encontrado; órfãos "
                "de 2022 na mesma família: " + "; ".join(mesmos[:12]))

# 5) Anotações manuais (HIPÓTESES de curadoria, não verificadas na Flora e Funga):
#    registradas aqui para ficarem versionadas junto com o código.
HIPOTESES = {
    "Aiouea tetragona": "provável nome novo para Cinnamomum quadrangulum (VU→VU; "
                        "'tetragona' e 'quadrangulum' têm o mesmo significado)",
    "Persea meziana": "provável nome novo para Persea microphylla (VU→VU, mesmo gênero)",
    "Dyckia caudata": "provável par com um dos Encholirium órfãos de categoria EN "
                      "(gracile ou splendidum)",
    "Dyckia viridiflora": "provável par com um dos Encholirium órfãos de categoria EN "
                          "(gracile ou splendidum)",
    "Dyckia hennigiana": "provável par com um dos Encholirium órfãos de categoria CR "
                         "(irwinii ou kranzianum)",
    "Dyckia penduliflora": "provável par com um dos Encholirium órfãos de categoria CR "
                           "(irwinii ou kranzianum)",
    "Acicarpha blupeuroides": "grafia na 1.783 parece erro de digitação de 'bupleuroides'",
}
for l in linhas:
    h = HIPOTESES.get(l["nome_2026"])
    if h:
        l["observacao"] = (l["observacao"] + " | HIPÓTESE: " + h).strip(" |")
    if l["categoria_2022"].endswith("(PEX)") and not l["categoria_2026"].endswith("(PE)") \
            and l["nome_2026"]:
        l["observacao"] = (l["observacao"] + " | perdeu a marcação de possivelmente extinta").strip(" |")

with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
    w.writeheader()
    w.writerows(linhas)

cont = Counter(l["tipo_mudanca"] for l in linhas)
print(dict(cont))

# 5) checagem cruzada com o asterisco oficial da 1.783 ("não constava na 148")
entrou_sem_ast = [l["nome_2026"] for l in linhas
                  if l["tipo_mudanca"] == "entrou" and l["asterisco_2026_nova"] != "sim"]
mantida_com_ast = [l["nome_2026"] for l in linhas
                   if l["tipo_mudanca"].startswith("mantida") and l["asterisco_2026_nova"] == "sim"]
renome_ast = Counter(l["asterisco_2026_nova"] for l in linhas
                     if l["tipo_mudanca"] == "provavel_mudanca_nome")
print("entrou mas SEM asterisco na 1.783:", len(entrou_sem_ast), entrou_sem_ast[:40])
print("mantida mas COM asterisco na 1.783:", len(mantida_com_ast), mantida_com_ast[:40])
print("asterisco entre prováveis renomeações:", dict(renome_ast))
