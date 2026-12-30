---
titulo: Espécies brasileiras e espécies ameaçadas — visão geral da base de conhecimento
projeto: Espécies Ameaçadas (integração de informações espaciais de espécies com o MapBiomas)
escopo: conhecimento sobre espécies brasileiras (flora, funga e fauna), com destaque para as ameaçadas e sem excluir as não ameaçadas
atualizado_em: 2026-12-30
---

# Espécies brasileiras e espécies ameaçadas: visão geral

Documento de entrada da KB. Aqui ficam o que é comum a flora, funga e fauna: o escopo, o quadro normativo, as decisões do projeto e as regras de uso dos dados. Os detalhes estão nos documentos de cada grupo.

## 1. Organização da KB

| Tema | Documento | Conteúdo |
|---|---|---|
| Geral | `kb/especies_ameacadas.md` | Este documento |
| **Flora** | `kb/flora/lista_vigente_1783_2026.md` | Lista de ameaçadas vigente (Portaria 1.783/2026), cruzamento com a FFB |
| | `kb/flora/comparacao_148_2022_vs_1783_2026.md` | O que mudou da 148/2022 para a 1.783/2026, verificado na FFB |
| **Funga** | `kb/funga/lista_vigente_1696_2026.md` | Universo de fungos (FFB) e primeira lista oficial de ameaçados (Portaria 1.696/2026) |
| **Fauna** | `kb/fauna/listas_vigentes_2026.md` | Listas vigentes: terrestre (1.704/2026), aquática (1.667/2026), regras de uso (1.666/2026), comparação com 2022 |
| | `kb/fauna/lista_148_2022_historico.md` | Lista anterior (148/2022), só para análises históricas |
| Taxonomia | `kb/taxonomia/flora_e_funga_do_brasil.md` | Flora e Funga do Brasil: universo de espécies, nomes aceitos, sinônimos, atributos |
| Ocorrências | `kb/ocorrencias/specieslink_api.md` | API do speciesLink: filtros, qualidade das coordenadas, integração com o MapBiomas |
| | `kb/ocorrencias/inaturalist.md` | iNaturalist via GBIF: graus de qualidade, cultivadas, coordenadas ocultas, licenças, uso candidato |
| | `kb/ocorrencias/ifn.md` | Inventário Florestal Nacional (SFB): coletas botânicas em malha sistemática, perfil e relação com o GBIF |
| | `kb/ocorrencias/ifn_teste_vies.md` | Teste exploratório: vegetação lenhosa do IFN em hexágonos padronizáveis e não padronizáveis |
| | `kb/ocorrencias/piloto_gbif_flora.md` | Piloto: flora do Brasil no GBIF (DOI 10.15468/dl.4qrtve) — proveniência, achados, cenário padrão, primeiro mapa de viés |
| Grade | `kb/grade/grade_hex_40k_albers.md` | Grade hexagonal de 40.000 ha (Albers SIRGAS 2000): especificação, formatos, atribuição por fórmula, grade anterior |
| | `kb/grade/biomas_2025_hexagonos.md` | Biomas IBGE 2025 na grade, comparação com 2019, erro corrigido na D10, domínios e regiões naturais |
| | `kb/grade/bases_plantas_ambiente.md` | **Síntese das duas bases** (plantas e ambiente nos hexágonos): propósito, tabelas válidas, incerteza das localizações, padrões e recortes regionais |
| | `kb/grade/vazios_conhecimento.md` | **Vazios de conhecimento** por ambiente e conversão até 2024: tipos, domínios, sensibilidade (exploratório) |
| | `kb/grade/representatividade_dominios.md` | Teste exploratório: os hexágonos padronizáveis representam os domínios naturais de cada bioma? |

## 2. Quadro normativo vigente (em 14/12/2026)

As listas nacionais são atos do MMA baseados na Portaria MMA nº 43/2014 (Programa Pró-Espécies). As avaliações de risco são do CNCFlora/JBRJ (flora e funga) e do ICMBio (fauna), com o método IUCN aplicado às populações brasileiras.

### 2.1 Flora

| Lista | Ato vigente | Publicação | Táxons |
|---|---|---|---|
| Flora ameaçada | Portaria GM/MMA nº 1.783/2026 (nova redação do anexo da Portaria 443/2014) | DOU 28/10/2026 | 3.730 |

### 2.2 Funga

| Lista | Ato vigente | Publicação | Táxons |
|---|---|---|---|
| Funga ameaçada (**primeira lista oficial**) | Portaria GM/MMA nº 1.696/2026 | DOU 01/06/2026 | 24 (transcrição ainda não conferida no PDF certificado) |

### 2.3 Fauna

| Lista | Ato vigente | Publicação | Táxons |
|---|---|---|---|
| Fauna ameaçada, exceto peixes e invertebrados aquáticos; inclui mamíferos aquáticos (Anexo I da 444/2014) | Portaria MMA nº 1.704/2026 | DOU 17/06/2026 | 790 (confere com o número divulgado pelo MMA) |
| Fauna extinta (Anexo II da 444/2014) | Portaria MMA nº 1.704/2026 | DOU 17/06/2026 | 9 |
| Peixes e invertebrados aquáticos | Portaria GM/MMA nº 1.667/2026 (revoga a Portaria 445/2014) | DOU 28/04/2026 | 490 |
| Regras de proteção e uso da lista aquática | Portaria GM/MMA nº 1.666/2026 | DOU 28/04/2026 | — |

### 2.4 A Portaria 148/2022 (lista anterior, de flora e fauna)

A 148/2022 atualizou num único ato as listas de flora (Portaria 443), fauna (444) e organismos aquáticos (445). Não havia lista de fungos. Ela foi substituída em etapas:

| Data | Ato | Efeito sobre a 148/2022 |
|---|---|---|
| 28/04/2026 | 1.667/2026 | Substitui a parte aquática (revoga a 445/2014) |
| 17/06/2026 | 1.704/2026 | Substitui a parte de fauna terrestre |
| 28/10/2026 | 1.783/2026 | Substitui a parte de flora e **revoga a 148/2022 inteira** |

Quando a 148 foi revogada, as partes de fauna já tinham sido substituídas. A revogação não deixa a fauna sem lista. É uma leitura de não especialista em direito, mas a sequência das datas não deixa ambiguidade relevante.

## 3. Decisões do projeto

### D3. Escopo: todas as espécies brasileiras, com destaque para as ameaçadas (14/12/2026)

**Decisão:** o projeto organiza conhecimento sobre **espécies brasileiras em geral**. As ameaçadas recebem destaque, mas as não ameaçadas não são excluídas. A unidade básica é a **espécie** (com o táxon infraespecífico quando houver), e o status de ameaça é um atributo dela.

Teste crítico, ou seja, o que essa decisão exige:

1. **É preciso um universo de espécies por grupo.** Flora e funga: Flora e Funga do Brasil (`kb/taxonomia/`). **Fauna: ainda não há** referência equivalente carregada. Candidata óbvia: o Catálogo Taxonômico da Fauna do Brasil, não verificado. Enquanto isso, a fauna fica restrita às espécies listadas, e a cobertura não é a mesma entre os grupos.
2. **"Não ameaçada" não é uma categoria que temos.** Com o universo completo, o atributo `ameacada = nao` passa a valer para dezenas de milhares de espécies. Ele significa "**não consta da lista oficial**", e não "avaliada como LC". A diferença é grande: na funga, praticamente todas as 8.442 espécies não listadas **nunca foram avaliadas**. Recomendação: manter o nome e a definição da coluna explícitos em todo produto, e não somar "não listadas" a "LC".
3. **Tamanho e viés do universo.** O universo de espécies conhecidas carrega o viés de coleta e descrição (ex.: fungos concentrados na Mata Atlântica). Contagens por domínio refletem também onde se estuda mais.

### D1. Status de ameaça: só as listas nacionais, sem a IUCN (14/12/2026)

**Decisão:** o status de ameaça vem exclusivamente das listas nacionais oficiais (§2). Não se usa a IUCN Red List global.
**Motivo:** não foi possível acessar a IUCN Red List.
**Natureza:** reversível. O esquema de dados deve deixar espaço para uma coluna de status global.

Teste crítico:

1. **Não há grupo de comparação de espécies avaliadas e não ameaçadas.** As portarias listam só as categorias de ameaça (e de extinção). Uma análise que compare ameaçadas com não ameaçadas precisa das avaliações completas do CNCFlora e do SALVE/ICMBio, que incluem LC, NT e DD, se forem acessíveis. Com a D3, o universo de espécies existe (para flora e funga), mas o **universo de espécies avaliadas** continua faltando.
2. **Recorte nacional.** É coerente com o projeto, mas a avaliação nacional mede o risco da população brasileira e pode divergir do status global. Dizer isso explicitamente nos produtos.
3. **Defasagem das bases secundárias.** O speciesLink segue a 148/2022. A D1 só se sustenta com a D2.
4. **Alternativa não testada:** a API de espécies do GBIF parece expor a categoria IUCN sem passar pelo site da IUCN. Não verificado.

### D2. Atribuição de categoria local, não pela fonte de ocorrência

A categoria de cada táxon é atribuída localmente, cruzando o nome (aceito ou via sinônimo) com os CSVs das portarias vigentes. Não se usa o filtro `redlist` do speciesLink. Para flora e funga, o cruzamento já está feito na tabela da FFB (colunas `ameacada`, `categoria_ameaca`, `ameaca_casamento`).

### D4. Ocorrências pontuais: só registros sem coordenada oculta, para diagnóstico de viés (15/12/2026)

**Contexto:** o GT de Biodiversidade do MapBiomas já acordou frentes que usam os **polígonos de distribuição da IUCN**: uso do solo nas áreas de distribuição e sobreposição para hotspots. Usa a IUCN porque é o único conjunto de polígonos disponível. No Brasil só existem pontos para as ameaçadas, e não há como transformá-los em polígonos: isso exigiria avaliação de especialista, que o GT não tem capacidade de fazer agora. Este projeto organiza as ocorrências pontuais (speciesLink, GBIF, iNaturalist) num exercício exploratório.

**Decisão:**
1. Usar apenas registros **sem coordenada oculta**.
2. O objetivo é **explorar o viés dos registros**: onde estão, de que fonte e de que tipo de evidência, e como as fontes se complementam. O resultado é a detecção em escala regional, sem inferência de distribuição, sem cruzamento por pixel com o MapBiomas e sem conversão de pontos em polígonos.

**Natureza:** reversível.

Teste crítico:

