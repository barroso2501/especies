---
titulo: Ocorrências — iNaturalist (via GBIF)
grupo: OCORRÊNCIAS (flora, funga e fauna)
visao_geral: kb/especies_ameacadas.md
projeto: Espécies Ameaçadas (integração ocorrências × MapBiomas)
fonte_principal: https://help.inaturalist.org/en/support/solutions
fontes_complementares:
  - https://help.inaturalist.org/support/solutions/articles/151000169936 (Data Quality Assessment e Research Grade)
  - https://help.inaturalist.org/en/support/solutions/articles/151000170240 (voto automático "não selvagem")
  - https://help.inaturalist.org/en/support/solutions/articles/151000170346 (o que vai para o GBIF)
  - https://help.inaturalist.org/en/support/solutions/articles/151000233080-how-does-inaturalist-protect-the-locations-of-sensitive-species-
  - https://help.inaturalist.org/support/solutions/articles/151000169938 (geoprivacidade)
  - https://help.inaturalist.org/en/support/solutions/articles/151000170343-how-can-i-access-the-hidden-coordinates-of-sensitive-species-
  - https://help.inaturalist.org/en/support/solutions/articles/151000170342-how-can-i-download-data-from-inaturalist-
  - https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7 (dataset no GBIF, DOI 10.15468/ab3s5x)
  - https://data-blog.gbif.org/post/gbif-occurrence-license-processing/
  - https://biologiavegetal.com.br/flora-no-inaturalist/ (Observatório da flora e funga no iNaturalist)
consultado_em: 2026-12-15
atualizado_em: 2026-12-15 (decisão D4: só registros sem coordenada oculta, diagnóstico de viés; simulação ocultas × grade em §4.5)
status: rascunho inicial — documentação de ajuda lida via extração automática; nenhuma chamada a dados feita; itens [VERIFICAR] pendentes
---

# iNaturalist como fonte de ocorrências

## 0. Resumo para decisão

- **Uso decidido (D4, 15/12/2026, `kb/especies_ameacadas.md`):** só registros **sem coordenada oculta**, para **diagnóstico de viés**: onde está a informação, de que fonte e com que complementaridade com speciesLink e coleções. Detecção em escala regional, sem cruzamento por pixel e sem conversão em polígonos. Registros ocultos são excluídos, mas **contados por táxon** para manter a lacuna visível.
- Hipótese a testar: o iNaturalist traz registros recentes e de ambientes pouco amostrados pelas coleções, como o urbano. Isso deve variar por grupo. Na flora, o registro urbano tende a ser de planta cultivada (§3).
- **Fonte de acesso:** download do GBIF do dataset *iNaturalist Research-grade Observations* (DOI citável; recomendado pelo próprio iNaturalist).
- **Problema central:** a ocultação de coordenadas (0,2° × 0,2°) recai preferencialmente sobre espécies sensíveis, que se sobrepõem às ameaçadas. Isso gera um viés **dirigido**, não aleatório, contra exatamente o recorte de interesse do projeto.

Níveis de evidência neste documento: **[DOC]** = documentação oficial lida em 15/12/2026; **[FÓRUM]** = relato de usuários/curadores, não oficial; **[INFERÊNCIA]** = raciocínio meu sobre implicações; **[VERIFICAR]** = precisa de checagem com dados reais.

## 1. O que é

- Plataforma de ciência cidadã (observações com foto ou som, data e local). Identificação por consenso da comunidade, não por especialista.
- Diferente do speciesLink (majoritariamente coleções biológicas): aqui a unidade é a **observação fotográfica**, sem espécime-testemunho.

## 2. Graus de qualidade [DOC]

**Observação verificável** = tem data, coordenadas, foto ou som, e não é organismo em cativeiro ou cultivado (nem humano). Verificáveis começam como *Needs ID*.

**Research Grade (RG)** quando:
- mais de 2/3 dos identificadores concordam num táxon em nível de espécie ou inferior, e o táxon da comunidade coincide com o da observação; ou
- a comunidade concorda num táxon entre família e espécie e vota que não dá para melhorar.
- Volta a *Needs ID* se a ID da comunidade subir acima de espécie.

