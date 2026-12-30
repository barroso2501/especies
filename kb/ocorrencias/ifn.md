---
titulo: Ocorrências — Inventário Florestal Nacional (IFN/SFB), coletas botânicas
grupo: OCORRÊNCIAS (flora)
visao_geral: kb/especies_ameacadas.md
fonte_principal: https://dados.florestal.gov.br/dataset/coletas-botanicas-ifn_disp-mai2024
arquivos: especies_por_uf_ifn_brasil_21_05_2024.csv (38 MB, separador ;); metadados_especies_uf_ifn_mai_2024.pdf
consultado_em: 2026-12-20
status: avaliação inicial; ainda não integrado ao pipeline
---

# Inventário Florestal Nacional: coletas botânicas

## 1. O que é

- Coletas botânicas (exsicatas férteis e inférteis) do IFN, do Serviço Florestal Brasileiro, em Darwin Core com adaptações. Licença CC-BY.
- Segundo os metadados: dados de campo de 2014 a 2023, consulta ao banco em 04/03/2024, disponibilização em 21/05/2024.
- O SFB indica que boa parte do material depositado em herbários pode ser recuperada no speciesLink e no JABOT, filtrando por "Inventário Florestal Nacional".

## 2. Campos relevantes

| Campo | Conteúdo |
|---|---|
| `identifier` | unidade amostral: UF + número do conglomerado |
| `decimalLatitude`, `decimalLongitude` | ponto central do conglomerado, com vírgula decimal |
| `coordinatePrecision` | 100. As coletas vêm de um raio de 100 m em torno do centro |
| `isReferencedBy` | formulário de origem: F6 (medições nas subunidades), F7 (bambus), F8 (regeneração natural), F9 (herbáceas); F12 aparece nos dados e não está nos metadados |
| `fieldName` | nome de campo usado para separar morfotipos, não nome popular |
| `recordedBy`, `recordNumber`, `eventDate` | coletor, número e data no formato dd/mm/aaaa |
| `family` … `scientificName`, `taxonRank` | taxonomia já pela Flora e Funga do Brasil 2024 |
| — | **não há campo de ano**, só `eventDate` |

## 3. Perfil (avaliado em 20/12/2026)

| Item | Valor |
|---|---|
| Registros | 124.238 |
| Conglomerados | 8.622, em 27 UFs |
| Sem coordenada | 174 |
| Nomes distintos | 8.410 |
| Identificação | espécie 90.677; variedade 376; subespécie 265; gênero 13.894; família 7.705; indeterminado 11.321. Cerca de 73% chegam a espécie |
| Formulário | F6 69.242; F8 38.959; F9 12.635; F12 2.930; F7 134; vazio 338 |
| Anos | quase tudo de 2013 a 2023 (pico em 2018: 51.920); 9.753 sem data |
| Bioma (campo do IFN) | Cerrado 3.287 conglomerados; Amazônia 2.175; Mata Atlântica 1.424; Caatinga 1.428; Pampa 287. **O Pantanal não aparece** |
| Distância ao conglomerado vizinho | mediana de 19,3 km (p10 9,7; p90 19,9), coerente com a malha sistemática de cerca de 20 km |
| Hexágonos da grade de 40 mil ha | 7.279 |

**A cobertura por UF é desigual:** BA 872 conglomerados, MT 803, GO 706, mas MG 75, SP 164 e SC 41. MG e SC são estados grandes ou bem florestados. Hipótese, não verificada: inventários estaduais próprios, como o IFFSC em Santa Catarina, ou dados ainda não liberados. Isso precisa ser verificado antes de tratar o IFN como amostra nacional uniforme.

**Arquivo nacional × arquivos por UF (20/12/2026):** o arquivo do AC (`especies_por_uf_ifn_ac_21_05_2024.csv`) é idêntico ao recorte AC do arquivo nacional. São as mesmas colunas e os mesmos 3.426 registros em 186 conglomerados, sem nenhuma linha diferente. O arquivo de AL (`especies_por_uf_ifn_al_17_06_2024.csv`), com data posterior no portal, também é idêntico ao recorte do nacional: 468 registros em 54 conglomerados. Conclusão: o arquivo nacional de 21/05/2024 basta. O arquivo de AL tem 938 linhas de texto para 468 registros porque o campo `region` traz uma quebra de linha dentro das aspas, o que exige um leitor de CSV que respeite aspas.

