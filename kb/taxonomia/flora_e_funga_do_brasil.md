---
titulo: Taxonomia — Flora e Funga do Brasil (lista oficial de espécies, DwC-A JBRJ)
grupo: TAXONOMIA (referência de nomes para flora e funga)
visao_geral: kb/especies_ameacadas.md
fonte: https://ipt.jbrj.gov.br/jbrj/resource?r=lista_especies_flora_brasil
versao: 393.434 (publicada em 01/12/2026; DwC-A atualizado semanalmente)
licenca: CC BY 4.0
citacao: Flora e Funga do Brasil (em constante atualização). Jardim Botânico do Rio de Janeiro. DOI 10.15468/1mtkaw
sha256_zip: c4d5ce2d72bb4522de913ef1077ab1e6b79f9e971dff63971948f580a006d2c6
arquivos:
  - scripts/processar_ffb_dwca.py
  - scripts/verificar_comparacao_flora_com_ffb.py
  - dados/ffb_393.434_funga_nomes_aceitos.csv
  - dados/ffb_393.434_sinonimos.csv
  - dados/ffb_393.434_flora_ameacadas_atributos.csv
  - dados/cruzamento_ameacadas_x_ffb.csv
  - (fora do Project, >12 MB) ffb_393.434_flora_nomes_aceitos.csv, regenerável pelo script
criado_em: 2026-12-14
---

# Flora e Funga do Brasil: referência de nomes e universo de espécies

> Documento de **referência taxonômica** usado por `kb/flora/` e `kb/funga/`. Para a fauna, falta uma referência equivalente (ver `kb/especies_ameacadas.md`, §6).

## 1. Papel no projeto

1. **Universo de espécies** de plantas e fungos do Brasil, ameaçadas ou não (decisão D3).
2. **Referência de nomes:** nome aceito, autor e sinônimos, para cruzar as portarias e buscar ocorrências.
3. **Atributos espaciais e ecológicos** que as portarias não trazem: UF, domínio fitogeográfico, endemismo, forma de vida, substrato e tipo de vegetação.

## 2. Conteúdo do arquivo (v393.434)

| Tabela DwC-A | Registros | Uso no projeto |
|---|---|---|
| `taxon` (núcleo) | 166.691 nomes, de todos os ranks e status | Nomes aceitos e sinônimos |
| `distribution` | 207.357 (táxon × UF) | UFs, nativa/exótica (só flora), endemismo e domínios (JSON) |
| `speciesprofile` | 166.691 | Forma de vida, substrato, tipo de vegetação (JSON) |
| `resourcerelationship` | 207.262 | Tipo de sinonímia (basiônimo, homotípico, heterotípico) |
| `vernacularname` | 19.043 | Nomes populares |
| `reference`, `typesandspecimen` | 100.865 / 373.085 | Não usados por enquanto |

Status taxonômico: 71.988 nomes aceitos, 90.826 sinônimos e **3.877 sem status**.

| Reino | Grupo FFB | Espécies aceitas |
|---|---|---|
| Plantae | Angiospermas | 40.940 |
| | Algas | 5.106 |
| | Briófitas | 1.729 |
| | Samambaias e licófitas | 1.598 |
| | Gimnospermas | 161 |
| | **Total Plantae** | **49.534** (+ 4.486 infraespecíficos) |
| Fungi | *stricto sensu* | 7.955 |
| | *lato sensu* (Myxomycota, Oomycota etc.) | 511 |
| | **Total Fungi** | **8.466** (+ 147 infraespecíficos) |

**As algas estão em Plantae na FFB.** As portarias da flora não listam algas; ao usar "flora", decida se as 5.106 algas entram.

## 3. Tabelas derivadas (`processar_ffb_dwca.py`)

Uma linha por táxon aceito (espécie, subespécie, variedade, forma). Colunas principais:

