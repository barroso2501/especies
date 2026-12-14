"""
Extrai os anexos da Portaria MMA nº 148/2022 (DOU 08/06/2022) para CSV:
  - Anexo 1  -> flora ameaçada (substitui anexo da Portaria 443/2014)
  - Anexo 2  -> fauna ameaçada (Anexo I) e fauna extinta (Anexo II) da Portaria 444/2014
  - Anexo 3  -> peixes e invertebrados aquáticos ameaçados (Anexo I) da Portaria 445/2014
               (o Anexo II, de extintas, está vazio por decisão da própria portaria)

Uso:
    python extrair_portaria_148_2022.py <portaria148.pdf> <pasta_saida>

Requer: poppler-utils (pdftotext) no PATH; Python >= 3.8, só biblioteca padrão.

ATENÇÃO — semântica do asterisco é OPOSTA à da Portaria 1.783/2026:
  aqui "*" = "espécie constante na lista anterior (2014)";
  na 1.783/2026 "*" = "espécie que não constava na lista anterior (148/2022)".

O que pode quebrar e como perceber:
- Linhas quebradas no PDF (nome longo ou "CR" com "(PEX)" na linha de baixo) são
  remontadas juntando a linha seguinte; se algo escapar, o script imprime ERRO
  com os números faltantes de cada seção.
- Autores colados ao nome ("Taub.", "Borsini", "Steyerm.") são removidos para
  a coluna `autor_no_dou`; um autor novo e desconhecido passaria como epíteto.
"""
import csv
import hashlib
import os
import re
import subprocess
import sys

pdf, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)

txt = subprocess.run(["pdftotext", "-layout", pdf, "-"],
                     capture_output=True, text=True, check=True).stdout
lines = txt.splitlines()

# --- 1) Limpeza: remove cabeçalhos/rodapés de página do navegador ------------
lixo = re.compile(r"^\s*(https?://|\d{2}/\d{2}/\d{4} \d{2}:\d{2})")
lines = [l for l in lines if not lixo.match(l)]

# --- 2) Recorte das seções pelos títulos dos anexos -------------------------
def idx(pattern, start=0):
    for i in range(start, len(lines)):
        if re.search(pattern, lines[i]):
            return i
    raise ValueError(pattern)

i_flora = idx(r"ANEXO\. LISTA OFICIAL DE ESPÉCIES DA FLORA")
i_fauna = idx(r"ANEXO 2\. Atualiza")
i_faunaEx = idx(r"ANEXO II\. LISTA OFICIAL DE ESPÉCIES EXTINTAS", i_fauna)
i_aquat = idx(r"ANEXO 3\. Atualiza")
i_aquatEx = idx(r"ANEXO II\. LISTA OFICIAL DE ESPÉCIES EXTINTAS", i_aquat)

CAT = r"(VU|EN|CR|EW|EX|RE)"
AUTORES = {"Taub.", "Borsini", "Steyerm."}  # autores que aparecem colados ao nome

# --- 3) Remonta linhas quebradas: junta linha sem categoria final à seguinte --
def remontar(bloco):
    out, buf = [], ""
    # linhas que encerram o registro corrente: cabeçalho de grupo (MAIÚSCULAS),
    # legenda ("* Espécies...", "VU Vulnerável"...), títulos de anexo e de tabela
    fim = re.compile(r"^([A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{4,}$|\*|(VU|EN|CR|EW|EX|RE)\b.*[a-zé]|ANEXO|# )")
    for l in bloco:
        s = l.strip()
        if not s:
            continue
        if s == "(PEX)" and buf:                        # "(PEX)" sozinho na linha
            buf += " (PEX)"
            continue
        if re.match(r"^\d+\s", s):                      # começa novo registro
            if buf:
                out.append(buf)
            buf = s
        elif fim.match(s):                              # cabeçalho/legenda
            if buf:
                out.append(buf)
                buf = ""
            out.append(s)
        elif buf:                                       # continuação do nome
            buf += " " + s
        else:
            out.append(s)
    if buf:
        out.append(buf)
    # registros cuja categoria ficou no meio por causa da continuação
    fix = []
    for r in out:
        m = re.match(rf"^(.*?)\s+{CAT}\s+(.+)$", r)
        if m and not re.search(rf"\s{CAT}(\s*\(PEX\))?$", r):
            r = f"{m.group(1)} {m.group(3)} {m.group(2)}"
        fix.append(re.sub(r"\s+", " ", r))
    return fix

