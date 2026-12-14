---
titulo: Espécies brasileiras e espécies ameaçadas — visão geral da base de conhecimento
projeto: Espécies Ameaçadas (integração de informações espaciais de espécies com o MapBiomas)
escopo: conhecimento sobre espécies brasileiras (flora, funga e fauna), com destaque para as ameaçadas e sem excluir as não ameaçadas
atualizado_em: 2026-12-14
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

Reprodutibilidade: todos os CSVs podem ser regenerados a partir dos PDFs e do DwC-A, exceto a lista da funga, que é uma transcrição. Os hashes das fontes e as versões das ferramentas estão no cabeçalho de cada documento. **Falta versionar em git.**

## 6. Pendências do projeto

**Comuns**
- [ ] Obter o universo de **espécies avaliadas** (CNCFlora e SALVE, com LC, NT e DD) para comparações entre ameaçadas e não ameaçadas (D1, item 1).
- [ ] Testar se o speciesLink já atualizou o filtro `redlist` (hoje, presumido 148/2022).
- [ ] Versionar dados e scripts em git.

**Flora**
- [ ] Verificar no CNCFlora as 61 saídas que a FFB indica como reais, entre elas *Ocotea porosa*, *O. odorifera* e *O. catharinensis*.
- [ ] Resolver o conflito *Barbacenia squamata* (CR e EN herdadas de dois sinônimos).
- [ ] Decidir se as algas (5.106 espécies na FFB) entram no escopo "flora".

**Funga**
- [ ] Conferir a lista de 24 espécies no PDF certificado do DOU.
- [ ] Decidir se Myxomycota e Oomycota (*lato sensu*) entram nas contagens.

**Fauna**
- [ ] **Escolher e carregar uma referência taxonômica da fauna**, para que a fauna tenha um universo de espécies como flora e funga (D3, item 1).
- [ ] Verificar no SALVE/ICMBio as saídas relevantes para o Cerrado (*Lycalopex vetulus*, *Leopardus colocolo*, *Thalpomys cerradensis* e outras).
- [ ] Obter a marcação de possivelmente extinta para a lista aquática.
- [ ] Levantar os Planos de Recuperação (Portaria 1.666) com restrições espaciais.
