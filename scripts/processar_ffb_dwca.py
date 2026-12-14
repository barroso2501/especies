"""
Processa o Darwin Core Archive da Flora e Funga do Brasil (lista oficial, JBRJ/IPT)
e cruza com as listas nacionais de espécies ameaçadas de flora e funga.

Uso:
    python processar_ffb_dwca.py <dwca.zip> <lista_flora_1783.csv> <lista_funga_1696.csv> <pasta_saida>

Requer: Python >= 3.8, só biblioteca padrão.

Saídas (UTF-8 com BOM):
  ffb_<versao>_flora_nomes_aceitos.csv   Plantae (inclui algas), táxons aceitos em nível de
                                         espécie e infraespecífico, com atributos e status de ameaça
  ffb_<versao>_funga_nomes_aceitos.csv   Fungi, idem
  ffb_<versao>_sinonimos.csv             sinônimo → nome aceito (resolução de nomes)
  cruzamento_ameacadas_x_ffb.csv         cada táxon das listas de ameaçadas e como ele casou

Regras do cruzamento de status (coluna `ameaca_casamento`), em ordem de tentativa:
  nome_aceito              nome da portaria = nome aceito na FFB
  via_sinonimo             nome da portaria = sinônimo na FFB; o status vai para o nome aceito
  via_grafia_aproximada    grafia próxima (similaridade >= 0,88, inclusive no gênero) que
                           resolve para um aceito — HIPÓTESE, conferir
  sinonimo_sem_aceito_na_ffb  nome existe como sinônimo, mas a FFB não indica o aceito
  nome_sem_status_na_ffb      nome existe na FFB sem status taxonômico
  nao_encontrado           nenhuma das alternativas
Se dois nomes da portaria caírem no mesmo aceito (ex.: dois sinônimos), as categorias
são concatenadas e o caso é sinalizado em `ameaca_conflito`.

O que pode quebrar e como perceber:
- O nome canônico é montado com gênero + epíteto(s), sem autor. Homônimos (mesmo nome,
  autores diferentes) colapsam: o script conta e imprime esses casos.
- O campo occurrenceRemarks da distribuição é JSON; se o formato mudar, as colunas de
  endemismo/domínio ficam vazias e a contagem de preenchimento impressa cai a zero.
- Ranks aceitos: ESPECIE, SUB_ESPECIE, VARIEDADE, FORMA. Outros ranks são ignorados.
"""
import csv
import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict

zpath, f_flora, f_funga, outdir = sys.argv[1:5]
csv.field_size_limit(10**9)
z = zipfile.ZipFile(zpath)

def ler(nome):
    with z.open(nome) as fh:
        return list(csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"),
                                   delimiter="\t", quoting=csv.QUOTE_NONE))

# versão do recurso, lida do EML
eml = z.read("eml.xml").decode("utf-8")
m = re.search(r'packageId="[^"]*/v?([\d.]+)"', eml)
versao = m.group(1) if m else "desconhecida"

taxon = ler("taxon.txt")
RANKS = {"ESPECIE": "", "SUB_ESPECIE": "subsp.", "VARIEDADE": "var.", "FORMA": "f."}

def canon(r):
    """Nome sem autor: 'Genero epiteto [rank infra]'."""
    if r["taxonRank"] not in RANKS or not r["specificEpithet"]:
        return None
    n = f'{r["genus"]} {r["specificEpithet"]}'
    if r["infraspecificEpithet"]:
        n += f' {RANKS[r["taxonRank"]]} {r["infraspecificEpithet"]}'.replace("  ", " ")
    return n

por_id = {r["id"]: r for r in taxon}

# --- 1) atributos por táxon: distribuição, perfil, nomes populares ---------------
dist = defaultdict(lambda: {"uf_ocorrencia": set(), "uf_nativa": set(), "uf_exotica": set(),
                            "endemismo": "", "dominios": set()})
for d in ler("distribution.txt"):
    a = dist[d["id"]]
    uf = d["locationID"].replace("BR-", "")
    if uf:
        a["uf_ocorrencia"].add(uf)   # fungos: UF vem sem establishmentMeans
        (a["uf_nativa"] if d["establishmentMeans"] == "Nativa" else
         a["uf_exotica"] if d["establishmentMeans"] == "Exótica" else set()).add(uf)
    try:
        j = json.loads(d["occurrenceRemarks"] or "{}")
    except json.JSONDecodeError:
        j = {}
    if j.get("endemism"):
        a["endemismo"] = j["endemism"]
    a["dominios"].update(j.get("phytogeographicDomain", []))
    if d["establishmentMeans"] and not uf:
        a.setdefault("origem_sem_uf", d["establishmentMeans"])

