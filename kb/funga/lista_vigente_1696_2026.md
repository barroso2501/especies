---
titulo: Funga — espécies de fungos do Brasil e Lista Nacional Oficial da Funga Ameaçada (Portaria GM/MMA nº 1.696/2026)
grupo: FUNGA
visao_geral: kb/especies_ameacadas.md
fontes:
  - Portaria GM/MMA nº 1.696/2026 (DOU 01/06/2026, ed. 101, s.1, p.59), primeira lista oficial de fungos ameaçados
  - Flora e Funga do Brasil, DwC-A v393.434 (JBRJ, 01/12/2026), universo de espécies (ver kb/taxonomia/flora_e_funga_do_brasil.md)
arquivos:
  - dados/lista_funga_ameacada_portaria_1696_2026.csv
  - dados/ffb_393.434_funga_nomes_aceitos.csv
  - dados/cruzamento_ameacadas_x_ffb.csv
  - scripts/processar_ffb_dwca.py
criado_em: 2026-12-14
status: lista de ameaçadas transcrita de fontes secundárias (2 concordantes), NÃO conferida no PDF certificado do DOU; universo de espécies extraído da FFB
---

# Funga: espécies e lista de ameaçadas

> Documento do grupo **Funga**. O quadro normativo geral, as decisões e as regras comuns estão em `kb/especies_ameacadas.md`. A flora está em `kb/flora/` e a fauna em `kb/fauna/`.

## 1. Universo: fungos registrados para o Brasil (Flora e Funga do Brasil)

Fonte: componente "Fungos" da Flora e Funga do Brasil, DwC-A v393.434. Arquivo: `ffb_393.434_funga_nomes_aceitos.csv` (8.613 táxons aceitos, sendo 8.466 espécies e 147 infraespecíficos).

| Recorte | Espécies aceitas |
|---|---|
| Fungos *stricto sensu* | 7.955 |
| Organismos tratados como fungos *lato sensu* (Myxomycota 301, Oomycota 197, outros 22) | 511 |
| **Total** | **8.466** |

Filos com mais espécies: Ascomycota (3.809), Basidiomycota (3.358), Myxomycota (301), Oomycota (197) e Glomeromycota (176). Classes com mais espécies: Agaricomycetes (2.501), Dothideomycetes (1.389), Sordariomycetes (937), Pucciniomycetes (785) e Lecanoromycetes (680, em grande parte liquens).

**Atenção, *lato sensu*:** Myxomycota (bolores limosos) e Oomycota não são fungos verdadeiros pela filogenia atual. A FFB os mantém no componente "Fungos" por tradição de estudo. Para contagens de "fungos", decida explicitamente se eles entram; a coluna `grupo_ffb` permite separar.

### 1.1 Atributos disponíveis e lacunas (diferentes da flora)

| Atributo | Preenchimento nos fungos | Observação |
|---|---|---|
| UF de ocorrência | 7.587 de 8.466 espécies | Coluna `ufs_ocorrencia`. **Sem** indicação nativa/exótica (na flora essa indicação existe) |
| Domínio fitogeográfico | 4.957 espécies | Mata Atlântica 3.410; Amazônia 1.238; Caatinga 1.099; **Cerrado 817**; Pampa 149; Pantanal 61 |
| Endemismo | **0** | A FFB não informa endemismo para fungos |
| Forma de vida / modo nutricional | 4.502 espécies | Sapróbio 2.535; parasita 1.153; desconhecida 694; liquenizado 170; micorrízico 33 |
| Nomes populares | 84 espécies | — |

A concentração de registros na Mata Atlântica provavelmente reflete **onde há micólogos e coletas**, e não só a distribuição real. Esse viés de esforço amostral é bem conhecido em micologia, mas aqui é uma inferência, não foi medido. O número de fungos registrados no Cerrado (817) é baixo e deve ser lido como lacuna de conhecimento, não como pobreza de espécies.

## 2. Lista oficial de fungos ameaçados (Portaria GM/MMA nº 1.696/2026)

