"""
Extrai as listas oficiais da fauna publicadas em 2026:
  - Portaria MMA nº 1.704/2026 (DOU 17/06/2026): Anexo I (fauna ameaçada, nova redação
    do Anexo I da Portaria 444/2014) e Anexo II (fauna extinta, Anexo II da 444/2014)
  - Portaria GM/MMA nº 1.667/2026 (DOU 28/04/2026): Anexo I (peixes e invertebrados
    aquáticos ameaçados; revoga a Portaria 445/2014)

Uso:
    python extrair_listas_fauna_2026.py <p1704.pdf> <p1667.pdf> <saida.csv>

Requer: Python >= 3.8 e pdfplumber (pip install pdfplumber). Testado com pdfplumber 0.11.10.

Por que pdfplumber e não pdftotext: nessas portarias cada célula da tabela ocupa
várias linhas (ex.: "Invertebrados / Terrestres", "Hasemania / maxillaris"); o texto
corrido embaralha as colunas. As tabelas têm bordas, então a extração célula a
célula é estável.

O que pode quebrar e como perceber:
- Se uma página não tiver tabela detectável, os números daquela página somem; o
  script imprime ERRO com os números ausentes de cada anexo.
- Células com quebra no meio de uma palavra seriam unidas com espaço; o script
  lista nomes com mais de 4 palavras para revisão.
"""
import csv
import hashlib
import re
import sys

import pdfplumber

p1704, p1667, out = sys.argv[1:4]

def limpa(x):
    return re.sub(r"\s+", " ", (x or "").replace("\n", " ")).strip()

def separa(nome):
    p = nome.split(" ")
    rank, infra = "", ""
    if len(p) >= 4 and p[2] in ("subsp.", "var."):
        rank, infra = p[2], p[3]
    elif len(p) == 3:
        rank, infra = "ssp. (trinômio)", p[2]
    return p[0], (p[1] if len(p) > 1 else ""), rank, infra

def extrai(pdf_path, fonte, portaria):
    regs, anexo = [], "I"
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # o título "ANEXO II" aparece no texto da página antes da 2ª tabela
            txt = page.extract_text() or ""
            tabelas = page.extract_tables()
            # se a página tem "ANEXO II", a última tabela dela já é do Anexo II
            tem_anexo2 = "ANEXO II" in txt
            for ti, t in enumerate(tabelas):
                if tem_anexo2 and ti == len(tabelas) - 1:
                    anexo = "II"
                for row in t:
                    row = [limpa(c) for c in row]
                    if len(row) < 8 or not row[0].isdigit():
                        continue
                    n, star, grupo, classe, ordem, fam, nome, cat = row[:8]
                    pe = "(PE)" in cat.replace(" ", "").replace("CR(PE)", "CR (PE)") or "(PE)" in cat
                    cat_base = re.sub(r"\s*\(PE\)", "", cat).strip()
                    g, e, rank, infra = separa(nome)
                    regs.append({
                        "portaria": portaria,
                        "anexo": anexo,
                        "lista": ("fauna_extinta_444" if anexo == "II" else
                                  "fauna_ameacada_444" if portaria == "1704/2026"
                                  else "aquaticos_ameacados"),
                        "n_portaria": int(n),
                        "grupo": grupo,
                        "classe": classe,
                        "ordem": ordem,
                        "familia": fam,
                        "nome_cientifico": nome,
                        "genero": g,
                        "epiteto_especifico": e,
                        "rank_infraespecifico": rank,
                        "epiteto_infraespecifico": infra,
                        "categoria": cat_base,
                        "possivelmente_extinta": "sim" if pe else "nao",
                        "categoria_original": cat,
                        "asterisco": "sim" if star == "*" else "nao",
                        "fonte": fonte,
                    })
    # validação por anexo
    for a in sorted({r["anexo"] for r in regs}):
        nums = [r["n_portaria"] for r in regs if r["anexo"] == a]
        falt = sorted(set(range(1, max(nums) + 1)) - set(nums))
        dup = len(nums) - len(set(nums))
        print(f"{portaria} Anexo {a}: {len(nums)} registros, max {max(nums)}"
              + (f" | ERRO faltando {falt}" if falt else "")
              + (f" | ERRO {dup} duplicados" if dup else ""))
    longos = [r["nome_cientifico"] for r in regs if len(r["nome_cientifico"].split()) > 4]
    if longos:
        print("REVISAR nomes longos:", longos)
    return regs

r1704 = extrai(p1704, "Portaria MMA 1.704/2026 (DOU 17/06/2026, ed. 111-B, s.1 Extra B, p.15)",
               "1704/2026")
r1667 = extrai(p1667, "Portaria GM/MMA 1.667/2026 (DOU 28/04/2026, ed. 78, s.1, p.96)",
               "1667/2026")
regs = r1704 + r1667
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(regs[0].keys()))
    w.writeheader()
    w.writerows(regs)

for p in (p1704, p1667):
    print("sha256", p, hashlib.sha256(open(p, "rb").read()).hexdigest())