perfil = {}
for p in ler("speciesprofile.txt"):
    try:
        perfil[p["id"]] = json.loads(p["lifeForm"]) if p["lifeForm"] else {}
    except json.JSONDecodeError:
        perfil[p["id"]] = {}

vern = defaultdict(set)
for v in ler("vernacularname.txt"):
    if v["vernacularName"]:
        vern[v["id"]].add(v["vernacularName"].strip())

# --- 2) listas de ameaçadas -------------------------------------------------------
def ler_lista(f, reino, ato):
    out = []
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        out.append({"nome": r["nome_cientifico"], "categoria": r["categoria_original"],
                    "reino": reino, "ato": ato, "familia_portaria": r.get("familia", "")})
    return out
ameacadas = (ler_lista(f_flora, "Plantae", "Portaria GM/MMA 1.783/2026") +
             ler_lista(f_funga, "Fungi", "Portaria GM/MMA 1.696/2026"))

# índices de nomes
aceito_por_nome = defaultdict(list)       # nome canônico → ids aceitos
sinonimo_por_nome = defaultdict(set)      # nome canônico → ids aceitos via sinônimo
for r in taxon:
    n = canon(r)
    if not n:
        continue
    if r["taxonomicStatus"] == "NOME_ACEITO":
        aceito_por_nome[n].append(r["id"])
    elif r["taxonomicStatus"] == "SINONIMO" and r["acceptedNameUsageID"] in por_id:
        sinonimo_por_nome[n].add(r["acceptedNameUsageID"])

homonimos = {n: ids for n, ids in aceito_por_nome.items() if len(ids) > 1}
print(f"versão FFB: {versao} | nomes aceitos com homônimo (mesmo nome sem autor): {len(homonimos)}")

import difflib
todos_por_genero = defaultdict(list)    # gênero → registros (qualquer status) em nível de espécie
for r in taxon:
    if canon(r):
        todos_por_genero[r["genus"]].append(r)
generos = list(todos_por_genero)

def resolver(r):
    """Leva um registro qualquer ao(s) id(s) aceito(s); devolve (ids, diagnóstico)."""
    if r["taxonomicStatus"] == "NOME_ACEITO":
        return [r["id"]], ""
    if r["taxonomicStatus"] == "SINONIMO":
        if r["acceptedNameUsageID"] in por_id:
            return [r["acceptedNameUsageID"]], ""
        return [], "sinonimo_sem_aceito_na_ffb"
    return [], "nome_sem_status_na_ffb"

def aproximado(nome, reino):
    """Busca grafia próxima: mesmo gênero e epíteto parecido, ou gênero parecido (>=0,80) e mesmo epíteto; nome completo >=0,88."""
    g, *resto = nome.split(" ")
    cands = []
    for gg in [g] + difflib.get_close_matches(g, generos, n=3, cutoff=0.80):
        for r in todos_por_genero.get(gg, []):
            if r["kingdom"] != reino:
                continue
            s_ = difflib.SequenceMatcher(None, nome, canon(r)).ratio()
            if s_ >= 0.88:
                cands.append((s_, r))
    cands.sort(key=lambda x: -x[0])
    return cands[:1]

status = defaultdict(list)   # id aceito → [(categoria, ato, nome_portaria, via)]
cruz = []
for a in ameacadas:
    ids_ac = [i for i in aceito_por_nome.get(a["nome"], []) if por_id[i]["kingdom"] == a["reino"]]
    ids_sn = [i for i in sinonimo_por_nome.get(a["nome"], set()) if por_id[i]["kingdom"] == a["reino"]]
    if ids_ac:
        via, alvo = "nome_aceito", ids_ac
    elif ids_sn:
        via, alvo = "via_sinonimo", ids_sn
    else:
        via, alvo = "nao_encontrado", []
        # nome existe na FFB mas não resolve (sinônimo sem aceito / sem status)?
        exatos = [r for r in todos_por_genero.get(a["nome"].split(" ")[0], [])
                  if canon(r) == a["nome"] and r["kingdom"] == a["reino"]]
        if exatos:
            _, diag = resolver(exatos[0])
            via = diag or via
        else:
            ap = aproximado(a["nome"], a["reino"])
            if ap:
                sc, r = ap[0]
                ids, diag = resolver(r)
                if ids:
                    via, alvo = f"via_grafia_aproximada ({canon(r)}; {sc:.2f})", ids
                else:
                    via = f"{diag} (grafia aproximada: {canon(r)})"
    for i in alvo:
        status[i].append((a["categoria"], a["ato"], a["nome"], via))
    cruz.append({
        "reino": a["reino"], "ato": a["ato"], "nome_portaria": a["nome"],
        "familia_portaria": a["familia_portaria"], "categoria": a["categoria"],
        "ameaca_casamento": via,
        "n_alvos": len(alvo),
        "nome_aceito_ffb": "; ".join(canon(por_id[i]) for i in alvo),
        "autor_ffb": "; ".join(por_id[i]["scientificNameAuthorship"] for i in alvo),
        "familia_ffb": "; ".join(sorted({por_id[i]["family"] for i in alvo})),
        "taxonID_ffb": "; ".join(alvo),
    })