| Item | Valor |
|---|---|
| Ato | Portaria GM/MMA nº 1.696, de 28/05/2026 |
| Publicação | DOU 01/06/2026, ed. 101, seção 1, p. 59; vigência na publicação |
| Natureza | **Primeira** lista nacional oficial de fungos ameaçados |
| Base | Portaria MMA nº 43/2014 (arts. 6º e 7º); Processo 02000.015662/2025-76; recomendação da CONABIO (Resolução nº 11/2025, Anexo III, "funga") |
| Proteção (art. 2º) | EW, CR, EN e VU: proteção integral (proibidos coleta, corte, transporte, armazenamento, manejo, beneficiamento e comércio). Exceções: cultivo licenciado; produtos derivados obtidos com técnica que não ameace a espécie; pesquisa e conservação com autorização do ICMBio; inventários de licenciamento com autorização do órgão licenciador |
| Critérios (art. 3º) | Divulgados nos sites do MMA e do CNCFlora/JBRJ |
| Atualização (art. 4º) | Pode ser pontual, à medida que surgirem novos dados |

**Conteúdo:** 24 espécies, todas Basidiomycota: 21 VU e 3 EN (*Tylopilus dunensis*, *Lactifluus marielleae*, *Sclerogaster araripensis*). Não há CR, EW nem marcação PE.

**Proveniência:** a tabela foi transcrita de dois sites que reproduzem o DOU (atlaspublico.com.br e diariolink.com.br). As duas fontes concordam linha a linha, mas o PDF certificado não pôde ser consultado (in.gov.br inacessível para a ferramenta). **[VERIFICAR com o PDF oficial.]**

### 2.1 Cruzamento com a FFB

- 23 nomes casam diretamente com nomes aceitos na FFB.
- 1 casa via sinônimo: ***Laetiporus squalidus*** (nome na portaria) é sinônimo de ***Atlantiporus squalidus*** na FFB. O status VU foi atribuído ao nome aceito; a portaria usa o nome antigo.

### 2.2 Perfil das 24 espécies ameaçadas (dados da FFB)

- **Domínio:** 20 só na Mata Atlântica; *Amauroderma renidens* na Mata Atlântica e no Pantanal; *Meruliopsis cystidiata* na Amazônia e na Mata Atlântica; *Marasmius horridulus* só na Amazônia; *Sclerogaster araripensis* só na Caatinga (CE). **Nenhuma no Cerrado.**
- **UFs:** forte concentração no Sul, sobretudo SC (18 das 24, número que bate com o divulgado na imprensa), PR, RS e SP.
- **Modo de vida:** predominam sapróbios; 5 micorrízicas (*Amanita viscidolutea*, *Austroboletus festivus*, *Coltricia permollis*, *Tylopilus dunensis*, *Lactifluus marielleae*).

Leitura crítica: 24 espécies ameaçadas em cerca de 8.000 conhecidas não indicam que os fungos estejam pouco ameaçados. Indicam que **quase nenhum fungo foi avaliado**. A concentração em SC coincide com a atuação de grupos de pesquisa locais, como a UFSC. A lista diz mais sobre onde houve avaliação do que sobre onde está o risco. Essa interpretação é plausível, mas não foi verificada nos critérios publicados.

## 3. Implicações para o projeto

1. Para fungos, `ameacada = nao` significa "não consta da lista oficial", e na prática quase sempre "**não avaliada**". Não use como grupo de comparação de espécies não ameaçadas.
2. Para cruzar com o MapBiomas, só há atributo espacial em nível de UF e domínio. Ocorrências pontuais terão de vir de coleções (speciesLink tem herbários com fungários; ver `kb/ocorrencias/specieslink_api.md`).
3. Use o nome aceito na FFB (*Atlantiporus squalidus*) e mantenha o nome da portaria em coluna própria.

## 4. Pendências (funga)

- [ ] Conferir a lista de 24 espécies no PDF certificado do DOU de 01/06/2026.
- [ ] Obter os critérios e as fichas de avaliação no CNCFlora (art. 3º), inclusive as espécies avaliadas e **não** consideradas ameaçadas, se publicadas.
- [ ] Decidir se Myxomycota e Oomycota entram nas contagens de "fungos".
