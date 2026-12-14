"""
Extrai o Anexo da Portaria GM/MMA nº 1.783/2026 (Lista Nacional Oficial das
Espécies da Flora Ameaçadas de Extinção) do PDF do DOU para um CSV.

Uso:
    python extrair_lista_flora.py <portaria.pdf> <saida.csv>

Requer: poppler-utils (pdftotext) no PATH; Python >= 3.8 (só biblioteca padrão).

O que pode quebrar e como perceber:
- Se o layout do PDF mudar (outra edição/versão certificada), linhas podem não
  casar com a expressão regular. O script compara o total extraído com o maior
  "Nº" encontrado e com a sequência 1..N; qualquer furo é impresso como ERRO.
- Nomes com caracteres fora do padrão (ex.: hífen, "var.", "subsp.") são
  tratados; um nome com autor ou outra anotação inesperada apareceria como
  epíteto estranho — conferir a coluna `rank_infra` e linhas com >4 palavras.
"""
import csv
import hashlib
import re
import subprocess
import sys

pdf, out = sys.argv[1], sys.argv[2]

# 1) Texto do PDF preservando layout de colunas
txt = subprocess.run(["pdftotext", "-layout", pdf, "-"],
                     capture_output=True, text=True, check=True).stdout

# 2) Linha da tabela: Nº, asterisco opcional (espécie nova), família, nome, categoria
#    Categoria pode ser "CR (PE)" = Criticamente em Perigo (Possivelmente Extinta)
pat = re.compile(
    r"^\s*(\d{1,4})\s+(\*?)\s*([A-Z][a-z]+aceae)\s+(.+?)\s+(CR \(PE\)|CR|EN|VU|EW|EX|RE)\s*$"
)

rows = []
for line in txt.splitlines():
    m = pat.match(line)
    if not m:
        continue
    n, star, fam, nome, cat = m.groups()
    nome = re.sub(r"\s+", " ", nome.strip())
    partes = nome.split(" ")
    genero, epiteto = partes[0], partes[1] if len(partes) > 1 else ""
    rank_infra, nome_infra = "", ""
    if len(partes) >= 4 and partes[2] in ("subsp.", "var.", "f."):
        rank_infra, nome_infra = partes[2], partes[3]
    rows.append({
        "n_portaria": int(n),
        "familia": fam,
        "nome_cientifico": nome,
        "genero": genero,
        "epiteto_especifico": epiteto,
        "rank_infraespecifico": rank_infra,
        "epiteto_infraespecifico": nome_infra,
        "nivel_taxon": "infraespecifico" if rank_infra else "especie",
        "categoria": "CR" if cat == "CR (PE)" else cat,
        "possivelmente_extinta": "sim" if cat == "CR (PE)" else "nao",
        "categoria_original": cat,
        "nova_em_relacao_148_2022": "sim" if star else "nao",
        "fonte": "Portaria GM/MMA 1.783/2026 (DOU 28/10/2026, ed. 204, s.1, p.55)",
    })

# 3) Validações: sequência completa, sem duplicatas de número ou nome
nums = [r["n_portaria"] for r in rows]
faltando = sorted(set(range(1, max(nums) + 1)) - set(nums))
dup_n = len(nums) - len(set(nums))
nomes = [r["nome_cientifico"] for r in rows]
dup_nome = sorted({x for x in nomes if nomes.count(x) > 1})
if faltando:
    print("ERRO: números ausentes:", faltando)
if dup_n:
    print("ERRO: números duplicados:", dup_n)
if dup_nome:
    print("AVISO: nomes repetidos:", dup_nome)

# 4) Escrita (UTF-8 com BOM para abrir direto no Excel)
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# 5) Proveniência: hash do PDF de origem
sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
print(f"registros: {len(rows)} | max Nº: {max(nums)} | sha256 PDF: {sha}")