## 4. Relação com o GBIF (download 10.15468/dl.4qrtve)

- Não existe dataset do IFN no GBIF.
- Casando coletor (primeira palavra) + número + ano, **18,4%** dos 114.482 registros do IFN com essa chave aparecem no GBIF (21.094), via herbários: UB, CEN, ALCB, UFMT e outros. É um limite inferior, porque grafias diferentes do coletor escapam ao casamento.
- **Complementaridade espacial:** dos 7.279 hexágonos com IFN, 500 não têm nenhum evento de flora nativa no GBIF e 2.731 têm de 1 a 19 eventos, insuficientes para estimar a cobertura. São 3.231 hexágonos em que o IFN é a principal ou a única fonte.

## 5. Avaliação para o projeto

**A favor**
- Amostragem **sistemática**, numa malha de cerca de 20 km, e não oportunista. É a única fonte até aqui que não segue estradas, cidades e herbários.
- Coordenada do centro do conglomerado, com raio de 100 m: precisa para a grade de 40 mil ha.
- Toda a amostragem é da era GPS (D6), com taxonomia já pela FFB.

**Cuidados**
1. **Não é a lista completa do conglomerado (evidência nos dados, 20/12/2026).**
   - Nos 3.287 conglomerados do Cerrado, a mediana é de **6 espécies** por conglomerado (média de 11,2), muito abaixo da riqueza lenhosa típica de uma área de cerrado.
   - Espécies muito comuns aparecem em poucos conglomerados: *Qualea grandiflora* 5,5%, *Qualea parviflora* 6,3%, *Caryocar brasiliense* 3,5%, *Curatella americana* 4,4%. *Qualea grandiflora* está entre as espécies lenhosas mais amplamente distribuídas do bioma (conhecimento de literatura; não conferido nesta sessão).
   - Uma parte dos conglomerados deve cair em área convertida, sem vegetação nativa. Isso explica uma parcela da baixa riqueza, mas dificilmente a mediana de 6. A fração em área convertida pode ser medida com o MapBiomas.
   - **Mecanismo não confirmado.** Um texto externo (20/12/2026, sem fonte primária) afirma que o protocolo exige uma exsicata por morfoespécie e que a omissão vem da execução em campo. A minha hipótese anterior era coleta apenas do que não se identifica em campo. Nenhuma das duas foi verificada no manual, que não foi localizado: o link dos metadados redireciona para a página geral do SNIF.
   - Para o uso no projeto, o mecanismo importa pouco. Em qualquer dos casos, os dados são **presença confirmada por voucher**, sem ausências confiáveis e sem lista completa.
2. **27% abaixo de espécie**, efeito do material infértil.
3. **Viés de forma de vida:** o desenho privilegia o componente lenhoso (F6, F8), com herbáceas (F9) e bambus (F7) em menor proporção.
4. **Cobertura desigual entre UFs** (§3), e o Pantanal ausente.
5. Um registro por indivíduo coletado: vários registros da mesma espécie no mesmo conglomerado. A unidade de evento precisa ser conglomerado + espécie.

## 5.1 Microdados por indivíduo (amostra de AC, AL e DF, avaliada em 20/12/2026)

Arquivos recebidos de Mario: `dap_5_ac.csv`, `dap_5_al.csv`, `herbaceas_ac.csv`, `herbaceas_al.csv`, `bambu_df.csv`. A fonte exata dentro do portal do SFB ainda precisa ser registrada.

**`dap_5_<uf>` (árvores, F6).** Uma linha por fuste, com UA (conglomerado), subunidade, subparcela, número da árvore (`Narv`), `Especie_campo`, DAP, alturas, qualidade e `MB` (material botânico coletado: S/N).