**Rebaixa para Casual** (Data Quality Assessment), entre outros: data imprecisa; local claramente errado; organismo não selvagem/naturalizado; sem evidência do organismo; evidência com mais de ~100 anos; mais de um sujeito; imagem alterada por IA.

**Implicações para o projeto**
- **"Local impreciso" não filtra imprecisão posicional.** O próprio DQA orienta a não votar "não" por círculo de precisão grande; o voto é só para local claramente errado. Precisão posicional tem de ser filtrada por campo (`coordinateUncertaintyInMeters`), não pelo grau. [DOC + INFERÊNCIA]
- **RG pode estar acima de espécie** (gênero, família). No GBIF isso aparece com `taxonRank` acima de espécie; filtrar. [DOC + INFERÊNCIA]
- **"Complexo de espécies"** do iNaturalist: há relato de que o GBIF não interpreta esse nível e o atribui à espécie nominal. [FÓRUM — VERIFICAR]

## 3. Cultivadas [DOC + INFERÊNCIA]

- Cultivado/cativo é marcado pela comunidade (inclusive o observador) e exclui do RG.
- Há voto **automático** "não selvagem": se, para o mesmo táxon (gênero ou abaixo), no menor local administrativo disponível, houver ≥10 observações e ≥80% delas marcadas como não selvagens. O próprio iNaturalist reconhece que isso gera votos incorretos (plantas escapadas, gêneros com muitas cultivadas). [DOC]
- **Erro nos dois sentidos** [INFERÊNCIA]: (a) cultivadas não marcadas entram no RG — arborização urbana, jardins, plantios (ipês, palmeiras, espécies ornamentais nativas); (b) indivíduos espontâneos de espécies muito plantadas podem ser excluídos pelo voto automático.
- **Efeito no cruzamento com MapBiomas:** (a) infla a associação com Área Urbanizada e mosaicos de uso. Para espécies nativas ornamentais ameaçadas (ex.: algumas Arecaceae, *Paubrasilia echinata*), o efeito pode dominar o sinal. [INFERÊNCIA — VERIFICAR com dados]

## 4. Coordenadas ocultas (geoprivacidade)

### 4.1 Mecanismo [DOC]

- **Obscured:** a posição pública é um ponto aleatório dentro de um retângulo de 0,2° × 0,2° que contém a posição real (~500 km² no equador). A precisão posicional pública é aumentada para a diagonal dessa célula.
- **Private:** nenhuma coordenada pública.
- Duas origens: (a) **geoprivacidade do observador** (escolha individual, qualquer espécie); (b) **geoprivacidade do táxon**, automática para espécies cuja divulgação do local é considerada ameaça (coleta ilegal, perturbação).
- Táxons podem ter vários status de conservação, globais ou associados a um lugar; a comunidade sinaliza, e curadores e organizações colaboradoras decidem.

### 4.2 Critério mudou [DOC + FÓRUM]

- Regra antiga (amplamente citada): ocultar automaticamente todo táxon **NT ou pior** na IUCN, mais os indicados por outras autoridades. [FÓRUM]
- Texto atual da ajuda: ocultação automática quando a **divulgação do local** é ameaça. [DOC]
- **Não sabemos** quais espécies das portarias 1.783/2026, 1.696/2026, 1.704/2026 e 1.667/2026 têm status cadastrado no iNaturalist, nem se as portarias brasileiras foram carregadas como autoridade. [VERIFICAR]
- **Consequência:** a ocultação no Brasil **não é função da categoria** da lista nacional. Uma CR pode vir aberta e uma espécie não listada pode vir oculta. Filtrar por campo, nunca por categoria. [INFERÊNCIA]

### 4.3 No GBIF

- As coordenadas deslocadas vão para o GBIF. [FÓRUM, consistente com a DOC]
- Filtro proposto: excluir registros com `coordinateUncertaintyInMeters` acima de ~20 000 m, que seria o sinal de ocultação (a diagonal da célula de 0,2° é ~31 km no equador). Esse limiar é o usado pela ferramenta RARECAT (NatureServe) para exportações do iNaturalist. [VERIFICAR no GBIF: valor exato do campo, uso de `informationWithheld` e de flags do GBIF]
- Ocultação por escolha do observador também gera ~0,2°: o filtro não distingue as duas origens. Para o projeto, isso é indiferente — ambas são inutilizáveis a 30 m. [INFERÊNCIA]