1. **A exclusão não é aleatória.** A ocultação recai sobre táxons sensíveis à divulgação do local. O diagnóstico vai subestimar a informação existente sobre ameaçadas visadas por coleta ilegal. Plausível, não verificado: orquídeas, cactos, bromélias, aves de gaiola. **Mitigação barata:** contar por táxon os registros excluídos, sem localizá-los, e reportar essa contagem. A pergunta "de que táxons há informação" continua respondida, e a lacuna fica visível.
2. **A regra deveria valer por incerteza, não por fonte.** O problema das ocultas é o mesmo das coordenadas `automatic` do speciesLink (centroide de município) e dos registros do GBIF com incerteza grande. **Recomendação, não decidida:** um critério único de incerteza máxima, compatível com a grade e aplicado a todas as fontes, com a ocultação como caso particular.
3. **Identificar ocultas no GBIF ainda depende de verificação.** O candidato é `coordinateUncertaintyInMeters` acima de cerca de 20 km, junto com `informationWithheld` (`kb/ocorrencias/inaturalist.md`, §4.3). [VERIFICAR]
4. **Um mapa de viés mostra esforço, não distribuição.** Célula sem registro não significa ausência da espécie. Os produtos precisam dizer isso explicitamente.
5. **A grade não foi decidida.** Está em avaliação um hexágono de cerca de 40 mil ha (400 km²). Com as ocultas excluídas, deixa de pesar a restrição da célula de 0,2°: a simulação indicou acerto de 40–43% no hexágono para registros ocultos (`scripts/simular_ocultacao_grade_hex.py`). Continua aberta a coerência com os hotspots baseados em polígonos da IUCN. A literatura recomenda grades mais grossas para mapas de distribuição de vertebrados de área ampla (Hurlbert & Jetz 2007). Para endemismos restritos, isso pode não valer, e esta parte é extrapolação.
6. **Inconsistência com a D1.** O GT vai usar os polígonos da IUCN, enquanto a D1 diz que a IUCN não está acessível. Separar "status de ameaça" (listas nacionais) de "polígonos de distribuição" (IUCN, via GT) e rever a D1 se o GT tiver acesso às categorias globais.

### D5. Grade de análise: hexágonos de 40.000 ha em Albers SIRGAS 2000 (19/12/2026)

**Decisão:**
1. O diagnóstico de viés (D4) usa a grade hexagonal de **40.000 ha em projeção de área igual** (Albers, SIRGAS 2000), com limite do IBGE (`BR_Pais_2025`). A especificação, os formatos e a avaliação da grade anterior estão em `kb/grade/grade_hex_40k_albers.md`.
2. O Atol das Rocas e o Arquipélago de São Pedro e São Paulo, que faltam no limite do IBGE, **ficam na grade com posição aproximada** (círculo de 3 km). A remoção será avaliada nas próximas etapas.
3. Os registros são atribuídos à grade por fórmula (`ponto_para_hex`), com os mesmos parâmetros para todas as fontes.
4. **Células de borda (19/12/2026):** cada célula tem as frações de terra no Brasil, de mar e de terra estrangeira, além do tipo (interior, costeira, fronteira, fronteira e costa, fora). Registros terrestres são normalizados pela terra no Brasil e registros marinhos pelo mar. Nas fronteiras secas, vale só a fração no território nacional. As células com menos de 25% de terra (ou de mar) ficam marcadas e fora dos mapas de densidade, sem serem descartadas. Detalhes em `kb/grade/grade_hex_40k_albers.md`, §1.1.

**Natureza:** reversível. Os parâmetros ficam congelados enquanto a grade estiver em uso, porque mudá-los muda todos os IDs.

Teste crítico:

1. **A grade anterior foi descartada por um motivo medido.** Ela foi feita em coordenadas geográficas, e a área real variava de 48.900 a 58.600 ha (cerca de 17%) com a latitude. Isso confundiria contagens e riqueza com o gradiente latitudinal.
2. **Compatibilidade com o GT não garantida.** Os hotspots com polígonos da IUCN podem pedir uma grade mais grossa (Hurlbert & Jetz 2007, para vertebrados de área ampla). Se o GT adotar outra grade, os resultados das duas frentes não se comparam célula a célula. Mitigação possível: agregar os hexágonos de 40 mil ha para uma resolução mais grossa. Os hexágonos não se aninham de forma exata, então a agregação teria erro de borda.
3. **Ilhas aproximadas.** O círculo de 3 km não tem forma real. Na escala de 40 mil ha, a atribuição de registros não muda. O `frac_brasil` dessas células, porém, reflete o círculo, não a ilha. Em métricas normalizadas por área terrestre, essas células ficam com densidade imprecisa.
4. **Células de borda e costa: resolvido em parte pelo item 4 da decisão.** O denominador fica certo para cada tipo de registro. Continuam abertos dois pontos. (a) Falta classificar cada registro como terrestre ou marinho: pela posição, um registro terrestre com coordenada imprecisa cai no mar; pelo hábitat, falta atributo para boa parte da fauna. (b) Células com pouca área seguem instáveis: o limiar de 25% e o uso da área como termo de ajuste contornam o problema, mas não o eliminam. Há ainda uma fonte de inconsistência: as águas interiores seguem o polígono do IBGE, que trata a Baía de Guanabara como mar e a Baía de Todos os Santos e a Lagoa dos Patos como terra.
5. **40.000 ha serve para pontos com coordenada precisa, não para coordenadas de baixa precisão.** Registros com incerteza da ordem de 10 km ou mais caem em hexágonos vizinhos com frequência (a simulação com ocultas a 0,2° deu 40–43% de acerto). Isso reforça a recomendação da D4 de um critério único de incerteza máxima.

### D6. Períodos dos registros de ocorrência (19/12/2026)

**Decisão:** todo registro recebe um período pelo ano de coleta.

| Período | Anos | Por quê |
|---|---|---|
| `historico` | até 1940 | 1940 como marco aproximado da biogeografia moderna no Brasil |
| `pre_gps` | 1941–1988 | coleta sem GPS; coordenada atribuída depois, pela localidade |
| `transicao` | 1989–1999 | GPS disponível, com sinal civil degradado de propósito |
| `gps` | 2000 em diante | sinal sem degradação proposital |
| `sem_ano` | — | ano ausente |

"Era GPS" quer dizer que a tecnologia estava disponível sem degradação, não que foi usada, nem que foi usada corretamente.

**Natureza:** reversível. Os limites ficam em parâmetros do script (`scripts/preparar_ocorrencias_gbif.py`).

**Coordenada reutilizada no tempo (decidido em 20/12/2026): variante A + opção 1.**
- Quando a mesma coordenada exata tem registro de até 1940 e registro de 2000 em diante, todos os registros daquela coordenada saem do mapa de viés.
- Eles vão para uma camada à parte de "localização incerta", contada por táxon.
- A revisão manual dos pontos massivos prevalece sobre a regra: um ponto classificado como "sítio real" ou "projeto pontual" fica no mapa.

As duas variantes avaliadas, em eventos únicos do piloto GBIF:

| Variante | Critério | Coordenadas | Eventos | Dos quais na era GPS |
|---|---|---|---|---|
| A | registro histórico (≤ 1940) **e** da era GPS (≥ 2000) na mesma coordenada | 1.059 | 264.777 (6,3%) | 47.194 |
| B | amplitude de 50 anos ou mais na mesma coordenada | 3.411 | 447.643 (10,7%) | 91.039 |

Teste crítico:

1. **O limite de 1940 tem outra natureza que os demais.** Ele marca contexto biogeográfico e histórico, enquanto 1989 e 2000 marcam precisão de georreferenciamento. As duas leituras convivem, mas um revisor pode perguntar por que 1940 e não outro ano. A justificativa precisa estar escrita nos produtos.
2. **Os períodos não batem com a série do MapBiomas, que começa em 1985.** Registros de 1985–1988 ficam em `pre_gps` e se sobrepõem à série. Para um cruzamento futuro com uso do solo, a separação útil é antes e depois de 1985. Isso é recorte de análise, não de período.
3. **Ano de coleta ≠ ano do georreferenciamento.** Um espécime de 1960 pode ter sido georreferenciado em 2015 por GPS no local descrito, e um de 2005 pode ter coordenada tirada de mapa. O período é um indicador indireto de precisão, não uma medida dela.
4. **A variante A pega o caso mais claro** (localidade histórica reusada por coletas recentes). Dois terços dos seus eventos estão em pontos massivos, o que confirma a hipótese e pode reduzir a revisão manual. A variante B pega também casos de 1950–2000, mais ambíguos.

### D7. IFN como fonte própria (20/12/2026)

**Decisão:** o Inventário Florestal Nacional (SFB) entra no projeto como **fonte própria**, separada do GBIF e do speciesLink, numa camada de amostragem sistemática. Detalhes em `kb/ocorrencias/ifn.md`.

**Natureza:** reversível.

Teste crítico:

1. **O desenho amostral é outro.** O IFN usa uma malha sistemática de cerca de 20 km, enquanto as outras fontes são oportunistas. Somar os registros num só mapa de viés misturaria esforço planejado com esforço oportunista. Por isso fica em camada própria.
2. **Os dados não são lista completa.** As coletas cobrem só 7,5% dos fustes medidos, e nos microdados o nome é de campo. Riqueza e completude com o IFN dependem da propagação da identificação dentro do conglomerado, ainda não testada.
3. **A cobertura é desigual.** MG e SC têm poucos conglomerados, faltam o DAP ≥ 10 de SE e o DAP 5 de PE, e o Pantanal não aparece. O IFN não é amostra nacional uniforme.
4. **Há sobreposição com o GBIF.** Pelo menos 18% das coletas já estão no GBIF via herbários. Ao combinar as fontes em uma métrica, deduplicar por coletor + número + ano.

### D8. Base integrada de ocorrências oportunistas: GBIF + acréscimo do speciesLink (23/12/2026)

**Atualização (29/12/2026):** a base válida é a _6, sem as cópias da mesma coleta (D12). As contagens desta seção são da _5.

**Decisão:** a base de ocorrências de flora (`ocorrencias_flora_integrada.parquet`) junta os eventos de coleta únicos do **GBIF**, no cenário padrão (D4–D6), e **só os eventos do speciesLink que não estão no GBIF**. Os dois passam pelos mesmos filtros: o speciesLink perde também as coordenadas atribuídas pelo município e as suspeitas. O IFN fica fora, como fonte própria (D7). Scripts: `scripts/preparar_ocorrencias_specieslink.py` e `scripts/integrar_ocorrencias_flora.py`.