def separa_nome(nome):
    partes = nome.split(" ")
    autor = ""
    if partes and partes[-1] in AUTORES:
        autor = partes.pop()
    nome = " ".join(partes)
    rank, infra = "", ""
    if len(partes) >= 4 and partes[2] in ("subsp.", "var.", "f."):
        rank, infra = partes[2], partes[3]
    elif len(partes) == 3:                       # trinômio zoológico (subespécie)
        rank, infra = "ssp. (trinômio)", partes[2]
    return nome, partes[0], (partes[1] if len(partes) > 1 else ""), rank, infra, autor

def parse(bloco, tem_ordem, fonte, lista):
    regs, grupo = [], ""
    pat = (re.compile(rf"^(\d+) (\*?) ?(\S+) (\S+) (.+?) {CAT}( \(PEX\))?$") if tem_ordem
           else re.compile(rf"^(\d+) (\*?) ?(\S+) (.+?) {CAT}( \(PEX\))?$"))
    for r in remontar(bloco):
        if re.fullmatch(r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{4,}", r):   # ex.: "ANFÍBIOS", "PEIXES"
            grupo = r.title()
            continue
        m = pat.match(r)
        if not m:
            continue
        g = m.groups()
        if tem_ordem:
            n, star, ordem, fam, nome, cat, pex = g
        else:
            n, star, fam, nome, cat, pex = g
            ordem = ""
        nome = nome.strip()
        vazio = nome in ("Hippeastrum",)          # epíteto ausente no próprio DOU
        nome_l, gen, ep, rank, infra, autor = separa_nome(nome)
        regs.append({
            "lista": lista,
            "n_portaria": int(n),
            "grupo": grupo,
            "ordem": ordem,
            "familia": fam,
            "nome_cientifico": nome_l + (f" [epíteto ausente no DOU, nº {n}]" if vazio else ""),
            "genero": gen,
            "epiteto_especifico": ep,
            "rank_infraespecifico": rank,
            "epiteto_infraespecifico": infra,
            "autor_no_dou": autor,
            "categoria": cat,
            "provavelmente_extinta": "sim" if pex else "nao",
            "categoria_original": cat + (" (PEX)" if pex else ""),
            "constava_lista_2014": "sim" if star else "nao",
            "fonte": fonte,
        })
    nums = [x["n_portaria"] for x in regs]
    falt = sorted(set(range(1, max(nums) + 1)) - set(nums)) if nums else []
    print(f"{lista}: {len(regs)} registros, max Nº {max(nums) if nums else 0}"
          + (f" | ERRO faltando {falt}" if falt else ""))
    return regs

FONTE = "Portaria MMA 148/2022 (DOU 08/06/2022, ed. 108, s.1, p.74)"
flora = parse(lines[i_flora:i_fauna], False, FONTE, "flora_ameacada")
fauna = parse(lines[i_fauna:i_faunaEx], True, FONTE, "fauna_ameacada_444")
fauna_ex = parse(lines[i_faunaEx:i_aquat], True, FONTE, "fauna_extinta_444")
aquat = parse(lines[i_aquat:i_aquatEx], True, FONTE, "aquaticos_ameacados_445")

def grava(regs, nome, campos_excluir=()):
    campos = [c for c in regs[0].keys() if c not in campos_excluir]
    with open(os.path.join(outdir, nome), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(regs)

grava(flora, "lista_flora_ameacada_portaria_148_2022.csv", ("ordem", "grupo"))
grava(fauna + fauna_ex + aquat, "lista_fauna_portaria_148_2022.csv")

sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
print("sha256 PDF:", sha)