| Coluna | Conteúdo |
|---|---|
| `nome_cientifico`, `autor`, `rank`, `taxonID`, `url_ffb` | Identificação |
| `reino`, `grupo_ffb`, `filo` … `genero` | Classificação |
| `endemismo` | `Endemica` / `Não endemica` (só flora) |
| `dominios_fitogeograficos` | Separados por `\|` |
| `ufs_ocorrencia`, `ufs_nativa`, `ufs_exotica` | UFs; nos fungos só `ufs_ocorrencia` vem preenchida |
| `forma_de_vida`, `substrato_habitat`, `tipos_vegetacao`, `nomes_populares` | Atributos |
| `ameacada`, `categoria_ameaca`, `ato_ameaca`, `nome_na_portaria`, `ameaca_casamento`, `ameaca_conflito` | Status pelas listas nacionais vigentes de flora (1.783/2026) e funga (1.696/2026) |

**Semântica de `ameacada`:** `sim` = consta da lista oficial; `nao` = **não consta**, o que é diferente de "avaliada e não ameaçada" (ver D1 e D3).

## 4. Resultado do cruzamento com as listas de ameaçadas

| Casamento | Flora (3.730) | Funga (24) |
|---|---|---|
| Nome da portaria = nome aceito na FFB | 3.711 | 23 |
| Via sinônimo | 15 | 1 |
| Via grafia aproximada (hipótese) | 2: *Melanoxylon brauna* → *Melanoxylum brauna*; *Specklinia gomesferreirae* → *Madisonia gomesii-ferreirae* | — |
| Sinônimo sem aceito indicado na FFB | 1: *Oocephalus piranii* | — |
| Nome sem status na FFB | 1: *Ouratea grandifolia* | — |

Resultado: 3.727 táxons aceitos de plantas e 24 de fungos recebem status de ameaça. Duas consequências:

- **A portaria usa nomes que a FFB já trata como sinônimos** em 15 casos da flora, por exemplo *Albizia burkartiana* → *Pseudalbizzia*, *Chrysophyllum imperiale* → *Martiusella imperialis* e *Pouteria* → *Micropholis*/*Lucuma*.
- **Conflito:** *Barbacenia gaveensis* (CR) e *B. seubertiana* (EN) são ambas sinônimos de *Barbacenia squamata* na FFB. O nome aceito herda duas categorias e está marcado em `ameaca_conflito`. Interpretação possível: a avaliação foi feita em um conceito taxonômico mais estreito que o atual. **Não resolver automaticamente.**

### 4.1 Perfil espacial da flora ameaçada (FFB)

- **Domínios das 3.727 ameaçadas:** Mata Atlântica 2.153; **Cerrado 1.138**; Amazônia 361; Caatinga 310; Pampa 112; Pantanal 27. Uma espécie pode estar em mais de um domínio.
- **Endemismo:** 3.402 endêmicas do Brasil (91%), 301 não endêmicas, 22 sem informação.
- **Cerrado:** 13.289 espécies de plantas registradas, das quais 7.616 endêmicas do Brasil e 1.131 ameaçadas (8,5%). A FFB indica endemismo do Brasil, **não** endemismo do domínio.

## 5. Limitações conhecidas

1. **Sem status de ameaça próprio.** O status vem do cruzamento com as portarias.
2. **Sem a lista de espécies avaliadas.** A FFB dá o universo de espécies conhecidas, não o universo de espécies avaliadas pelo CNCFlora.
3. **Endemismo é nacional.** Não há endemismo por domínio. Para "endêmica do Cerrado", é preciso inferir: endêmica do Brasil + ocorrência só no Cerrado. Isso é uma regra derivada; declará-la como tal.
4. **22 homônimos** (mesmo nome sem autor, autores diferentes) entre os aceitos. O cruzamento por nome sem autor pode errar nesses casos.
5. **2.754 sinônimos sem nome aceito indicado** e **3.877 nomes sem status**.
6. **Distribuição em nível de UF e domínio**, não pontual.
7. A FFB muda toda semana. Registrar sempre a versão (aqui, 393.434) e o hash do arquivo.