| | AC | AL |
|---|---|---|
| Linhas | 3.978 | 1.057 |
| Conglomerados | 177 | 50 |
| Nomes de campo distintos | 707 | 136 |
| Com exsicata (`MB` = S) | 364 (9%) | 79 (7%) |
| Mediana de nomes de campo por conglomerado | 14 | 4 |
| Mediana de espécies por conglomerado no arquivo de coletas | 7 | 2 |

- `Especie_campo` é **sempre nome vernacular** ou morfotipo ("taboca", "canela de velho", "ni 04", "morta"). Nenhum binômio.
- **Há ligação com as coletas:** `locality` = `UA-subunidade_subparcela` e `fieldNumber` = `Narv`. Ligaram-se 346 coletas F6 no AC e 49 no AL, com o `fieldName` da coleta igual ao `Especie_campo`.
- Só parte das coletas F6 se liga: 346 de 2.323 no AC. Hipótese, não verificada: o arquivo `dap_5` cobre só a classe menor de diâmetro (a subparcela 10 aparece muito), e existe outro arquivo para as árvores maiores.
- **O que isso permite:** dentro do mesmo conglomerado, levar a identificação de herbário de um indivíduo coletado para os outros indivíduos com o mesmo nome de campo. Isso amplia a lista de espécies por conglomerado. Os riscos são nome vernacular ambíguo e mais de uma espécie sob o mesmo nome. Fazer só dentro do conglomerado, nunca entre conglomerados, e marcar o registro como "identificação propagada".

**`herbaceas_<uf>` (F9).** Presença por subparcela e classe de abundância. Os nomes são vernaculares ou descrições do substrato ("braquiária", "grama", "capim", "serrapilheira", "plântula"); binômios são 0% no AC e 5% no AL. **Pouco valor para flora.** Pode servir como indicador de pastagem (braquiária) no ponto.

**`bambu_df` (F7).** Touceiras e colmos, com nome de campo ("taquarinha", "bambu") ou científico (*Bambusa vulgaris*, exótica). Pouco volume.

## 5.2 Cobertura dos microdados por UF (20/12/2026)

Arquivos: `dadosabertos_snif_dap_10_por_uf_2024_sfb_29052025.zip` (DAP ≥ 10, 26 arquivos sem extensão, CSV com vírgula, UTF-8 com BOM) e `dap_5.zip` (23 arquivos `dap_5_<uf>.csv`), somados ao `dap_5` do AC e do AL recebidos antes. Os dois tipos têm as mesmas colunas.

- **Faltam:** DAP ≥ 10 de **SE** e DAP 5 de **PE**. Nenhum dos dois está disponível para download no portal (verificado por Mario em 20/12/2026). O DAP 5 de MG chegou depois, em arquivo separado.
- Total: 808.631 fustes no DAP ≥ 10 e 191.699 no DAP 5.
- **Consequência:** em SE só há árvores finas (DAP 5) e em PE só árvores grossas (DAP ≥ 10). As listas por conglomerado desses dois estados não são comparáveis com as dos outros: SE perde todas as árvores grossas, PE as finas. Marcar ou excluir os dois em métricas de riqueza.
- Conglomerados por UF são da mesma ordem nas três bases (coletas, DAP ≥ 10, DAP 5). MG tem poucos conglomerados também no DAP ≥ 10 (63), e SC tem 41. A cobertura baixa desses estados está no IFN como um todo, não só no arquivo de coletas.

