---
titulo: Flora — Lista Nacional Oficial da Flora Ameaçada vigente (Portaria GM/MMA nº 1.783/2026)
grupo: FLORA
visao_geral: kb/especies_ameacadas.md
projeto: Espécies Ameaçadas (integração ocorrências × MapBiomas)
fonte: DOU 28/10/2026, ed. 204, seção 1, p. 55 (PDF fornecido por Mario)
sha256_pdf: 4fd97720536a46fa704beef85674d4b92e35d70b042f05590d97a3e91671ef89
arquivos_derivados:
  - dados/lista_flora_ameacada_portaria_1783_2026.csv
  - scripts/extrair_lista_flora.py
criado_em: 2026-12-14
status: extração validada (contagem e sequência); comparada com a 148/2022; nomes reconciliados com a FFB v393.434 (14/12/2026)
---

# Flora: lista vigente (Portaria GM/MMA nº 1.783/2026)

> Documento do grupo **Flora**. O quadro normativo geral, as decisões do projeto e as regras comuns estão em `kb/especies_ameacadas.md`. A fauna está em `kb/fauna/`.

## 1. O ato normativo

| Item | Valor |
|---|---|
| Ato | Portaria GM/MMA nº 1.783, de 26/10/2026 |
| Publicação | DOU 28/10/2026, ed. 204, seção 1, p. 55 |
| Vigência | Na data de publicação (28/10/2026) |
| O que faz | Substitui o Anexo da Portaria MMA nº 443/2014 (a lista da flora) |
| Revoga | Portaria MMA nº 148/2022 (lista anterior) |
| Base legal | Portaria MMA nº 43/2014 (arts. 6º e 7º); Processo 02000.015667/2025-07 |
| Escopo | Flora: angiospermas, gimnospermas, samambaias e licófitas, briófitas |

**Consequência prática:** a partir de 28/10/2026, qualquer uso da "lista oficial da flora" deve citar a 1.783/2026. Bases secundárias atualizadas antes dessa data (speciesLink, CNCFlora etc.) podem ainda refletir a 148/2022.

## 2. Conteúdo do Anexo (resultado da extração)

| Métrica | Valor |
|---|---|
| Táxons listados | **3.730** |
| Famílias | 174 |
| Táxons infraespecíficos (subsp./var.) | 23 |
| CR | 728 (+ 2 CR(PE)) |
| EN | 2.162 |
| VU | 838 |
| CR (PE), possivelmente extinta | 2: *Plinia rogersiana*, *Symplocos rizzinii* |
| Marcados com `*` (novos em relação à 148/2022) | 595 |

Famílias com mais táxons: Asteraceae (304), Fabaceae (280), Bromeliaceae (261), Orchidaceae (187), Melastomataceae (181), Myrtaceae (174), Rubiaceae (134), Malpighiaceae (91).

Categorias usadas: VU, EN, CR e CR (PE). **Não aparecem EX, EW nem RE**, embora essas categorias existam no sistema nacional.

## 3. Estrutura do CSV

Arquivo `lista_flora_ameacada_portaria_1783_2026.csv` (UTF-8 com BOM, separador vírgula, 3.730 linhas):

| Coluna | Conteúdo |
|---|---|
| `n_portaria` | Nº de ordem no Anexo |
| `familia` | Família, como na portaria |
| `nome_cientifico` | Nome como publicado, sem autor |
| `genero`, `epiteto_especifico` | Partes do binômio |
| `rank_infraespecifico`, `epiteto_infraespecifico` | `subsp.`/`var.` e o epíteto, quando houver |
| `nivel_taxon` | `especie` ou `infraespecifico` |
| `categoria` | VU / EN / CR. CR(PE) é gravado como CR |
| `possivelmente_extinta` | `sim` para CR(PE) |
| `categoria_original` | Texto literal da portaria |
| `nova_em_relacao_148_2022` | `sim` se marcada com `*` |
| `fonte` | Citação do ato |

Reprodutibilidade: o CSV é regenerável com `python extrair_lista_flora.py portaria.pdf saida.csv`, que só precisa da biblioteca padrão e do `pdftotext`. O hash do PDF está no cabeçalho deste documento. O script verifica se a sequência 1..N está completa e se há duplicatas.

## 4. O que a lista NÃO informa (lacunas)

