"""
Confere a comparação flora 148/2022 × 1.783/2026 contra a Flora e Funga do Brasil (FFB):
  - renomeações prováveis: o nome de 2022 resolve (aceito ou via sinônimo) para o nome de 2026?
  - saídas: o nome de 2022 virou sinônimo de algo? Esse algo está na lista de 2026?
  - entradas sem asterisco e sem par: algum órfão de 2022 é sinônimo do nome de 2026?

Uso:
    python verificar_comparacao_flora_com_ffb.py <comparacao_flora.csv> <ffb_flora_nomes_aceitos.csv> \
        <ffb_sinonimos.csv> <saida.csv>

Requer: Python >= 3.8, só biblioteca padrão.
Acrescenta as colunas `ffb_nome_aceito_2022`, `ffb_nome_aceito_2026` e `verificacao_ffb`.

O que pode quebrar: homônimos sem autor (22 na FFB v393.434) podem levar a um aceito errado;
casos com mais de um aceito possível são marcados como "ambíguo".
"""
import csv
import sys
from collections import Counter, defaultdict

fc, fa, fs, out = sys.argv[1:5]
ler = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
comp, aceitos, sins = ler(fc), ler(fa), ler(fs)

aceito = {r["nome_cientifico"] for r in aceitos}
sin2ac = defaultdict(set)
for s in sins:
    if s["reino"] == "Plantae":
        sin2ac[s["sinonimo"]].add(s["nome_aceito"])

def resolve(n):
    if not n:
        return ""
    if n in aceito:
        return n
    a = sin2ac.get(n, set())
    return "|".join(sorted(a)) if a else "NAO_ENCONTRADO"

nomes_2026 = {r["nome_2026"] for r in comp if r["nome_2026"]}
ac_2026 = {resolve(n) for n in nomes_2026}

for r in comp:
    a22, a26 = resolve(r["nome_2022"]), resolve(r["nome_2026"])
    r["ffb_nome_aceito_2022"], r["ffb_nome_aceito_2026"] = a22, a26
    t = r["tipo_mudanca"]
    if t == "provavel_mudanca_nome":
        v = ("CONFIRMADA: mesmo nome aceito" if a22 and a22 == a26 and "NAO" not in a22 else
             "ambígua" if "|" in a22 else
             f"NÃO confirmada (2022→{a22}; 2026→{a26})")
    elif t == "saiu":
        if a22 == "NAO_ENCONTRADO":
            v = "nome de 2022 não encontrado na FFB"
        elif a22 in ac_2026:
            v = f"provável renomeação não pareada: aceito {a22} está na lista 2026"
        elif a22 != r["nome_2022"]:
            v = f"sinonimizado em {a22} (que NÃO está na lista 2026)"
        else:
            v = "nome ainda aceito na FFB e ausente da lista 2026 → saída real provável"
    elif t in ("entrou_sem_asterisco_sem_par",):
        orf = [x["nome_2022"] for x in comp if x["tipo_mudanca"] == "saiu" and resolve(x["nome_2022"]) == a26]
        v = ("par encontrado via FFB: " + "; ".join(orf)) if orf else "sem par também na FFB"
    elif t.startswith("mantida"):
        v = "" if a22 == r["nome_2022"] else f"nome aceito na FFB: {a22}"
    else:  # entrou
        v = "" if a26 == r["nome_2026"] else f"nome aceito na FFB: {a26}"
    r["verificacao_ffb"] = v

with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(comp[0].keys()))
    w.writeheader()
    w.writerows(comp)

for t in ("provavel_mudanca_nome", "saiu", "entrou_sem_asterisco_sem_par"):
    c = Counter(r["verificacao_ffb"].split(":")[0].split(" (")[0].split(" em ")[0]
                for r in comp if r["tipo_mudanca"] == t)
    print(t, dict(c))
print("mantidas/entradas cujo nome da portaria não é o aceito na FFB:",
      sum(1 for r in comp if r["tipo_mudanca"] in ("entrou",) or r["tipo_mudanca"].startswith("mantida")
          if r["verificacao_ffb"]))