| UF | Conglomerados nas coletas | Fustes DAP ≥ 10 | Conglomerados DAP ≥ 10 | Fustes DAP 5 | Conglomerados DAP 5 |
|---|---|---|---|---|---|
| AC | 186 | 30.337 | 191 | 3.978 | 177 |
| AL | 54 | 4.097 | 66 | 1.057 | 50 |
| AM | 375 | 80.545 | 389 | 7.627 | 383 |
| AP | 181 | 32.071 | 175 | 2.396 | 154 |
| BA | 872 | 48.011 | 935 | 21.301 | 824 |
| CE | 360 | 24.820 | 403 | 9.418 | 388 |
| DF | 68 | 2.500 | 51 | 560 | 42 |
| ES | 99 | 8.522 | 86 | 1.108 | 64 |
| GO | 706 | 51.142 | 672 | 20.177 | 550 |
| MA | 636 | 43.250 | 652 | 12.812 | 563 |
| MG | 75 | 3.890 | 63 | 2.177 | 48 |
| MS | 489 | 35.755 | 373 | 11.377 | 274 |
| MT | 803 | 80.711 | 705 | 21.356 | 623 |
| PA | 476 | 50.783 | 511 | 7.410 | 400 |
| PB | 94 | 6.042 | 133 | 1.921 | 112 |
| PE | 220 | 9.358 | 226 | — | — |
| PI | 360 | 27.719 | 373 | 10.896 | 364 |
| PR | 411 | 58.337 | 424 | 7.239 | 359 |
| RJ | 271 | 32.163 | 223 | 16.011 | 195 |
| RN | 101 | 3.497 | 110 | 1.409 | 101 |
| RO | 264 | 31.133 | 286 | 3.629 | 207 |
| RR | 202 | 39.411 | 207 | 4.996 | 205 |
| RS | 448 | 44.442 | 379 | 7.224 | 319 |
| SC | 41 | 8.215 | 41 | 525 | 35 |
| SE | 155 | — | — | 1.226 | 81 |
| SP | 164 | 11.838 | 129 | 3.729 | 108 |
| TO | 513 | 40.042 | 541 | 10.140 | 478 |

## 5.3 Visualização (20/12/2026)

Script: `scripts/mapa_ifn.py`. Mapa: `mapa_ifn.png`. Tabela por hexágono: `mapa_ifn_por_hex.parquet`.

- **Esforço:** 1.000.330 fustes (DAP ≥ 10 + DAP 5) em 8.506 conglomerados e 7.263 hexágonos. 7,5% dos fustes têm exsicata.
- **Complementaridade com o GBIF** (eventos de flora nativa do cenário padrão), em número de hexágonos com IFN:

| Situação | Hexágonos |
|---|---|
| IFN é a única fonte | 521 |
| IFN é a principal (GBIF com menos de 20 eventos) | 2.705 |
| GBIF com 20 eventos ou mais | 4.037 |

- **Leitura:** o IFN preenche sobretudo o interior do Cerrado (TO, oeste da BA, norte de GO), o arco de MT e RO e o MA. Há grandes vazios no IFN também: centro e oeste do AM, PA central, MG, SP e SC.

## 6. Pendências

- [ ] Decidir se o IFN entra no pipeline como fonte própria, numa camada "amostragem sistemática", deduplicada contra o GBIF por coletor + número + ano.
- [ ] Localizar o manual de campo do IFN (candidato: https://www.gov.br/florestal/pt-br/assuntos/ifn) e verificar a regra de coleta botânica.
- [x] Os microdados do F6 existem e ligam com as coletas (amostra de AC e AL, §5.1).
- [x] Arquivo das árvores maiores existe (DAP ≥ 10) → §5.2.
- [ ] DAP ≥ 10 de SE e DAP 5 de PE: fora do portal. Se forem necessários, pedir ao SFB (Fala.BR).
- [ ] Registrar o link de origem dos dois pacotes no portal do SFB.
- [ ] Testar a propagação da identificação dentro do conglomerado (nome de campo → identificação de herbário) e medir quanto da lista de cada conglomerado fica identificado até espécie.
- [x] Lista completa? Não: os dados são presença por voucher (§5, cuidado 1).
- [ ] Verificar por que MG, SP e SC têm poucos conglomerados (o IFFSC é uma fonte candidata para SC).
- [x] Usar o IFN como referência para testar os hexágonos padronizáveis (28/12/2026) → `kb/ocorrencias/ifn_teste_vies.md`. Os conglomerados sem árvores não estão nos microdados.
- [x] Metadados do DAP 10 localizados (28/12/2026): https://dados.florestal.gov.br/dataset/ifn-dap-10-por-uf_disp-set2025. SA: 1 sadio a 4 morta em pé; HAB: árvore, arbusto, bambu, liana, palmeira, cacto. O manual de campo continua não localizado.