# --- 3) tabelas de nomes aceitos --------------------------------------------------
def linha(r):
    a = dist.get(r["id"], {"uf_ocorrencia": set(), "uf_nativa": set(), "uf_exotica": set(),
                           "endemismo": "", "dominios": set()})
    p = perfil.get(r["id"], {})
    hc = r["higherClassification"].split(";")
    st = status.get(r["id"], [])
    return {
        "taxonID": r["taxonID"],
        "nome_cientifico": canon(r),
        "autor": r["scientificNameAuthorship"],
        "rank": r["taxonRank"],
        "reino": r["kingdom"],
        "grupo_ffb": hc[2] if r["kingdom"] == "Fungi" and len(hc) > 2 else (hc[1] if len(hc) > 1 else ""),
        "filo": r["phylum"], "classe": r["class"], "ordem": r["order"],
        "familia": r["family"], "genero": r["genus"],
        "epiteto_especifico": r["specificEpithet"], "epiteto_infraespecifico": r["infraspecificEpithet"],
        "status_nomenclatural": r["nomenclaturalStatus"],
        "endemismo": a["endemismo"],
        "dominios_fitogeograficos": "|".join(sorted(a["dominios"])),
        "ufs_ocorrencia": "|".join(sorted(a["uf_ocorrencia"])),
        "ufs_nativa": "|".join(sorted(a["uf_nativa"])),
        "ufs_exotica": "|".join(sorted(a["uf_exotica"])),
        "forma_de_vida": "|".join(p.get("lifeForm", [])),
        "substrato_habitat": "|".join(p.get("habitat", [])),
        "tipos_vegetacao": "|".join(p.get("vegetationType", [])),
        "nomes_populares": "|".join(sorted(vern.get(r["id"], []))),
        "ameacada": "sim" if st else "nao",
        "categoria_ameaca": "|".join(sorted({s[0] for s in st})),
        "ato_ameaca": "|".join(sorted({s[1] for s in st})),
        "nome_na_portaria": "|".join(sorted({s[2] for s in st})),
        "ameaca_casamento": "|".join(sorted({s[3].split(" (")[0] for s in st})),
        "ameaca_conflito": "sim" if len({s[0] for s in st}) > 1 else "",
        "url_ffb": r["references"],
    }

aceitos = [r for r in taxon if r["taxonomicStatus"] == "NOME_ACEITO" and canon(r)]
def grava(nome, regs):
    with open(f"{outdir}/{nome}", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(regs[0].keys()))
        w.writeheader()
        w.writerows(regs)
    print(f"{nome}: {len(regs)} linhas")

flora = [linha(r) for r in aceitos if r["kingdom"] == "Plantae"]
funga = [linha(r) for r in aceitos if r["kingdom"] == "Fungi"]
grava(f"ffb_{versao}_flora_nomes_aceitos.csv", flora)
grava(f"ffb_{versao}_funga_nomes_aceitos.csv", funga)

sin = []
for r in taxon:
    if r["taxonomicStatus"] == "SINONIMO" and canon(r) and r["acceptedNameUsageID"] in por_id:
        ac = por_id[r["acceptedNameUsageID"]]
        sin.append({"reino": r["kingdom"], "sinonimo": canon(r), "autor_sinonimo": r["scientificNameAuthorship"],
                    "status_nomenclatural": r["nomenclaturalStatus"],
                    "nome_aceito": canon(ac) or ac["scientificName"], "autor_aceito": ac["scientificNameAuthorship"],
                    "taxonID_aceito": ac["taxonID"]})
grava(f"ffb_{versao}_sinonimos.csv", sin)
grava("cruzamento_ameacadas_x_ffb.csv", cruz)

# --- 4) resumo ----------------------------------------------------------------
for reino, regs in (("Plantae", flora), ("Fungi", funga)):
    esp = [x for x in regs if x["rank"] == "ESPECIE"]
    print(f"\n{reino}: {len(esp)} espécies aceitas; endemismo preenchido: "
          f"{sum(1 for x in esp if x['endemismo'])}; ameaçadas: {sum(1 for x in regs if x['ameacada']=='sim')}")
    print("  grupos:", Counter(x["grupo_ffb"] for x in esp).most_common())
    print("  endemismo:", Counter(x["endemismo"] for x in esp))
print("\ncasamento:", Counter((c["reino"], c["ameaca_casamento"]) for c in cruz))
print("conflitos:", [(x["nome_cientifico"], x["categoria_ameaca"], x["nome_na_portaria"])
                     for x in flora + funga if x["ameaca_conflito"]])
