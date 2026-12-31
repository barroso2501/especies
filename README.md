# Espécies brasileiras e espécies ameaçadas

Base de conhecimento, dados e scripts para integrar informações sobre espécies
brasileiras (flora, funga e fauna), com destaque para as ameaçadas, a dados
espaciais como os do MapBiomas.

- `kb/` — base de conhecimento (comece por `kb/especies_ameacadas.md`)
- `dados/` — CSVs derivados (UTF-8 com BOM)
- `scripts/` — scripts que regeneram os CSVs a partir das fontes primárias

Análises na grade de hexágonos de 40.000 ha (cada pasta tem `scripts/` e dados):

| Pasta | Conteúdo |
|---|---|
| `dados/biomas_2025/` | biomas, domínios e regiões do IBGE por hexágono, e a grade (na KB e nos scripts: `biomas_2025/dados/` e `biomas_2025/grade_regenerada/`) |
| `colecao11/` | uso e cobertura (MapBiomas Coleção 11), relevo, clima, solo e modelo de riqueza |
| `degradacao/` | fogo e vegetação secundária (D11) |
| `d10_base6/` | esforço, completude e hexágonos padronizáveis com a base válida, _6 (D10, D12) |
| `vazios/` | vazios de conhecimento e as oito classes de coleta e perda (D13, D14); a versão anterior está em `historico_perda_relativa/` |
| `familias_especies/` | resumo por família e espécie, sem localização |
| `atlas_prototipo/` | protótipo navegável do Atlas das Paisagens, versão congelada 0.1.0, sem as pranchas da Flora Brasiliensis (`CONGELADO.md`) |
| `documentacao_bases/` | síntese e conferência das duas bases |
| `ifn/`, `representatividade/` | testes com a base _5: **histórico**. Os resultados válidos estão em `d10_base6/` |

O que ficou de fora, com o motivo e o sha256: `ARQUIVOS_FORA_DO_REPOSITORIO.md`.

**Arquivos defasados, mantidos como histórico:** em `dados/ocorrencias/specieslink/`, `teste_sinbiota_sp_vizinhos.csv` e `ocorrencias_flora_integrada_efeito_specieslink.json` são anteriores às correções de 24/12/2026 (valores corretos em `kb/ocorrencias/specieslink_api.md`, §9.7 e §9.8). Em `dados/biomas_2025/`, `biomas2025_flora_resumo_biomas.csv` é da base _5 (o válido está em `d10_base6/biomas/`).

## Licenças

| Pasta | Licença | Arquivo |
|---|---|---|
| `scripts/` | MIT | `LICENSE` |
| `dados/`, `kb/` | CC BY 4.0 | `LICENSE-DATA` |
| código das demais pastas | MIT | `LICENSE` |
| tabelas e figuras das demais pastas | **a definir**; até lá valem os termos das fontes abaixo | — |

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

**Ocorrências (só resultados agregados)**
- GBIF.org (2026) GBIF Occurrence Download https://doi.org/10.15468/dl.4qrtve.
  Registros sob CC0, CC BY e CC BY-NC.
- speciesLink (CRIA), https://specieslink.net. Dados textuais sob CC BY 4.0.
- Inventário Florestal Nacional, Serviço Florestal Brasileiro. CC BY.

**Ambiente**
- Projeto MapBiomas – Coleção 11 da Série Anual de Mapas de Cobertura e Uso da
  Terra do Brasil, e módulo de degradação 2.1. O site informa CC BY-SA.
- MERIT DEM (Yamazaki et al. 2017, doi:10.1002/2017GL072874). CC BY-NC 4.0 ou
  ODbL 1.0. Usado em altitude e declividade.
- TerraClimate e SoilGrids (ISRIC), pelo Google Earth Engine.
- IBGE: biomas, domínios e regiões naturais (2025), em parte via geobr;
  geomorfologia e macrocompartimentos de relevo (2026), no Atlas.
- Só no Atlas: Copernicus GLO-30 (relevo desenhado), CECAV e CANIE (carste,
  ferro e cavidades, em totais) e WDPA (áreas protegidas).

## Como citar este repositório

Barroso Ramos Neto, M. (2026). *Espécies brasileiras e espécies ameaçadas:
base de conhecimento, dados e scripts*. https://github.com/barroso2501/especies

## Reprodutibilidade

**Nível: intermediário.** Há scripts reexecutáveis, sementes fixas nos testes por
sorteio e, na maioria das pastas, arquivos `proveniencia*.json` com hashes das
entradas e versões das bibliotecas.

- **Listas oficiais e FFB:** os CSVs podem ser regenerados pelos scripts a partir
  dos PDFs das portarias e do DwC-A da Flora e Funga do Brasil (hashes nos
  cabeçalhos dos documentos da KB). Exceção: a lista da funga é uma transcrição.
  Ambiente: Python 3.13; poppler-utils 24.02 (pdftotext); pdfplumber 0.11.10.
- **Tabelas por hexágono:** não se refazem só com este repositório. Dependem da
  base de ocorrências, que está fora, e de rodadas no Google Earth Engine.
- **Caminhos:** os scripts que pedem a pasta do projeto esperam `biomas_2025/`
  na raiz; aqui o conteúdo de `biomas_2025/dados/` está em `dados/biomas_2025/`.

**Falta:** um ambiente único fixado (hoje as versões variam entre pastas), o
identificador das tarefas do Earth Engine e o bruto do speciesLink arquivado.
