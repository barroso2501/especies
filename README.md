# Espécies brasileiras e espécies ameaçadas

Base de conhecimento, dados e scripts para integrar informações sobre espécies
brasileiras (flora, funga e fauna), com destaque para as ameaçadas, a dados
espaciais como os do MapBiomas.

- `kb/` — base de conhecimento (comece por `kb/especies_ameacadas.md`)
- `dados/` — CSVs derivados (UTF-8 com BOM)
- `scripts/` — scripts que regeneram os CSVs a partir das fontes primárias

## Licenças

| Pasta | Licença | Arquivo |
|---|---|---|
| `scripts/` | MIT | `LICENSE` |
| `dados/`, `kb/` | CC BY 4.0 | `LICENSE-DATA` |

## Fontes

**Listas nacionais oficiais de espécies ameaçadas (MMA)**
- Flora: Portaria GM/MMA nº 1.783/2026 (DOU 28/10/2026).
- Funga: Portaria GM/MMA nº 1.696/2026 (DOU 01/06/2026). *Lista transcrita de
  reproduções do DOU; não conferida no PDF certificado.*
- Fauna: Portaria MMA nº 1.704/2026 (DOU 17/06/2026) e Portaria GM/MMA nº
  1.667/2026 (DOU 28/04/2026); regras de uso da lista aquática: Portaria GM/MMA
  nº 1.666/2026.
- Lista anterior (histórico): Portaria MMA nº 148/2022 (DOU 08/06/2022).

**Taxonomia de flora e funga**
- Flora e Funga do Brasil (em constante atualização). Jardim Botânico do Rio de
  Janeiro. DOI 10.15468/1mtkaw. DwC-A versão 393.434. Licença CC BY 4.0.

## Como citar este repositório

Barroso Ramos Neto, M. (2026). *Espécies brasileiras e espécies ameaçadas:
base de conhecimento, dados e scripts*. https://github.com/barroso2501/especies

## Reprodutibilidade

Os CSVs podem ser regenerados pelos scripts a partir dos PDFs das portarias e
do DwC-A da Flora e Funga do Brasil (hashes nos cabeçalhos dos documentos da
KB). Exceção: a lista da funga é uma transcrição.

Ambiente: Python 3.13; poppler-utils 24.02 (pdftotext); pdfplumber 0.11.10.