### 4.4 Acesso às coordenadas reais [DOC]

Só três caminhos, todos individuais:
1. projeto tradicional ou de coleção com "confiança" ativada, em que cada observador adere e autoriza os curadores; as coordenadas aparecem em `private_latitude`/`private_longitude` no CSV;
2. o observador marca você como pessoa de confiança;
3. curadores retiram a ocultação automática do táxon (com consulta à comunidade).

**Não há via institucional, por GBIF ou por nó nacional** descrita na ajuda. Para análise nacional, as coordenadas reais das espécies ocultadas estão fora de alcance na prática. [DOC + INFERÊNCIA]

Pendente: a ajuda cita um artigo sobre a rede iNaturalist e sites afiliados, sem conteúdo lido. Não sei se existe site afiliado brasileiro com acesso diferenciado. [VERIFICAR]

### 4.5 Ocultas × grade de análise (simulação, 15/12/2026)

Simulação de 400 mil registros por latitude (−5° a −30°), com o ponto público sorteado na célula de 0,2°. Fração que cai no mesmo hexágono do ponto real:

| Hexágono | Lado | Mesmo hexágono |
|---|---|---|
| 400 km² (40 mil ha) | 12,4 km | 40–43% |
| 1.000 km² | 19,6 km | 60–63% |
| 2.500 km² | 31,0 km | 73–75% |

Script: `scripts/simular_ocultacao_grade_hex.py` (projeção local aproximada, grade não alinhada à real). Com a D4, que exclui as ocultas, o resultado deixa de restringir a grade. Fica registrado caso a D4 seja revista.

## 5. Envio ao GBIF e licenças [DOC]

- Vão ao GBIF: observações **Research Grade** com licença de **dados da observação** CC0, CC BY ou CC BY-NC (a licença da foto não importa).
- Export semanal; o GBIF tenta a ingestão semanalmente.
- Licença padrão de conta nova: CC BY-NC. Observações com licenças mais restritivas ou "todos os direitos reservados" **não** vão ao GBIF → o GBIF não é o iNaturalist RG completo. [DOC + artigo em preprint]
- O GBIF passou a processar licença **por registro** (antes, todo o dataset era CC BY-NC). [DOC GBIF — data da mudança VERIFICAR]
- **Uso não comercial:** parte dos registros é CC BY-NC. Para produtos institucionais, verificar se algum uso pode ser interpretado como comercial; se houver dúvida, filtrar para CC0 + CC BY. [INFERÊNCIA]
- Registros que deixam de ser RG saem do dataset na ingestão seguinte → **downloads em datas diferentes não são iguais**. Guardar o download com DOI e data. [FÓRUM, consistente com a DOC]

## 6. Acesso aos dados

| Via | Uso no projeto |
|---|---|
| **Download GBIF** (dataset `50c9509d-22c7-4a22-a47d-8c48425ef4a7`, DOI 10.15468/ab3s5x) | **Preferida.** DOI por download, reprodutível, filtros por país, táxon, licença, incerteza. |
| Export do site (CSV) | Exploração; inclui `private_*` só quando houver permissão. Limites de volume não documentados na página lida. [VERIFICAR] |
| API do iNaturalist | Não documentada na central de ajuda lida. Útil para consultar status e geoprivacidade **por táxon** (para a pendência do §4.2). [VERIFICAR] |
| SiBBr | Hospeda cópia do mesmo dataset (`dr1058`). **Não somar** com o GBIF: seria duplicação. [VERIFICAR versão e data] |

## 7. Taxonomia

- Backbone do iNaturalist segue majoritariamente o POWO para plantas; difere da FFB. [FÓRUM + Observatório]
- Regra da KB vale aqui: chave = **nome aceito da FFB**; nome do iNaturalist/GBIF em coluna própria; casamento via tabela de sinônimos (`dados/ffb_393.434_sinonimos.csv`).
- No download do GBIF o nome vem reinterpretado pelo **backbone do GBIF**, não pelo do iNaturalist. Casar o `verbatimScientificName` e o `scientificName` com a FFB e registrar qual dos dois casou. [INFERÊNCIA]