**Sobreposição medida por evento, com seis chaves (basta uma):**
1. primeira palavra do coletor + número + ano;
2. sobrenome do coletor + número;
3. instituição + número de catálogo (registros sem sigla de instituição recebem a sigla pelo `collectionid`, como o HRSN/UNIVASF);
3b. sigla da coleção + número de catálogo;
4. sem número de coleta: coordenada + ano + nome.
4t. sem número de coleta (só speciesLink, aplicada na integração): mesmo nome aceito na FFB, mesmo ano e até 1 km de um evento do GBIF. Aceita em 24/12/2026 depois do teste do SinBiota; retirou 11.422 eventos do SinBiota e 739 de outros registros sem número, sem mudar os pares hexágono × espécie novos.

O casamento só por catálogo ou só pela primeira chave subestima a sobreposição. O INPA, por exemplo, publica no GBIF sem ano e com o nome do coletor em outra ordem.

**Cobertura:** completa desde 24/12/2026 (27 UFs, em quatro partes). O speciesLink acrescenta 204.169 eventos aos 3.814.525 do GBIF, já com a chave 4 tolerante e sem os eventos fora dos hexágonos com área no Brasil (em análise, sem algas: 196.913 e 3.765.710). Até 24/12/2026 a integração não descartava esses eventos, e a métrica de hexágonos que passam a ter dados estava inflada (1.659; o valor correto é 320). Ver `kb/ocorrencias/specieslink_api.md` §9.8. Os 28 pontos massivos próprios do speciesLink foram revisados pelo Mario e aplicados às duas fontes: o GBIF lê `pontos_massivos_revisados_todos.csv` (256 + 28 pontos), porque uma coordenada classificada vale para qualquer fonte. Planilha "Revisão dos pontos massivos — speciesLink flora" (https://claude.ai/artifact/PBGNjcNnAKuaoNV6o4pgZi). Detalhe em `kb/ocorrencias/specieslink_api.md` §9.2–§9.6.

**Natureza:** reversível. A base é regerada a cada mudança nas regras ou nas revisões.

Teste crítico:

1. **Erros de casamento nos dois sentidos.** Grafias muito diferentes do coletor escapam e inflam o "novo". Sobrenomes comuns com número baixo podem casar por acaso e esconder registros novos. Não há conjunto de referência para medir as duas taxas. Uma amostra conferida à mão daria a ordem de grandeza; deve começar pelas coleções grandes que publicam nas duas redes (INPA, UnB, IBGE, RON, HSTM).
2. **O GBIF tem precedência sem critério de qualidade.** Quando o evento existe nas duas bases, fica a versão do GBIF, mesmo que a do speciesLink tenha coordenada melhor. Para o diagnóstico na grade, o efeito deve ser pequeno, mas não foi medido.
3. **Falhas de metadado de coleção inflam o acréscimo.** A coleção 719 (HRSN/UNIVASF) vinha sem sigla, e cerca de 14 mil eventos dela pareciam novos. A checagem das coleções com 1.000 ou mais eventos novos (§9.6) não achou outro caso igual, mas a checagem não cobre as coleções menores.
6. **Pontos fora da grade.** A integração descarta eventos em hexágonos sem área no Brasil (18 mil do GBIF, 10 mil do speciesLink). Junto com os erros de coordenada saem registros de praia ou mangue com coordenada um pouco mar adentro.
5. **Chave 4 tolerante pode retirar coleta legítima.** Duas coletas diferentes da mesma espécie, no mesmo ano e a menos de 1 km, num sítio muito coletado, passam por duplicata. Como a regra só atinge registros sem número de coleta e não mudou os pares hexágono × espécie novos, a perda de informação medida é nula; a perda de esforço real, se houver, não foi medida.
4. **Pontos massivos** precisam de revisão manual sempre que o speciesLink for baixado de novo: coordenadas novas com 1.000 ou mais registros aparecem sem classificação.

### D9. Escopo das análises: plantas terrestres; diagnóstico sobre ocorrências (24/12/2026)

**Decisão:**
1. **Algas ficam na base como registros, mas saem das análises** de viés, completude e riqueza, nas duas fontes. Na base integrada, a coluna `grupo_ffb` vem da FFB e `em_analise` = FALSE para `grupo_ffb` = Algas. Entram nas análises: angiospermas, gimnospermas, samambaias e licófitas, briófitas.
2. **O diagnóstico é sobre ocorrências, não sobre coleções.** Registros que não são espécimes de herbário ficam: inventários do SinBiota (FAPESP), observações derivadas do HbVirtFlBras, MachineObservation (FMM) e, no GBIF, as observações (iNaturalist sem coordenada oculta e outras). A coluna `tipo_evidencia` identifica cada tipo.

Efeito: saem das análises 51.801 eventos do GBIF e 8.560 do speciesLink (algas). Ficam em análise 3.780.905 eventos do GBIF e 217.820 do speciesLink (206.132 depois da chave 4 tolerante). Na grade (só nativas): 1.659 hexágonos sem registro no GBIF ganham dados, 395 passam a suficientes, e 562 espécies nativas só aparecem no speciesLink (eram 1.270 com as algas), 28 delas ameaçadas (20 EN, 4 CR, 4 VU). Script: `scripts/integrar_ocorrencias_flora.py` (novo argumento: a lista de nomes aceitos da FFB).

**Natureza:** reversível. As algas continuam na base; basta mudar `GRUPOS_FORA_DA_ANALISE` no script.

Teste crítico:

1. **Ocorrência sem número de coleta é deduplicada pior.** SinBiota e FMM só casam com o GBIF pela chave 4 (coordenada + ano + nome). Se um inventário do SinBiota tem vouchers num herbário que publica no GBIF com coordenada um pouco diferente, o mesmo evento entra duas vezes. Isso infla o esforço justamente onde o SinBiota se concentra (SP, 24 mil eventos). **Resultado do teste (24/12/2026, `scripts/teste_duplicacao_sinbiota_sp.py`, corrigido no mesmo dia):** 61% dos 17,3 mil eventos do SinBiota no SP têm no GBIF a mesma espécie, no mesmo ano, a menos de 100 m, contra 7% na referência (outros espécimes novos do speciesLink). O SinBiota acrescenta 0,015 par hexágono × espécie novo por evento (referência: 0,44). Resolvido com a chave 4 tolerante (D8, item 4t). Ver `kb/ocorrencias/specieslink_api.md` §9.7.
2. **Observações históricas derivadas repetem espécimes.** O HbVirtFlBras (1825–1840) reproduz coletas históricas de herbários europeus, que podem estar no GBIF com outra coordenada. O efeito fica restrito ao período histórico (D6), que já é tratado à parte.
3. **Unidades de esforço diferentes.** Um inventário de parcela gera muitos eventos num ponto e numa data; uma coleta de herbário, poucos. Contar eventos mistura os dois. Para o diagnóstico de onde há informação, isso é aceitável; para riqueza padronizada por esforço, `tipo_evidencia` deve entrar como estrato ou covariável.
4. **Registros fora da FFB.** Cianobactérias e outros grupos sem casamento com a FFB já ficam fora das métricas por `origem` = fora_da_ffb. Um nome de planta terrestre sem casamento com a FFB fica com `grupo_ffb` vazio e `em_analise` = TRUE, mas também fora das métricas de nativas.

### D10. Riqueza por hexágono: padronização por cobertura, primeiro corte 0,7 (24/12/2026)

**Decisão:** a riqueza de flora nativa por hexágono será comparada padronizada por cobertura amostral (Chao & Jost 2012), com **cobertura 0,7** como primeiro corte. Entram os hexágonos que já têm cobertura de 0,7 ou mais (rarefação) e os que chegam a 0,7 extrapolando até o dobro da amostra (Chao et al. 2014), com os mínimos de 20 eventos e 10 espécies. A visão nacional continua sendo de esforço e de onde há informação; a riqueza será lida em recortes regionais, como os biomas. Script: `scripts/hex_padronizaveis_cobertura.py`.

**Atualizado em 29/12/2026 com a base _6 (D12).** Os números de 24 e 28/12 vinham da base _5, inflada por cópias da mesma coleta. Saídas: `d10_base6/`.

**Hexágonos padronizáveis a 0,7** (de 21.884 da grade regenerada):

| Janela temporal | Eventos de nativas | Já com 0,7 | Chegam a 0,7 extrapolando | Total | % do país | Total na _5 |
|---|---|---|---|---|---|---|
| Todos os anos | 2.472.372 | 1.068 | 2.118 | 3.186 | 14,6 | 5.552 |
| A partir de 1985 | 2.050.576 | 809 | 1.711 | 2.520 | 11,5 | 5.008 |
| A partir de 2000 | 1.677.126 | 714 | 1.468 | 2.182 | 10,0 | 4.167 |

**Níveis alcançáveis** (todos os anos). Como a cobertura extrapolada a 2n nunca é menor que a observada, "padronizável a C" equivale a cobertura(2n) ≥ C, e as classes são encaixadas. Hexágonos padronizáveis em cada nível (acumulado): 0,5: 5.634; 0,6: 4.477; 0,7: 3.186; 0,8: 1.933; 0,9: 777. Sem dados suficientes ou com cobertura abaixo de 0,5: 11.310; sem eventos de nativas: 4.940. Mapa: `d10_base6/mapas/mapa_hex_niveis_padronizacao_base6.png` (o `mapa_hex_niveis_padronizacao.png` é o da _5). Esse mapa mostra até que nível cada hexágono é comparável; um mapa de riqueza, ao contrário, deve usar um nível só, porque misturar níveis compara hexágonos com completudes diferentes.

**Biomas (recalculado em 28/12/2026 com os biomas de 2025 e em 29/12/2026 com a base _6).** Camada: IBGE, Biomas 1:250.000, versão **2025**, obtida do vetor de Domínios e Regiões Naturais. Cada hexágono recebe a fração de cada bioma e o bioma dominante; 581 hexágonos são de transição (dominante com menos de 75%) e 20 ficam sem bioma (ilhas oceânicas e pontas de costa e fronteira). Script: `scripts/biomas_hexagonos_completude.py`; saídas `biomas2025_flora_*`. **Esta tabela substitui a de 24/12/2026**, que tinha o bioma dominante errado em cerca de 820 hexágonos (`kb/grade/biomas_2025_hexagonos.md`, §3).

| Bioma | Hexágonos | Eventos de nativas | Padronizáveis a 0,7: todos os anos | a partir de 1985 | a partir de 2000 | Espécies da FFB no domínio registradas no bioma |
|---|---|---|---|---|---|---|
| Amazônia | 10.838 | 402.652 | 829 (7,6%) | 478 (4,4%) | 379 (3,5%) | 85,3% de 13.413 |
| Caatinga | 2.186 | 371.324 | 641 (29,3%) | 567 (25,9%) | 522 (23,9%) | 86,8% de 5.235 |
| Cerrado | 5.027 | 571.001 | 719 (14,3%) | 576 (11,5%) | 468 (9,3%) | 81,2% de 13.289 |
| Mata Atlântica | 2.873 | 1.049.950 | 867 (30,2%) | 788 (27,4%) | 718 (25,0%) | 84,3% de 18.111 |
| Pampa | 534 | 38.805 | 71 (13,3%) | 62 (11,6%) | 52 (9,7%) | 70,9% de 3.095 |
| Pantanal | 406 | 36.690 | 55 (13,5%) | 45 (11,1%) | 39 (9,6%) | 66,2% de 1.783 |

Leitura e cuidados:
- **O que muda com a base _6:** a completude contra a FFB não muda, porque nenhuma espécie saiu. As contagens de padronizáveis caem de 33% (Caatinga) a 55% (Cerrado), e a ordem dos biomas muda no topo: Mata Atlântica e Caatinga ficam empatadas (30,2% e 29,3%; na _5 eram 50,5% e 43,9%).
- **Corte de 0,7 mantido com a base _6** (Mario, 29/12/2026): ver o fim desta decisão.
- **A comparação com a FFB é circular em parte.** Os domínios que a FFB atribui às espécies vêm em boa parte dos mesmos espécimes de herbário que estão no GBIF e no speciesLink. Uma porcentagem alta (81%–87% nos quatro maiores biomas) é esperada e não prova completude; o que informa são as lacunas: Pampa e Pantanal (71% e 66%) e, por grupo, as briófitas do Pantanal (15%) e do Pampa (46%). Tabela por grupo em `biomas2025_flora_completude_ffb_grupos.csv`.
- **Espécies registradas fora da lista da FFB do domínio:** de 1.403 no Pampa a 5.970 na Caatinga (eram 1.208 e 6.930 com o erro). **O efeito de borda explica pouco:** só 12% dos casos (de 4% na Amazônia a 20% no Cerrado) vêm apenas de hexágonos com mais de um bioma; os demais têm registro em hexágono inteiramente dentro do bioma. Restam enclaves, lacunas da FFB e erros de identificação ou de coordenada, ainda não separados. De 28% a 44% dos casos têm um único evento no bioma.
- **Janela temporal:** de todos os anos para a partir de 2000, os padronizáveis caem 54% na Amazônia, 35% no Cerrado, 29% no Pantanal, 27% no Pampa, 19% na Caatinga e 17% na Mata Atlântica. A Amazônia é a mais sensível.

**Janela temporal (decidida pelo Mario em 24/12/2026):** a mesma para todos os biomas, com os três cortes apresentados lado a lado nesta fase exploratória: todos os anos, a partir de 1985 e a partir de 2000. A partir de 1985 coincide com o início da série do MapBiomas.

**Corte de 0,7 mantido (decidido pelo Mario em 29/12/2026):** o corte foi escolhido em 24/12 com a base _5, inflada por cópias (5.552 hexágonos). Revisto com a _6, continua em 0,7, com 3.186 hexágonos (14,6% do país). **Natureza:** reversível; a cobertura de cada hexágono está em `d10_base6/niveis/hex_cobertura_base5_base6.parquet`.

Teste crítico do corte:

1. **0,7 é convenção, não limiar ecológico.** Nada nos dados indica que a comparação fique válida em 0,7 e inválida em 0,69. Resultado que dependa do corte deve ser mostrado também a 0,6 (4.477 hexágonos) e a 0,8 (1.933).
2. **Dois terços agora dependem de extrapolação.** São 2.118 de 3.186 (66%); na _5 eram 49%. A riqueza deles é estimada além da amostra, até o dobro dela, e tem incerteza maior. Mapas e tabelas de riqueza devem separar rarefeitos de extrapolados e trazer intervalo de confiança.
3. **Cobertura igual a 0,7 não é inventário completo.** A essa cobertura, a chance de o próximo evento ser de uma espécie ainda não registrada no hexágono é de cerca de 30%. As raras, onde estão muitas ameaçadas, são as que mais faltam.
4. **Baixar para 0,6 não corrigiria o viés espacial.** Amazônia, Mata Atlântica e Pampa também não representam o bioma a 0,6. Ganham-se hexágonos, não representatividade.
5. **Janela e bioma com pouca base.** Desde 2000, restam 39 hexágonos no Pantanal e 52 no Pampa: é pouco para resumir esses biomas.
6. **O total ainda pode cair.** A regra ampla de cópias daria 2.820, e parte dos eventos não foi testada (D12).

**Vegetação nativa como covariável (decidido pelo Mario em 29/12/2026):** a riqueza padronizada será analisada com a cobertura nativa do hexágono como covariável, e não com ponderação por domínio × faixa de nativa. Motivo: dentro do mesmo domínio, os padronizáveis têm menos nativa na Amazônia (80% contra 89%) e mais na Mata Atlântica (37% contra 30%); a ponderação reduziria a amostra efetiva a 59% e 72%. **Definição:** classes 3, 4, 5, 6, 7, 49, 11, 12, 29, 32, 50, 77 e 84 da Coleção 11, em % da área mapeada sem a classe 33 (coluna `nativa_pct` de `colecao11/dados/perfil_hexagonos.csv`). **Natureza:** reversível; nenhum modelo foi ajustado ainda.

Teste crítico da covariável (`kb/grade/vies_cobertura_nativa.md`, seção 6):

1. **Covariável não é correção de amostra.** Ela permite comparar hexágonos com a mesma nativa. Uma média do bioma continua enviesada, a menos que o modelo seja projetado para todos os hexágonos do domínio.
2. **Pode ajustar demais.** A nativa também é causa da riqueza. O efeito de outra variável, com a nativa no modelo, passa a ser "além do que a nativa explica". Mostrar os resultados com e sem ela.
3. **Só corrige o que a nativa mede.** Estradas, unidades de conservação e esforço continuam de fora. No Pampa e na Mata Atlântica, hexágonos com mais nativa também têm mais eventos.
4. **Extrapola em parte do país.** Entre 3% e 11% dos hexágonos de cada bioma têm nativa fora da faixa dos padronizáveis do mesmo domínio.
5. **A relação pode não ser reta e muda por bioma.** Testar curva e ajustar por bioma ou domínio, não um coeficiente nacional.

**Ano da covariável: 2024 (decidido pelo Mario em 29/12/2026),** com 1985 como sensibilidade. Motivo: menos ruído dos filtros temporais que em 2025, último ano da série. **Teste crítico:** 2024 reduz o ruído, mas não o elimina, porque a regra que impede classes nativas de substituir o mosaico (21) no Cerrado vale de 2023 em diante. A troca não muda o resultado dos padronizáveis (`kb/grade/vies_cobertura_nativa.md`, seção 6.1). Aplicado em 30/12/2026: a tabela de 2024 rodou no GEE e está no perfil.

**A riqueza padronizada ainda acompanha o esforço (testado em 30/12/2026; resultado, não decisão):** entre os padronizáveis da _6, a correlação (Spearman) entre a riqueza a 70% de cobertura e o número de eventos vai de 0,84 (Mata Atlântica) a 0,95 (Cerrado). O cálculo confere com sorteio direto em 590 hexágonos. Neles, manter 25% dos eventos sorteando anos inteiros de coleta reduz a riqueza a 76% da original (93% quando se sorteiam eventos soltos). Chegar a 0,7 de cobertura, portanto, não garante comparação livre do esforço. Com 500 eventos ou mais, a correlação cai para 0,34 a 0,63, mas restam 1.025 hexágonos. Não separado: quanto vem da seleção pelo corte e quanto de coletores irem a lugares ricos. Scripts: `colecao11/scripts/diagnostico_forma_modelo.py` e `teste_esforco_riqueza.py`; tabelas `colecao11/dados/forma_modelo_*.csv`.

**Esforço dentro do modelo de riqueza (decidido pelo Mario em 30/12/2026):** o número de eventos do hexágono entra como covariável, e o resultado sai também sem ele e só com hexágonos de 500 eventos ou mais. **Natureza:** reversível; modelo ajustado em 30/12/2026. Teste crítico:

1. **Pode ajustar demais.** Se coletores vão a lugares ricos, controlar o esforço também remove riqueza real. Por isso as versões com e sem ele saem juntas.
2. **Não corrige a seleção.** Hexágono rico e pouco coletado não atinge 0,7 e continua fora. Contraprova prevista: riqueza observada em função do esforço nos 8.613 hexágonos com pelo menos 20 eventos e 10 espécies.
3. **Contar eventos não mede como se coletou.** Inventário e coleta avulsa pesam igual, e a base só guarda o ano.
4. **A prova com 500 eventos ou mais é fraca no Pampa e no Pantanal** (12 e 13 hexágonos): lá ela não confirma nem refuta.

**Domínios naturais no modelo de riqueza (decidido pelo Mario em 30/12/2026):** a versão com domínios é a principal, e a versão sem domínios sai sempre ao lado. O domínio entra como efeito aleatório de intercepto nos quatro biomas maiores; no Pampa (4 domínios) e no Pantanal (2), só como sensibilidade [aplicação técnica da proposta]. A decisão vale para o modelo; não muda a grade nem o cálculo dos padronizáveis. **Natureza:** reversível. Teste crítico:

1. **Muda a pergunta.** O efeito da nativa passa a comparar sobretudo hexágonos do mesmo domínio. Na Amazônia, metade da variação da nativa é entre domínios e perde peso.
2. **Domínio não é clima.** É a única variável de ambiente no modelo; clima, relevo e solo continuam de fora.
3. **Domínios pequenos não ganham estimativa própria.** São 13 com menos de 20 padronizáveis, puxados para a média do bioma.
4. **Se as duas versões discordarem,** o efeito não é robusto e deve ser relatado assim, sem escolher a mais conveniente.

**Relevo e clima no modelo de riqueza (decidido pelo Mario em 30/12/2026):** entram declividade, altitude, precipitação e déficit hídrico (1991–2020); areia do solo só como sensibilidade. Variáveis e critério foram fixados antes dos dados em `colecao11/plano_relevo_clima.md`. **Natureza:** reversível. Teste crítico:

1. **O desfecho pode ser inconclusivo.** Se relevo e clima acompanharem muito a nativa, os dados não separam os efeitos.
2. **Resistir ao controle não prova causa.** Acesso, unidades de conservação e fertilidade do solo continuam de fora.
3. **O clima tem célula de 4,6 km** e não vê encostas e vales, o que pesa na Serra do Mar.
4. **O mapa de solo foi previsto com uso da terra e vegetação entre os preditores.** Por isso não entra no modelo principal.

**Forma do modelo (30/12/2026): esforço e domínios decididos; distribuição, termo espacial e sensibilidades seguem a proposta.** [Proposta com teste crítico](https://claude.ai/artifact/1Y4EQF3CxgwRRQWNBtbfvY), com versões sem e com domínios.

**Resultado do modelo (30/12/2026):** com esforço, domínios, relevo e clima, nenhum bioma mostra associação robusta entre nativa e riqueza registrada. Na Mata Atlântica, a diferença cai de +8% (4 a 13) para +3% (−2 a 8): inconclusivo pelo critério fixado antes → `kb/grade/modelo_riqueza.md`.

**Em aberto:** estratificação por tipo de evidência; acesso e unidades de conservação no modelo.

#### O "mapa errado": registros excluídos pelos filtros (24/12/2026)

Para apresentar ao GT o efeito dos filtros de qualidade. Script: `scripts/mapa_registros_excluidos.py`; figuras `registros_excluidos_tres_mapas.png` (sem filtros | só excluídos | mantidos) e `registros_excluidos_por_motivo.png` (seis motivos); funil em `registros_excluidos_funil.csv`. Cada registro excluído conta em um só motivo, o primeiro desta ordem: fora do Brasil, coordenada do município, sede ou cidade, grosseiro, uma casa decimal, coordenada suspeita, incerteza alta ou oculta, reúso histórico-GPS, outros.

| Etapa (registros de flora com coordenada) | GBIF | speciesLink |
|---|---|---|
| Registros com coordenada | 5.885.625 | 6.921.277 |
| Fora do Brasil | 28.484 | 50.208 |
| Coordenada atribuída pelo município | — | 2.900.541 |
| Sede, cidade ou herbário (revisão manual) | 148.926 | 108.988 |
| Coordenada grosseira (revisão manual) | 281.862 | 178.916 |
| Uma casa decimal | 77.112 | 66.447 |
| Fora do município declarado | — | 874.060 |
| Incerteza alta ou coordenada oculta | 165.296 | — |
| Reúso histórico-GPS | 126.096 | 81.302 |
| Outros (tipo excluído, identificação automática) | 135.058 | 4.127 |
| Registros mantidos | 4.922.791 | 2.656.688 |
| Eventos únicos na base integrada | 3.814.525 | 204.169 (sem duplicatas do GBIF) |
| Eventos em análise (sem algas) | 3.765.710 | 196.913 |

Leitura:
- **As exclusões se concentram.** Os 718 mil registros de sede, cidade, herbário e coordenada grosseira caem em só 141 hexágonos. Os 2,9 milhões de coordenadas atribuídas pelo município caem em 3.835 hexágonos, um ponto por município. Sem filtro, esses pontos viram falsos centros de diversidade.
- **O mapa sem filtros parece completo e enganosamente uniforme no Sudeste e no Nordeste:** 40% dos registros com coordenada saem nos filtros, e mais 1,4 milhão de eventos saem na deduplicação.
- **Riqueza observada sem e com filtros** (`scripts/mapa_riqueza_sem_com_filtros.py`; figura `riqueza_sem_com_filtros.png`; tabela dos 20 maiores falsos centros em `riqueza_sem_com_filtros_falsos_centros.csv`). Mesmo universo nos dois mapas: espécies nativas de plantas terrestres com nome aceito na FFB. Sem filtros, 326 hexágonos passam de 1.000 espécies; com filtros, 99. Em 1.649 hexágonos aparecem mais de 100 espécies só nos dados crus, e em 82 mais de 1.000. Os casos mais fortes: São José do Xingu (MT), 4.447 espécies sem filtros contra 4 com filtros (ponto revisado como grosseiro); Peixoto de Azevedo (MT), 3.719 contra 375; Tapauá (AM), 2.623 contra 0; Augusto de Lima (MG), 2.742 contra 109; Altamira (PA), 1.794 contra 2. Nas capitais (São Paulo, Rio de Janeiro, Belo Horizonte, Brasília, Manaus), a riqueza crua dobra ou triplica por causa de herbários e de coordenadas da sede. A riqueza com filtros continua sendo observada, dependente do esforço: o par serve para mostrar o erro, não como mapa de riqueza.
- **Ponto a revisar:** "fora do município declarado" (874 mil registros do speciesLink) se espalha pelo país inteiro, com mais força nos limites municipais. Parte pode ser coordenada boa com município mal declarado ou divisa recente. É o filtro mais conservador, e seu custo não foi medido.

**Natureza:** reversível. O nível é um parâmetro do script.

Teste crítico:

1. **0,7 compara sobretudo as espécies comuns.** A esse nível, a riqueza padronizada reflete a fração dominante da comunidade; diferenças entre hexágonos em espécies raras, onde estão muitas ameaçadas e endêmicas, ficam de fora. Para essas, a riqueza padronizada não é a métrica certa. Teste de sensibilidade: repetir a 0,6 e a 0,8 e ver se a ordem dos hexágonos se mantém.
2. **Coletas de herbário não são amostras ao acaso.** Coletores evitam recoletar espécies comuns e procuram as raras, o que infla os singletons, baixa a cobertura estimada e altera a riqueza extrapolada. O viés atinge toda a base; a comparação entre hexágonos é mais confiável que os valores absolutos.
3. **Os hexágonos padronizáveis não são uma amostra do país.** Concentram-se no Sudeste, no Sul, no litoral nordestino, no DF e em torno de cidades e rios da Amazônia. Um padrão de riqueza só com eles pode reproduzir o mapa do esforço. Antes de interpretar, testar a representatividade ambiental (classes do MapBiomas, relevo, clima) dos hexágonos padronizáveis em relação ao bioma.
4. **Extrapolação perto do limite é instável.** Metade dos hexágonos padronizáveis (2.742) depende de extrapolação. Os resultados devem informar se cada valor vem de rarefação ou de extrapolação (coluna `modo`).

### D11. Uso e cobertura por hexágono: MapBiomas Coleção 11, legenda até o nível 3 e perfil fisionômico (25/12/2026)

**Contexto:** o foco do GT é a perda, a dinâmica e a composição do uso com o MapBiomas. A grade de 40.000 ha (D5) recebe métricas agregadas por hexágono; ponto de ocorrência não é cruzado com pixel (D4).

**Decisão (Mario):**
1. Só a **Coleção 11** (1985–2025, 30 m). Nenhuma série mistura coleções.
2. Legenda **agregada nos níveis 1, 2 e 3**, com cada nível separado nos resultados. O nível 3 só existe na agricultura (lavoura temporária e perene); o nível 4 (culturas) fica fora.
3. **Perfil de cada hexágono pela composição da vegetação natural**, em três grupos: florestal (F: 3, 6, 5, 49), savânica (S: 4, 7) e campestre e arbustiva (C: 12, 77, 11, 84, 50, 32, 29).
4. **Perfil composto (25/12/2026):** além do grupo dominante, o perfil mostra a diversidade de fisionomias: código ordenado dos grupos com pelo menos 10% da nativa, tipologia ternária (puros, mosaicos de dois, mosaico triplo), número de grupos, Shannon e equitabilidade, e diversidade de classes nativas de nível 2.
5. **Estado e dinâmica da vegetação nativa:** incluir os vetores do módulo de degradação do MapBiomas (ATBD v2, beta): fragmentos e tamanho, borda e idade da borda, isolamento, morfologia, fogo, idade da vegetação secundária e, na Amazônia, distúrbio de dossel e corte seletivo. Atualização de 28/12/2026: a versão 2.1 do módulo (29/10/2026) já usa a col. 11 e o Fogo 5; o ATBD v2 é da versão anterior (col. 10.1). Usa-se o produto pronto (extração validada em 29/12/2026).
6. **Métricas de degradação (29/12/2026; substitui a lista do item 5):** entram **fogo** e **vegetação secundária**. O tamanho do fragmento fica só como descrição. **Borda não entra.** A vegetação nativa é covariável (tratamento na D10).
7. **Classe 77 (29/12/2026):** fica no grupo C e aparece também como classe separada na Caatinga.
8. **Ano das métricas de degradação (29/12/2026): 2024**, e não 2025, por ter menos ruído dos filtros temporais no fim da série. 2024 é também o último ano do período oficial da versão 2.1. 2025 fica como sensibilidade.
9. **Área mínima (30/12/2026): 400 ha** do grupo no hexágono (1% do hexágono inteiro) para usar as porcentagens de fogo e de secundária do grupo. Abaixo disso, a célula fica vazia, não zero. Aplicação [C]: a mesma regra vale para as porcentagens sobre a nativa total.

Especificação técnica (asset, tabela de legenda, métricas, execução) em `kb/mapbiomas/metricas_col11_hexagonos.md`, a partir da base de conhecimento do MapBiomas do Mario (pasta KB_MapBiomas no Google Drive, v0.11).

**Em aberto:** limiares da tipologia ternária e do código composto; separar C seco (12, 77, 29, 50) de C úmido (11, 84, 32) ou não; manter 29 e 32 na vegetação nativa (o módulo os exclui da borda, mas o código os inclui nos fragmentos); por que a 77 cresceu na Caatinga. Detalhes das métricas: [avaliação](https://claude.ai/artifact/KbjinNKkb651ssbiCreJXd) e `kb/mapbiomas/metricas_col11_hexagonos.md` §3.1.

**Natureza:** reversível. A tabela de legenda e os grupos ficam em parâmetros do script.

Teste crítico:

1. **O agrupamento F/S/C não é o nível 1 do MapBiomas.** No MapBiomas a savana está dentro de "Floresta". Quem comparar nossos números de nível 1 com o perfil fisionômico vai ver "Floresta" maior que F. Os resultados precisam trazer as duas leituras, com essa explicação.
2. **O grupo C não é homogêneo entre biomas.** A classe 77 só existe na Caatinga, e o afloramento rochoso (29) voltou a incluir campo e cerrado rupestre. Um mesmo pC significa fisionomias diferentes na Caatinga e no Espinhaço. Comparar o perfil dentro de cada bioma, não entre biomas.
3. **A perda de S e C é mais incerta que a de F.** A pastagem tem omissão de 25% no início da série e 12% nos anos recentes, confundida com formação florestal e savânica; a acurácia de nível 2 no Cerrado é de 79,9%. Mapas de perda por fisionomia devem vir com essa ressalva, e as transições lentas (campo↔savana) não se justificam pela acurácia oficial.
4. **Mosaico de Usos (21) decide parte da perda.** Na col. 10, 42,8% dos pontos de 21 eram vegetação natural em 2023. Toda métrica de perda sai com 21 como uso e como incerto.
6. **Diversidade de fisionomias depende da legenda, não só da paisagem.** Um hexágono "FSC" na Amazônia pode ser floresta com savana arborizada classificada como floresta e campinarana como campo; no Cerrado, o mesmo código descreve outra coisa. A diversidade de fisionomias compara bem dentro de um bioma; entre biomas, só com a Tabela 1 do ATBD de degradação ao lado.
7. **Vetores de degradação em outra coleção.** **Superado em 28/12/2026:** a versão 2.1 usa a LULC col. 11 e o Fogo 5. O risco atual é outro: o método da 2.1 ainda não tem ATBD, e o módulo soma a classe 77 à savana, enquanto a D11 a põe em C. Os produtos da 10.1 continuam não podendo ser combinados com a col. 11.
5. **Camada de biomas desatualizada em relação ao MapBiomas.** A D10 usou o IBGE 2019; o MapBiomas usa o IBGE 2025. **Resolvido em 28/12/2026:** a camada de 2025 está na grade; só 76 hexágonos trocam de bioma dominante, todos entre Cerrado e Mata Atlântica.

8. **Sem borda, parte da configuração da paisagem fica fora da análise (item 6 da decisão).** A favor da escolha: a borda repete muito a % de nativa e acompanha estradas, que também facilitam a coleta. O custo varia por bioma. Em 2024, nativa, fogo e secundária explicam 89% da variação (em postos) da borda na Amazônia, 81% na Caatinga, 82% no Cerrado e 76% no Pantanal, mas só 51% na Mata Atlântica e 48% no Pampa. Nesses dois, não afirmar que o modelo controla fragmentação; um revisor pode pedir a borda como sensibilidade. Os valores a 30, 150 e 300 m estão extraídos, então a decisão é reversível sem nova rodada.
9. **Secundária e nativa não são independentes.** A secundária é parte da nativa, e as duas entram juntas. Fator de inflação da variância (em postos, 2024) de até 2,5 fora da Amazônia; na Amazônia, 4,9 para secundária e 3,8 para nativa. Lá, interpretar os coeficientes com cautela.
10. **Fogo não significa o mesmo em todo grupo.** Em F, conta como exposição à degradação; em S e C, descreve o regime. Manter F separado de S e C, e a 77 separada na Caatinga.

11. **2024 reduz o efeito do fim da série, mas não o elimina (item 8 da decisão).** Nas tabelas 11.1a, a secundária com 1 ano de idade cai 37% de 2024 para 2025 no país (1,33 para 0,84 Mha), 70% no Cerrado e 61% na Mata Atlântica, e zera no Pantanal. Isso apoia a escolha. Na Amazônia, porém, a queda grande já vem de 2022 para 2023 (0,33 para 0,17 Mha), e 2024 continua baixo (0,20): a secundária recente de lá pode estar subestimada também em 2024. A Caatinga vai no sentido contrário, com alta de 52% em 2025. Os números não separam filtro de mudança real. Efeito prático pequeno: a ordem dos hexágonos em 2024 e 2025 é quase a mesma (Spearman ≥ 0,988). Script: `degradacao/teste/fim_da_serie.py`.

12. **O corte de 400 ha tira muitos hexágonos e pouca área (item 9 da decisão).** Em 2024, o campo perde 65% dos hexágonos onde ocorre na Amazônia, 51% na Mata Atlântica e 38% no Cerrado, mas só 2% a 4% da área. A classe 77 perde 54 de 149 hexágonos e 1,1% da área. O caso mais fraco é o campo sem a 77 na Caatinga: ficam 135 de 892 hexágonos e saem 12% da área.
13. **O corte não é neutro para o campo.** Hexágonos com pouco campo têm mais campo secundário. Na Mata Atlântica, a mediana de secundária do campo é 52% com corte de 200 ha, 47% com 400 e 39% com 800; no campo sem a 77 da Caatinga, a mediana de queimas é 0,07, 0,11 e 0,13. Floresta e savana quase não mudam (secundária, até 1 ponto). Resultados de campo devem sair também com 200 e 800 ha. A favor do corte: abaixo de 100 ha, a secundária da floresta muda até 22 pontos de 2024 para 2025 (percentil 95); entre 400 e 800 ha, 1,9.
14. **Vazio não é zero.** Um modelo com as colunas dos três grupos juntas descartaria todo hexágono sem um deles. Modelar por grupo, ou usar as porcentagens sobre a nativa total. Script: `degradacao/teste/area_minima_grupo.py`.

### D12. Cópias da mesma coleta retiradas da base integrada: base _6, regra estrita (29/12/2026)

**Decisão (Mario, 29/12/2026):** a base de ocorrências válida passa a ser a **_6** (`familias_especies/base_6/ocorrencias_flora_integrada_6.parquet`, sha256 `1f654286…`). Ela é a _5 sem 521.134 eventos do GBIF que são duplicatas de herbário da mesma coleta. A _5 fica intacta, só como histórico.

**Problema:** a preparação do GBIF monta o evento com o nome do coletor por extenso. A mesma coleta, publicada por dois herbários com o coletor escrito de outra forma, contava como dois eventos. Isso transforma espécies de um evento em espécies de dois, o que infla a cobertura amostral e o número de hexágonos padronizáveis (D10).

**Regra estrita:** é cópia o evento com mesmo nome aceito, mesmo número de coleta, mesmo ano e um sobrenome de coletor em comum, **e** com a mesma data completa, no mesmo hexágono e a até 1 km. As 129.969 suspeitas que só cumprem a primeira parte ficam na base e estão em `copias_a_revisar.parquet`.

| Medida | _5 | _6 |
|---|---|---|
| Eventos na base | 4.018.694 | 3.497.560 |
| Eventos de nativas em análise | 2.971.965 | 2.472.372 |
| Hexágonos com dados de nativas | 16.944 | 16.944 |
| Hexágonos padronizáveis a 0,7 | 5.552 | 3.186 |

Nenhuma espécie e nenhum hexágono saiu da base. Dos padronizáveis, 3.170 continuam, 2.382 deixam de ser e 16 passam a ser.

**Natureza:** reversível. A _6 é regerada por `familias_especies/scripts/gerar_base_6.py`.

Teste crítico:

1. **A correção é parcial, e 3.186 ainda pode ser alto.** Só 2.394.965 dos 3.814.525 eventos do GBIF têm número, coletor e ano para o teste. Os outros 1,42 milhão e os 204 mil do speciesLink (a base não guarda o coletor) não foram testados.
2. **A regra ampla daria 2.820 padronizáveis.** A diferença de 366 hexágonos é a incerteza da escolha da regra, sem contar o que não pôde ser testado.
3. **A precisão foi pouco conferida.** Os 60 pares sorteados e lidos pareciam a mesma coleta, mas a leitura foi feita pelo Claude, não por um botânico. Zero erro em 60 ainda admite até cerca de 5% de erro.
4. **Uma duplicata tem uso legítimo.** Ela prova que há material em outro herbário e pode ter identificação diferente. Pares com nomes aceitos diferentes não são detectados pela regra e continuam contando duas vezes.
5. **Tirar cópias não torna os eventos independentes.** Coletas da mesma expedição seguem agregadas, e a cobertura de Chao supõe amostragem aleatória.
6. **A correção foi feita depois, não na origem.** `preparar_ocorrencias_gbif.py` continua com a chave antiga. Quem refizer a base do zero precisa rodar também `medir_duplicacao_coletas.py` e `gerar_base_6.py`. O mesmo script escolhe a primeira cópia do evento antes dos filtros de qualidade, e pode perder um evento cuja outra cópia passaria; efeito não medido.

### D13. Oito classes de coleta e perda, 1985–2025: "sem registro" é zero evento (30/12/2026)

**Decisão (Mario, 30/12/2026):** nas oito classes que cruzam a época da coleta com a trajetória da vegetação nativa, "sem registro" quer dizer **zero evento** de espécie nativa em análise na base _6, no período de cada classe. As classes e a redação também foram aceitas por ele.

**Ao lado, como sensibilidade:** a variante que aceita até 4 eventos. Foi sugestão do Claude no post a que o Mario respondeu "sim, sem registro é zero evento"; ele não a citou.

**Sem decisão:** 50% de nativa para potencial, cobertura de 0,7 para "bem amostrado" nesta análise, e queda de 10% desde 2000 na classe 8. O corte de perda foi decidido na D14.

Os números das duas variantes, já com a definição de perda atual, estão na D14.

**Natureza:** reversível; o script gera as duas versões. Detalhe: `kb/grade/vazios_conhecimento.md`. Script: `vazios/scripts/coleta_e_perda_1985_2025.py`.

Teste crítico:

1. **A favor:** zero dispensa escolher um número e é fácil de conferir.
2. **Contra: um registro isolado decide a classe.** 1.731 hexágonos têm um único evento em toda a base. Se ele estiver mal localizado ou identificado, o hexágono sai do vazio por engano. Na simulação de erro de 3 km, as classes 3, 6 e 8 encolhem de 4% a 6%.
3. **Quatro eventos também não são conhecimento.** As classes 1, 3, 6 e 8 são o recorte mais restrito, não o total do pouco conhecido. Com até 4, a 3 e a 8 mais que dobram; publicar só o zero esconderia isso.
4. **Zero depende dos filtros.** Não é "nunca coletado": 602 hexágonos sem nativa em análise têm outro registro na base, e coletas ainda não digitalizadas faltam.
5. **O padrão regional resiste.** A ordem dos domínios nas duas versões tem Spearman de 0,84 a 0,97 (classe 5 não muda).

### D14. "Perdido" é o que resta: 30% ou menos de nativa em 2024 (30/12/2026)

**Decisão (Mario, 30/12/2026):** nas oito classes (D13), um hexágono é "perdido" quando tinha mais de 30% de vegetação nativa em 1985 e tem **30% ou menos em 2024**, sobre a área terrestre. Substitui a perda de 30% ou mais em relação a 1985.

**Justificativa dele:** importa mais o que sobra do que a fração perdida, e 30% se aproxima do mínimo do Código Florestal em áreas privadas (20% de RL e cerca de 10% de APP; na mensagem ele escreveu "RL" nas duas parcelas, e a leitura como APP é do Claude). A água já está fora do denominador (`terrestre_ha`).

**Confirmado por ele no mesmo dia: 30% para todo o país**, sem corte próprio por bioma ou para a Amazônia Legal. Ele lembrou que área urbana não entra na conta do Código e que áreas de conversão antiga também podem estar abaixo de 30%; as duas explicações foram medidas (itens 4 e 5).

**Consequências aplicadas pelo Claude por coerência:** classe 1 com 30% ou menos em 1985 (era menos de 20%); classe 7 com a mesma definição de perda; classe 8 só acima de 30%; classe 6 deixa de excluir quem perdeu muito mas ainda tem 50% ou mais; grupo à parte para perda grande que ainda não chegou ao corte.

| Classe | Hexágonos (zero evento) | Até 4 eventos (sensibilidade) | Versão anterior, perda relativa (zero) |
|---|---|---|---|
| 1 Convertido sem registro | 730 | 1.348 | 426 |
| 2 Conhecimento anterior a 1985 | 9.464 | 4.517 | 9.464 |
| 3 Perdido sem registro | 285 | 786 | 1.024 |
| 4 Primeiros registros em 1985–1999 | 2.963 | 2.360 | 2.963 |
| 5 Bem amostrado desde 2000 | 2.159 | 2.159 | 2.159 |
| 6 Vazio com potencial de coleta | 4.374 | 7.221 | 4.091 |
| 7 Registrado antes da perda | 1.153 | 557 | 3.128 |
| 8 Vazio em conversão | 1.078 | 2.308 | 1.215 |
| À parte: perda de 30% ou mais, sem coleta, ainda acima de 30% | 722 | 1.543 | – |

**Natureza:** reversível; versão anterior em `vazios/historico_perda_relativa/`. Scripts: `vazios/scripts/coleta_e_perda_1985_2025.py` e `versao_restante.py`.

Teste crítico:

1. **A favor:** mede o estado final e separa as classes 3 e 8, que antes tinham 821 hexágonos em comum. Na versão anterior, 350 dos 1.024 "perdidos" ainda tinham mais de 50% de nativa.
2. **O paralelo legal não vale na Amazônia Legal.** O art. 12 da Lei 12.651/2012 pede 80% em floresta, 35% em cerrado e 20% em campos gerais; fora dela, 20%. Dos 285 da classe 3, 169 estão no bioma Amazônia. Ali, 794 hexágonos sem coleta cruzaram 80%, contra 169 que cruzaram 30%. O limite da Amazônia Legal não está na base.
3. **RL e APP nem sempre se somam** (art. 15 admite contar a APP na RL, sob condições).
4. **30% não é o piso observado.** Em 2024, 4.165 hexágonos (19%) têm 30% ou menos: 54% dos da Mata Atlântica e 31% dos do Cerrado; 2.283 têm menos de 20%. Conversão antiga explica parte: 1.923 dos 4.165 (46%) já estavam assim em 1985; na Mata Atlântica 84%, no Cerrado 30%, na Amazônia 3 de 691.
5. **A lei vale por imóvel, não por hexágono.** O corte é referência, não medida de cumprimento da lei. A RL é do imóvel rural (art. 12); a APP vale em zona rural ou urbana (art. 4º). Área urbana pesa pouco: sem a classe 24 no denominador, 94 dos 4.165 passam de 30%, e nenhum da classe 3 (`vazios/scripts/verificar_corte_30.py`).
6. **O corte cria um degrau.** Na classe 3 pesa pouco (3 de 285 caíram menos de 10 pontos); na 7, mais (415 de 1.153 caíram menos de 20).
7. **O estado final esconde perdas grandes.** Publicar sempre o grupo à parte.
8. **Sensibilidade:** com 20% restantes a classe 3 tem 152 hexágonos; com 40%, 440; com fim em 2025, 292.

## 4. Regras comuns de uso dos dados

1. **Lista vigente para status atual; 148/2022 só para histórico.** Para análises antes e depois, use a coluna `tipo_mudanca` dos CSVs de comparação.
2. **O asterisco tem sentidos diferentes em cada portaria:**

| Portaria | Grupo | O que `*` significa | Confiabilidade |
|---|---|---|---|
| 148/2022 | Flora e fauna | Constava na lista de 2014 | — |
| 1.783/2026 | Flora | Não constava na 148/2022 | Validada: 595/595 |
| 1.704/2026 | Fauna terrestre | Não constava na 148/2022 | Validada: 182/182 |
| 1.667/2026 | Fauna aquática | **Sem definição no texto** | Parcial: 8 novos sem asterisco |
| 1.696/2026 | Funga | Não se aplica (primeira lista) | — |

3. **Possivelmente extinta:** a 148/2022 usava `CR (PEX)`; a 1.783 e a 1.704 usam `CR (PE)`; a 1.667 e a 1.696 não usam a marcação.
4. **Nomes:** use o **nome aceito** da referência taxonômica (FFB para flora e funga) como chave e guarde o nome da portaria em coluna própria. Algumas portarias usam nomes que a FFB já trata como sinônimos (15 na flora; 1 na funga).
5. **Cruzamento pelo nome completo:** espécie e subespécie da mesma linhagem podem estar listadas com categorias diferentes.
6. **Semântica de `ameacada = nao`:** "não consta da lista oficial" (D3, item 2).

## 5. Mapa de dados e scripts

**Onde ficam os arquivos (desde 14/12/2026):** o Project guarda só a KB (`kb/`) e os scripts (`scripts/`). Os CSVs (`dados/`) foram retirados do Project por falta de espaço. Eles estão no repositório **https://github.com/barroso2501/especies** (público, branch `main`; primeiro commit com o pacote de 14/12/2026), que também tem `kb/` e `scripts/`. Todos, exceto a transcrição da funga, podem ser regenerados pelos scripts a partir das fontes primárias.

| Grupo | Arquivo de dados | Script que o gera |
|---|---|---|
| Flora: ameaçadas vigentes | `dados/lista_flora_ameacada_portaria_1783_2026.csv` | `scripts/extrair_lista_flora.py` |
| Flora: ameaçadas 2022 | `dados/lista_flora_ameacada_portaria_148_2022.csv` | `scripts/extrair_portaria_148_2022.py` |
| Flora: comparação | `dados/comparacao_flora_148_2022_vs_1783_2026.csv`, versão verificada: `..._verificada_ffb.csv` | `scripts/comparar_listas_flora.py`, `scripts/verificar_comparacao_flora_com_ffb.py` |
| Flora: universo (FFB) | `ffb_393.434_flora_nomes_aceitos.csv` (**fora do Project**, 20 MB); recorte das ameaçadas: `dados/ffb_393.434_flora_ameacadas_atributos.csv` | `scripts/processar_ffb_dwca.py` |
| Funga: ameaçadas | `dados/lista_funga_ameacada_portaria_1696_2026.csv` (transcrição) | — (transcrição manual de fontes secundárias) |
| Funga: universo (FFB) | `dados/ffb_393.434_funga_nomes_aceitos.csv` | `scripts/processar_ffb_dwca.py` |
| Flora + funga: sinônimos e cruzamento | `dados/ffb_393.434_sinonimos.csv`, `dados/cruzamento_ameacadas_x_ffb.csv` | `scripts/processar_ffb_dwca.py` |
| Fauna: ameaçadas vigentes | `dados/lista_fauna_ameacada_2026.csv` | `scripts/extrair_listas_fauna_2026.py` |
| Fauna: ameaçadas 2022 | `dados/lista_fauna_portaria_148_2022.csv` | `scripts/extrair_portaria_148_2022.py` |
| Fauna: comparação | `dados/comparacao_fauna_148_2022_vs_2026.csv` | `scripts/comparar_listas_fauna.py` |
| Ocorrências: speciesLink preparado (D8) | `specieslink_plantae_preparado.parquet` (todas as partes juntas) (fora do repositório, por tamanho) + `_resumo_uf.csv` | `scripts/baixar_specieslink.py` (roda no computador do Mario), `scripts/preparar_ocorrencias_specieslink.py` |
| Ocorrências: base integrada GBIF + speciesLink (D8, D9: colunas `grupo_ffb` e `em_analise`) | `ocorrencias_flora_integrada.parquet` (fora do repositório, por tamanho) + `_efeito_specieslink.json` | `scripts/integrar_ocorrencias_flora.py` |
| **Base integrada válida, _6** (D12), e cópias a revisar | `familias_especies/base_6/` (arquivos do projeto) | `familias_especies/scripts/medir_duplicacao_coletas.py`, depois `gerar_base_6.py` |
| D10, representatividade e teste do IFN com a _6 | `d10_base6/` (arquivos do projeto) | `d10_base6/scripts/d10_niveis_janelas.py` e os scripts de cada teste |
| Panorama por família e espécie (_6) | `familias_especies/dados/` (o da _5 está em `dados_base5/`) | `familias_especies/scripts/panorama_familias_especies.py` |
| Mapas de esforço, completude e níveis com a _6 | `d10_base6/mapas/` (arquivos do projeto) | `d10_base6/scripts/mapas_base6.py` |
| Mapas de esforço e completude da base integrada (D8, D9), da _5 (histórico) | `mapa_flora_integrada_esforco.png`, `_completude.png`, `_por_hex.parquet`, `_resumo.json` | `scripts/mapa_esforco_completude_integrada.py` |
| Hexágonos padronizáveis por cobertura (D10) | `hex_padronizaveis_cob07_todos.parquet`, `_resumo.json`, `mapa_hex_padronizaveis_cob07.png`, `hex_niveis_padronizacao_todos.parquet`, `mapa_hex_niveis_padronizacao.png` | `scripts/hex_padronizaveis_cobertura.py` |
| Biomas por hexágono e completude por bioma contra a FFB (D10) | `biomas2025_flora_hex_bioma.parquet`, `_resumo_biomas.csv`, `_completude_ffb_grupos.csv` (os `biomas_flora_*` de 24/12 estão errados) | `scripts/biomas_hexagonos_completude.py` |
| Biomas 2019 e 2025, domínio e região por hexágono (sem ocorrências) | `biomas_2025/dados/hex_biomas_2019_2025.parquet` e `.csv`, `manchas_que_mudaram.gpkg`, resumos | `scripts/biomas_hexagonos_2019_vs_2025.py`, `scripts/mapa_mudancas_biomas.py` |
| "Mapa errado": registros excluídos por motivo | `registros_excluidos_tres_mapas.png`, `_por_motivo.png`, `_funil.csv`, `_por_hex.parquet` | `scripts/mapa_registros_excluidos.py` |
| Riqueza observada sem e com filtros (falsos centros) | `riqueza_sem_com_filtros.png`, `_por_hex.parquet`, `_falsos_centros.csv` | `scripts/mapa_riqueza_sem_com_filtros.py` |
| Teste de duplicação do SinBiota no SP (D9) | `dados/ocorrencias/specieslink/teste_sinbiota_sp_*.csv` | `scripts/teste_duplicacao_sinbiota_sp.py` |
| Grade de análise (D5) | `dados/grade/hex_40k_albers.gpkg`, `.parquet`, `_parametros.json`, `_bordas_diagnostico.json` | `scripts/gerar_grade_hex_40k_albers.py`, depois `scripts/classificar_bordas_grade.py` (limites: IBGE `BR_Pais_2025.shp` e `datasets/geo-countries`, fora do repositório) |

**No GitHub desde o pull request de 30/12/2026:** as pastas `colecao11/`, `d10_base6/`, `degradacao/`, `documentacao_bases/`, `familias_especies/`, `ifn/`, `representatividade/` e `vazios/`, com os mesmos caminhos dos arquivos do projeto; `biomas_2025/` está em `dados/biomas_2025/`. Ficam fora, por ser público, as ocorrências, os brutos de terceiros e o estudo de caso de *Chresta curumbensis*; a lista com sha256 está em `ARQUIVOS_FORA_DO_REPOSITORIO.md`.

Reprodutibilidade: os CSVs das listas e da FFB podem ser regenerados a partir dos PDFs e do DwC-A, exceto a lista da funga, que é uma transcrição. As tabelas por hexágono dependem também do download do GBIF, do speciesLink e das extrações no GEE. Os hashes das fontes e as versões das ferramentas estão no cabeçalho de cada documento. Código, dados e KB estão versionados em git (repositório acima). **Regra de sincronia:** o GitHub é a fonte de verdade para `dados/`; KB e scripts existem nos dois lugares, e toda alteração deve ir para os dois.

## 6. Pendências do projeto

**Comuns**
- [ ] Obter o universo de **espécies avaliadas** (CNCFlora e SALVE, com LC, NT e DD) para comparações entre ameaçadas e não ameaçadas (D1, item 1).
- [ ] Testar se o speciesLink já atualizou o filtro `redlist` (hoje, presumido 148/2022).
- [ ] iNaturalist: rodar o download de teste do GBIF (fração oculta, urbana e acima de espécie, por espécie ameaçada) antes de decidir o uso (`kb/ocorrencias/inaturalist.md`, §12).
- [x] D4: grade de análise definida → D5 (19/12/2026).
- [ ] D4: definir o critério único de incerteza máxima para todas as fontes (com a grade de 40 mil ha, um limiar da ordem de poucos km).
- [ ] D5: avaliar se as ilhas acrescentadas (Rocas, São Pedro e São Paulo) permanecem; verificar a compatibilidade com a grade do GT.
- [ ] D5: classificar cada registro como terrestre ou marinho (pré-requisito da regra de bordas).
- [x] D5: normalização das células de borda e costa → D5, item 4 (19/12/2026).
- [ ] D4: definir a deduplicação entre portais por provedor original antes de medir a complementaridade (GBIF agrega parte do speciesLink e todo o iNaturalist de grau de pesquisa).
- [ ] D1 × GT: verificar se o GT tem acesso às categorias globais da IUCN, além dos polígonos.
- [x] D6: coordenada reutilizada → variante A, fora do mapa, com a revisão manual prevalecendo (20/12/2026).
- [x] D10: camada de biomas (IBGE 1:250.000, 2019) carregada e atribuída aos hexágonos (24/12/2026); atribuição com erro, substituída em 28/12/2026.
- [x] D10: janela temporal decidida (24/12/2026): três cortes iguais para todos os biomas (todos os anos, a partir de 1985, a partir de 2000).
- [ ] D10: decidir a estratificação por tipo de evidência.
- [ ] Avaliar o custo do filtro "fora do município declarado" do speciesLink (874 mil registros): amostra conferida à mão ou distância até o limite municipal.
  - Hipótese do Mario (24/12/2026): parte desses registros vem de municípios desmembrados depois da coleta (o rótulo traz o município de origem; a checagem usaria a malha atual). Teste proposto: (1) município atual onde o ponto cai; (2) pela evolução da divisão territorial do IBGE, verificar se o município declarado era, no ano da coleta, o de origem desse território: se sim, recuperar o registro; (3) separar os pontos a poucos km do limite do município declarado (divisa ou precisão). Antes: confirmar com o CRIA se o teste de consistência usa a malha atual ou uma malha datada. [VERIFICAR] nome, formato e cobertura temporal do produto histórico do IBGE.
- [x] D10: completude por bioma contra a lista da FFB por domínio (refeita em 28/12/2026); comparação em parte circular.
- [ ] D10: separar, nas espécies registradas fora da lista da FFB do domínio, o efeito de enclave do de erro e de lacuna da FFB. O efeito de borda foi medido em 28/12/2026: 12% dos casos.
- [x] D10: representatividade dos hexágonos padronizáveis entre domínios naturais, refeita com a base _6 (29/12/2026): Amazônia, Mata Atlântica e Pampa não representam o bioma; Pantanal inconclusivo → `kb/grade/representatividade_dominios.md`.
- [ ] D10: representatividade **dentro** dos domínios (uso e cobertura da Coleção 11, acesso, unidades de conservação). Parte feita com o IFN em 28/12/2026: com a base _6, a diferença de árvore nativa na Mata Atlântica deixa de ser conclusiva → `kb/ocorrencias/ifn_teste_vies.md`.
- [ ] D11: decidir limiares do perfil composto, divisão do grupo C, 29 e 32 na nativa.
- [x] D11: camada de biomas do IBGE 2025 atribuída à grade (28/12/2026) → `kb/grade/biomas_2025_hexagonos.md`.
- [x] D10: tabela por bioma recalculada com o script corrigido e os biomas de 2025 (28/12/2026).
- [x] D10/D11: domínios naturais do IBGE entram no modelo de riqueza, com a versão sem domínios ao lado (Mario, 30/12/2026).
- [ ] D10/D11: decidir se os domínios entram também como estrato em outras análises e resumos.
- [ ] D11: obter o ATBD da versão 2.1 do módulo de degradação (col. 11), ainda não publicado em 28/12/2026. O ATBD v2 é da versão anterior. Perguntas para a equipe na avaliação → `kb/mapbiomas/metricas_col11_hexagonos.md` §3.1.
- [x] D11: assets do módulo 2.1 (col. 11) abrem no GEE do Mario (29/12/2026).
- [x] D11: `degradacao/scripts/degradacao_por_hexagono.js` rodou em modo teste e passou na conferência (29/12/2026) → `kb/mapbiomas/metricas_col11_hexagonos.md` §3.1.
- [x] D11: o mesmo script rodou para o país e bate com as tabelas 11.1a (29/12/2026) → `kb/mapbiomas/metricas_col11_hexagonos.md` §3.1.
- [x] D11: métricas de degradação decididas (29/12/2026): fogo e vegetação secundária; fragmento só como descrição; sem borda; 77 em C e separada na Caatinga.
- [x] D11: fogo e secundária só da 77 extraídos e conferidos (29/12/2026); tabela final em `degradacao/dados/metricas_degradacao_d11.csv` → `kb/mapbiomas/metricas_col11_hexagonos.md` §3.1.
- [ ] D11: explicar o aumento da área da 77 na Caatinga (0,37 para 0,60 Mha, 1985–2024) com a tabela de transições.
- [x] D11: escrever o script GEE (área por classe e ano; transições; trajetória e estabilidade), em JavaScript (28/12/2026) → `kb/mapbiomas/metricas_col11_hexagonos.md`, seção 5.
- [x] D11: script rodado no GEE para o país em 1985, 2000 e 2025, conferido (29/12/2026) → `kb/grade/vies_cobertura_nativa.md`, seção 1. Faltam série anual, transições, trajetória e pontos do IFN.
- [x] D10: comparação da cobertura nativa entre padronizáveis e não padronizáveis (29/12/2026): menos nativa na Amazônia, mais na Mata Atlântica; sem diferença detectada nos demais → `kb/grade/vies_cobertura_nativa.md`.
- [x] D10: desvio de cobertura tratado com a nativa como covariável (Mario, 29/12/2026) → D10.
- [x] D10: `area_classes_2024` rodado (Mario) e perfil, teste de viés e diagnóstico refeitos com 2024 (30/12/2026): mesmas conclusões → `kb/grade/vies_cobertura_nativa.md`.
- [x] D10: forma do modelo de riqueza definida (esforço e domínios, Mario) e modelo ajustado (30/12/2026) → `kb/grade/modelo_riqueza.md`.
- [x] D10: relevo e clima testados no modelo de riqueza (30/12/2026): nenhuma associação robusta com a nativa → `kb/grade/modelo_riqueza.md`.
- [x] D10: corte de 0,7 mantido com a base _6 (Mario, 29/12/2026).
- [ ] D12: revisar as 129.969 cópias suspeitas; conferir uma amostra das retiradas com um botânico.
- [ ] D12: testar cópias no speciesLink (guardar o coletor na preparação) e nos eventos sem número de coleta.
- [ ] D12: corrigir a chave de evento em `preparar_ocorrencias_gbif.py`.
- [x] D13: "sem registro" = zero evento nas oito classes (Mario, 30/12/2026) → `kb/grade/vazios_conhecimento.md`.
- [x] D14: "perdido" = 30% ou menos de nativa em 2024 (Mario, 30/12/2026).
- [ ] D13/D14: decidir os demais cortes das oito classes (50% para potencial, cobertura de 0,7, queda de 10% na classe 8).
- [x] D12: mapas de esforço, completude e níveis refeitos com a _6 (29/12/2026) → `d10_base6/mapas/`.
- [ ] D8: conferir à mão uma amostra do casamento por evento; começar pelas coleções grandes que publicam nas duas redes.
- [x] D9: teste de duplicação do SinBiota no SP feito (24/12/2026): duplicação provável.
- [x] D8: chave 4 tolerante aplicada (24/12/2026).
- [x] Versionar dados e scripts em git → https://github.com/barroso2501/especies (14/12/2026).
- [x] Licença e atribuição da Flora e Funga do Brasil no repositório (`LICENSE`, `LICENSE-DATA`).
- [ ] Definir a licença das tabelas derivadas do MapBiomas (o site informa CC BY-SA) e do MERIT DEM (CC BY-NC ou ODbL), incompatíveis com declarar tudo CC BY 4.0 (pull request de 30/12/2026).

**Flora**
- [ ] Verificar no CNCFlora as 61 saídas que a FFB indica como reais, entre elas *Ocotea porosa*, *O. odorifera* e *O. catharinensis*.
- [ ] Resolver o conflito *Barbacenia squamata* (CR e EN herdadas de dois sinônimos).
- [x] Algas (5.106 espécies na FFB): ficam como registros, fora das análises (D9, 24/12/2026).

**Funga**
- [ ] Conferir a lista de 24 espécies no PDF certificado do DOU.
- [ ] Decidir se Myxomycota e Oomycota (*lato sensu*) entram nas contagens.

**Fauna**
- [ ] **Escolher e carregar uma referência taxonômica da fauna**, para que a fauna tenha um universo de espécies como flora e funga (D3, item 1).
- [ ] Verificar no SALVE/ICMBio as saídas relevantes para o Cerrado (*Lycalopex vetulus*, *Leopardus colocolo*, *Thalpomys cerradensis* e outras).
- [ ] Obter a marcação de possivelmente extinta para a lista aquática.
- [ ] Levantar os Planos de Recuperação (Portaria 1.666) com restrições espaciais.
