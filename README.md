# Espécies Ameaçadas — pacote completo (14/12/2026)

- `kb/` — base de conhecimento (comece por `kb/especies_ameacadas.md`)
- `dados/` — CSVs derivados (UTF-8 com BOM)
- `scripts/` — scripts que regeneram os CSVs a partir dos PDFs das portarias e do DwC-A da Flora e Funga do Brasil

Fontes primárias (não incluídas): PDFs das Portarias MMA 148/2022, 1.667/2026, 1.704/2026, 1.783/2026, 1.666/2026
e o DwC-A da Flora e Funga do Brasil v393.434 (hashes nos cabeçalhos dos documentos da KB).
Exceção: a lista da funga (Portaria 1.696/2026) é transcrição de fontes secundárias, sem script.

Ambiente usado: Python 3.13; poppler-utils 24.02 (pdftotext); pdfplumber 0.11.10 (só para as listas de fauna 2026).
