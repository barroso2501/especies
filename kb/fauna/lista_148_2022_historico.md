---
titulo: Fauna — listas da fauna ameaçada e extinta da Portaria MMA nº 148/2022 (Anexos 2 e 3) — HISTÓRICO
grupo: FAUNA
visao_geral: kb/especies_ameacadas.md
projeto: Espécies Ameaçadas (integração ocorrências × MapBiomas)
fonte: DOU 08/06/2022, ed. 108, seção 1, p. 74 (PDF fornecido por Mario; cópia impressa do site in.gov.br)
sha256_pdf: 90ec98161ad6f54fb41fe672e0db8364f6c9974e13d7042ba0a924868d53f0b3
arquivos:
  - dados/lista_fauna_portaria_148_2022.csv
  - scripts/extrair_portaria_148_2022.py
criado_em: 2026-12-14
status: HISTÓRICO — substituída pela 1.704/2026 (fauna) e 1.667/2026 (aquáticos); ver kb/fauna/listas_vigentes_2026.md
---

# Fauna: Portaria 148/2022 (histórico)

> Documento do grupo **Fauna**, só para análises históricas. A 148/2022 também continha a lista da flora (Anexo 1), tratada em `kb/flora/comparacao_148_2022_vs_1783_2026.md`.

## 1. O que a 148/2022 alterou (texto do ato)

| Artigo | Portaria alterada | Lista |
|---|---|---|
| Art. 1º | 443/2014 | Flora ameaçada (Anexo 1) |
| Art. 2º | 444/2014 | Fauna ameaçada (Anexo I) e fauna extinta (Anexo II), exceto peixes e invertebrados aquáticos |
| Art. 3º | 445/2014 | Peixes e invertebrados aquáticos ameaçados (Anexo I) e extintos (Anexo II, que ficou **vazio**) |

## 2. Situação: **substituída** (resolvido em 14/12/2026)

As listas da fauna desta portaria foram substituídas antes da revogação da 148 pela 1.783/2026 (28/10/2026):
- Anexos I e II da 444/2014: nova redação dada pela **Portaria MMA 1.704/2026** (DOU 17/06/2026).
- Peixes e invertebrados aquáticos: **Portaria GM/MMA 1.667/2026** (DOU 28/04/2026), que revoga a 445/2014.

A hipótese registrada antes, de que a revogação da 148 deixaria a fauna sem lista atualizada, **não se confirmou**. Este arquivo vale só para análises históricas. Quadro completo e comparação em `kb/fauna/listas_vigentes_2026.md`.

## 3. Conteúdo extraído

Arquivo `lista_fauna_portaria_148_2022.csv`: 1.258 registros, separados pela coluna `lista`.

| `lista` | Grupo | n |
|---|---|---|
| `fauna_ameacada_444` | Invertebrados terrestres | 275 |
| | Anfíbios | 59 |
| | Répteis | 71 |
| | Aves | 257 |
| | Mamíferos | 102 |
| `fauna_extinta_444` | Anfíbios 2, aves 6, mamíferos 1 | 9 |
| `aquaticos_ameacados_445` | Invertebrados aquáticos | 97 |
| | Peixes | 388 |

Categorias: VU 465, EN 425, CR 322, CR (PEX) 36, EW 1 (*Pauxi mitu*), EX 6, RE 3.

Notas:

- Trinômios zoológicos (subespécies, ex.: *Alouatta guariba clamitans*) aparecem com `rank_infraespecifico = "ssp. (trinômio)"`.
- A coluna `grupo` vem dos cabeçalhos do DOU (INVERTEBRADOS TERRESTRES, ANFÍBIOS etc.).
- Mamíferos aquáticos (cetáceos, sirênios) estão no Anexo I da **444**, não da 445.
- Os códigos `PEX`, `EW`, `EX` e `RE` do filtro `redlist` do speciesLink correspondem a esta lista combinada. É mais um indício de que o speciesLink usa a 148/2022.