- **Autoria dos nomes.** Sem autor não dá para desambiguar homônimos. O cruzamento passa pela Flora e Funga do Brasil (§5.6).
- **Táxons removidos e mudanças.** O `*` marca só as entradas novas. A comparação com a 148/2022 está em `kb/flora/comparacao_148_2022_vs_1783_2026.md`: 80 saídas da lista nominal, 70 mudanças de categoria e 45 renomeações prováveis. **Atenção:** na 148/2022 o `*` tem o sentido oposto ("constava em 2014").
- **Critérios IUCN** (A–E) e justificativa de cada avaliação: estão nas fichas do CNCFlora, não na portaria.
- **Distribuição, bioma e UF:** a lista não traz nenhum atributo espacial. Eles vêm da FFB (§5.6).

## 5. Cuidados para a integração

**5.1 Espécie e subespécie da mesma linhagem aparecem lado a lado, com categorias diferentes.** Exemplos: *Melocactus violaceus* (VU) e *M. violaceus* subsp. *ritteri* (EN); *Facheiroa cephaliomelana* (EN) e subsp. *estevesii* (EN); três subespécies de *Arthrocereus melanurus*. Um join só pelo binômio atribui duas categorias à mesma ocorrência. Regra sugerida: casar primeiro pelo nome completo; registros identificados só até espécie recebem a categoria da espécie, com flag.

**5.2 Status de ameaça.** O projeto usa só o status nacional, sem a IUCN (decisão D1 em `kb/especies_ameacadas.md`). A lista traz só táxons ameaçados: ausência na lista não significa espécie avaliada como LC.

**5.3 Impacto no speciesLink.** O filtro `redlist` do speciesLink (ver `kb/ocorrencias/specieslink_api.md`) inclui o código PEX e as categorias EW/EX/RE. Isso é compatível com a 148/2022, que combinava flora e fauna. É improvável que o speciesLink já reflita a 1.783/2026, publicada há 7 semanas. **Recomendação:** não usar `redlist=` do speciesLink como filtro de seleção da flora. Baixar as ocorrências pelo nome (lista deste CSV) e atribuir a categoria localmente a partir da portaria vigente.

**5.4 Volume.** 3.730 táxons consultados um a um na API do speciesLink dão ≥3.730 chamadas, só para contar. Viável com `limit=0` e um intervalo entre as chamadas; ainda falta saber o rate limit.

**5.5 Sinonímia.** Vários gêneros da lista refletem a taxonomia recente: *Didymopanax*, *Monteverdia*, *Pleroma*, *Paubrasilia*, *Homalolepis*, *Senega*, *Coracoralina*. Ocorrências antigas em coleções costumam estar sob o nome anterior (ex.: *Schefflera*, *Maytenus*, *Tibouchina*, *Caesalpinia echinata*, *Simaba*, *Polygala*). Por isso o parâmetro `synonyms=flora2020` do speciesLink, ou equivalente, é obrigatório para não subestimar as ocorrências. Exemplos ilustrativos, não verificados caso a caso.

**5.6 Cruzamento com a Flora e Funga do Brasil (FFB v393.434).** Detalhes em `kb/taxonomia/flora_e_funga_do_brasil.md`, §4.
- 3.711 nomes casam diretamente com nomes aceitos; 15 via sinônimo; 2 por grafia aproximada (*Melanoxylon brauna* → *Melanoxylum brauna*; *Specklinia gomesferreirae* → *Madisonia gomesii-ferreirae*); 2 não resolvem (*Oocephalus piranii*, sinônimo sem aceito na FFB; *Ouratea grandifolia*, sem status na FFB).
- **Conflito:** *Barbacenia gaveensis* (CR) e *B. seubertiana* (EN) são sinônimos de *B. squamata* na FFB.
- Resultado: 3.727 táxons aceitos com status, em `dados/ffb_393.434_flora_ameacadas_atributos.csv`, com domínio, endemismo, UF, forma de vida e tipo de vegetação.
- Perfil: Mata Atlântica 2.153; **Cerrado 1.138**; Amazônia 361; Caatinga 310; Pampa 112; Pantanal 27. 91% endêmicas do Brasil.

## 6. Pendências (flora)

- [x] Tabela de mudanças em relação à 148/2022 → `kb/flora/comparacao_148_2022_vs_1783_2026.md` (14/12/2026).
- [x] Reconciliar os nomes com a Flora e Funga do Brasil (14/12/2026; ver §5.6).
- [ ] Resolver o conflito *Barbacenia squamata* e conferir os 2 casamentos por grafia aproximada.

As pendências comuns (status, speciesLink, git) estão em `kb/especies_ameacadas.md`, §6.