## 8. Vieses (presença-only)

- **Esforço amostral** concentrado em cidades, estradas e áreas turísticas, em padrão **diferente** do viés de herbário do speciesLink. Combinar as fontes **soma** dois vieses distintos, não corrige nenhum. [INFERÊNCIA, coerente com a literatura geral sobre ciência cidadã]
- **Vistosidade:** espécies grandes, floridas ou carismáticas sobre-representadas; grupos de identificação difícil (Poaceae, Cyperaceae, Myrtaceae, Melastomataceae) sub-representados ou presos acima de espécie. [INFERÊNCIA]
- **Identificação** por consenso; erros correlacionados com sugestões da visão computacional são um risco conhecido. [INFERÊNCIA — sem quantificação para a flora brasileira]
- **Temporal:** registros concentrados após ~2015. Bom para cruzar com anos recentes do MapBiomas, inútil para séries longas. [INFERÊNCIA — VERIFICAR distribuição]

## 9. Duplicação ao combinar com speciesLink

- O GBIF agrega parte do speciesLink, e o speciesLink pode incluir observações. Antes de combinar, decidir uma fonte por registro e deduplicar por coordenada + data + táxon. [VERIFICAR se o speciesLink inclui dados do iNaturalist]

## 10. Referência externa: Observatório da flora e funga no iNaturalist

- Painel de André Benedito (biologiavegetal.com.br), publicado em 14/12/2026, atualização semanal.
- Compara registros de plantas e fungos no Brasil com a FFB; permite trocar a taxonomia (POWO ou FFB); mostra famílias com mais espécies sem registro.
- **Útil como referência de método** (cobertura do universo FFB, reconciliação POWO → FFB).
- **Não utilizável como fonte de dados:** não informa fonte, licença, data de corte, nem tem código ou dados para baixar; não trata coordenadas ocultas nem espécies ameaçadas.

## 11. Teste crítico do uso candidato original (antes da D4; o teste da decisão está na D4)

1. **O que um revisor atacaria:** usar RG como se fosse ocorrência validada para análise de habitat de ameaçadas. A combinação ocultação + cultivadas + vistosidade enviesa justamente as espécies de interesse. Resposta: restringir o iNaturalist a cobertura e a espécies abertas, e **reportar a fração descartada por espécie**.
2. **Viés de sobrevivência no filtro:** descartar ocultas deixa no conjunto as ameaçadas *não* consideradas sensíveis — tipicamente as mais comuns ou menos visadas. Qualquer comparação "ameaçadas vs. não listadas" com o iNaturalist herda esse viés. [INFERÊNCIA]
3. **Cobertura ≠ ausência:** "sem registro no iNaturalist" não é ausência nem raridade; é ausência de observador + identificador. Nunca usar como indicador de raridade.
4. **Alternativa não testada:** pedir a curadores ou a projetos de conservação existentes acesso a coordenadas reais de um subconjunto pequeno de espécies-foco. Viável só para poucas espécies.

## 12. Pendências

- [ ] Download GBIF de teste: Brasil, RG. Medir, por táxon: (a) fração oculta (incerteza > 20 km), que é excluída e contada (D4); (b) fração com `taxonRank` acima de espécie; (c) na flora, fração de registros em células urbanas que são de espécies nativas do bioma segundo a FFB (teste da hipótese urbana).
- [ ] Verificar valores reais de `coordinateUncertaintyInMeters` e `informationWithheld` em registros ocultos no GBIF.
- [ ] Consultar via API do iNaturalist, por táxon, o status e a geoprivacidade das espécies das portarias (§4.2).
- [ ] Verificar se há site afiliado brasileiro do iNaturalist e o que ele acessa.
- [ ] Verificar se o speciesLink inclui registros do iNaturalist (duplicação).
- [ ] Definir o filtro de licença para produtos institucionais (CC BY-NC sim ou não).
