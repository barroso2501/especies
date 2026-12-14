---
titulo: Fauna — listas oficiais da fauna ameaçada vigentes (Portarias MMA 1.704/2026 e GM/MMA 1.667/2026)
grupo: FAUNA
visao_geral: kb/especies_ameacadas.md
projeto: Espécies Ameaçadas (integração ocorrências × MapBiomas)
fontes_normativas_adicionais:
  - Portaria GM/MMA 1.666/2026 (DOU 28/04/2026) — regras de uso da lista aquática
arquivos:
  - dados/lista_fauna_ameacada_2026.csv
  - dados/comparacao_fauna_148_2022_vs_2026.csv
  - scripts/extrair_listas_fauna_2026.py
  - scripts/comparar_listas_fauna.py
sha256_pdf_1704_2026: 42048aab323b4713360fc367a5798b95263e947b52920ceefbf356a906076808
sha256_pdf_1667_2026: 08020c02535a13add8f7295817922dcfa5a7594be9b22a2dd97469a76a429870
ambiente: Python 3.13, pdfplumber 0.11.10 (extração por célula de tabela)
criado_em: 2026-12-14
status: extração validada (sequência completa em cada anexo); comparação com a 148/2022 feita; renomeações são HIPÓTESES
---

# Fauna: listas vigentes (2026)

> Documento do grupo **Fauna**. O quadro normativo geral, incluindo a sequência de substituição da Portaria 148/2022, as decisões do projeto e as regras comuns estão em `kb/especies_ameacadas.md`. A flora está em `kb/flora/`.

## 1. Atos normativos da fauna

| Lista | Ato vigente | Publicação | O que fez |
|---|---|---|---|
| Fauna ameaçada, exceto peixes e invertebrados aquáticos; inclui mamíferos aquáticos (Anexo I) e fauna extinta (Anexo II) | Portaria MMA 1.704/2026 | DOU 17/06/2026 (ed. extra B) | Nova redação dos Anexos I e II da Portaria 444/2014 |
| Peixes e invertebrados aquáticos | Portaria GM/MMA 1.667/2026 | DOU 28/04/2026 | Lista própria (Anexo I); **revoga a Portaria 445/2014** |
| Regras de proteção e uso da lista aquática | Portaria GM/MMA 1.666/2026 | DOU 28/04/2026 | Ver §1.1 |

As duas listas da fauna substituíram as partes de fauna da Portaria 148/2022 **antes** de a 148 ser revogada pela portaria da flora (1.783/2026, de 28/10/2026). Por isso, a revogação não afeta a fauna. A sequência completa está em `kb/especies_ameacadas.md`, §2.3.

### 1.1 Portaria GM/MMA nº 1.666/2026: regras de uso da lista aquática

Publicada no mesmo DOU que a 1.667 (28/04/2026, ed. 78, s.1, p.96). **Não altera o conteúdo da lista.** Ela define o regime de proteção e de uso das espécies da 1.667. Vale apenas para peixes e invertebrados aquáticos; não se aplica à lista terrestre (1.704).

| Artigo | Conteúdo | Relevância para o projeto |
|---|---|---|
| Art. 3º | Espécies em **EW, CR, EN e VU** ficam com proteção integral: proibidas a captura, o transporte, a comercialização etc. Exceções: pesquisa e conservação com autorização, aquicultura licenciada, captura incidental liberada viva | Baixa (regime de uso, não espacial) |
| Arts. 4º–7º | Uso sustentável possível só por meio de **Plano de Recuperação**. Para EN e CR, só em casos excepcionais (art. 6º). Revisão a cada 5 anos | Planos de Recuperação podem trazer **restrições espaciais** (art. 5º, III) e áreas de berçário ou agregação reprodutiva (art. 6º, II). Fonte possível de camadas espaciais |
| **Art. 9º** | Critérios e avaliações técnico-científicas do risco são divulgados nos sites do MMA e do ICMBio | **É onde verificar** as saídas da lista e a ausência de "PE" na 1.667 (§3–4 abaixo) |
| Art. 11 | Espécies com Plano de Recuperação vigente, ou que subiram de categoria, têm as medidas revistas em até 90 dias | — |
| **Art. 12** | Para espécies **não classificadas antes como ameaçadas**, as proibições do art. 3º só valem **180 dias após 28/04/2026**, ou seja, a partir de cerca de 25/10/2026 (contagem corrida; a regra exata de contagem não foi verificada). Na data de hoje (14/12/2026), já estão em vigor | Ver nota abaixo |

**Nota sobre o art. 12 e o asterisco.** O art. 12 dá consequência jurídica à distinção entre espécie "nova" e espécie que já constava. Na 1.667, essa distinção não pode ser lida pelo asterisco, que não tem definição e deixa de marcar pelo menos 8 táxons novos (ex.: *Carcharhinus leucas*, *C. falciformis*, *Isurus oxyrinchus*). A regra se refere à classificação anterior, não à marcação gráfica. Para identificar as espécies novas, use `tipo_mudanca = entrou` em `comparacao_fauna_148_2022_vs_2026.csv`, e não a coluna `asterisco`. Um ponto ainda em aberto: se renomeações (`provavel_mudanca_nome`) contam como espécie "previamente classificada". Pela lógica, sim, porque é o mesmo táxon, mas isso não foi verificado.

Erro material: tanto a 1.666 quanto a 1.667 citam a "Lei nº 14.600, de 19 de junho de **2024**". A lei é de 2023, como está escrito corretamente na 1.704. Não afeta o conteúdo.

## 2. Conteúdo

Arquivo `lista_fauna_ameacada_2026.csv`: 1.289 registros, distinguidos pelas colunas `portaria` e `lista`.

| Portaria / anexo | Grupo (como no DOU) | n |
|---|---|---|
| 1.704 Anexo I | Anfíbios | 59 |
| | Aves | 242 |
| | Répteis | 123 |
| | Mamíferos (inclui cetáceos e sirênios) | 102 |
| | Invertebrados terrestres | 264 |
| 1.704 Anexo II (extintas) | Anfíbios 2, aves 6, mamíferos 1 | 9 |
| 1.667 Anexo I | Peixes continentais | 260 |
| | Peixes marinhos (ósseos) | 53 |
| | Tubarões e raias | 65 |
| | Invertebrados de água doce | 91 |
| | Invertebrados marinhos | 21 |

Categorias: VU 496, EN 461, CR 297, CR (PE) 25, EW 1 (*Pauxi mitu*, que está no Anexo I), EX 6, RE 3.

O formato das tabelas mudou em relação a 2022: agora há colunas de **grupo taxonômico** e **classe**, o que facilita os filtros.

## 3. Diferenças de formato entre as duas portarias (atenção)

| Aspecto | 1.704/2026 | 1.667/2026 |
|---|---|---|
| Legenda do asterisco | Sim: "não constavam na Lista anterior (148/2022)" | **Nenhuma.** O asterisco aparece, mas o texto não o define |
| Confiabilidade do asterisco, testada contra a 148 | Alta: 182/182 novos marcados; os 5 marcados que não são novos são agregações de subespécies | Parcial: 94 novos marcados, mas **8 novos sem asterisco** (ex.: *Carcharhinus leucas*, *C. falciformis*, *Isurus oxyrinchus*) |
| Marcação "possivelmente extinta" | Usa CR (PE) | **Não usa.** Táxons que eram CR (PEX) em 2022 aparecem só como CR |
| Legenda das categorias | Sim | Não |

**Consequência:** na lista aquática, a ausência de "PE" é provavelmente uma escolha de formato da portaria, e não uma reavaliação. Isso vale para *Pristis pectinata*, *Moema piriana*, *Hasemania maxillaris* e mais 9 táxons. **Não interpretar como melhora de status** sem consultar as fichas do ICMBio/SALVE.

## 4. Comparação com a 148/2022

Arquivo `comparacao_fauna_148_2022_vs_2026.csv`. A comparação é feita sobre o conjunto das listas, para captar táxons que mudaram de anexo.

| Tipo | n |
|---|---|
| Mantida, mesma categoria | 802 |
| Mantida, categoria subiu | 53 |
| Mantida, categoria desceu | 102 |
| Agregação de subespécies em espécie | 5 linhas: *Alouatta guariba* (2 ssp.), *Lagothrix lagothricha* (3 ssp.) |
| Provável mudança de nome | 46 |
| Saiu da lista nominal | 250 |
| Entrou | 284 |

**Renomeações principais:**

- Revisão de *Austrolebias* (Rivulidae): 20 espécies foram para *Garcialebias*, *Matilebias*, *Acrolebias*, *Acantholebias*, *Amatolebias*, *Cypholebias*, *Gymnolebias* e *Titanolebias*.
- Anfíbios: *Scinax* → *Ololygon* (4) e *Scinax pinimus* → *Julianus*.
- Outros: *Hasemania* → *Psalidodon* (2); *Xolmis dominicanus* → *Heteroxolmis*; *Gnamptogenys wilsoni* → *Poneracantha* (EN→CR).
- Subespécies elevadas a espécie: *Platyrinchus niveigularis* e *Dendrexetastes paraensis paraensis*.
- Correções de grafia, como *Girardia paucipunctata* e *Sartor tucuruiensis*.

**Pares de curadoria manual (hipóteses):** *Manta* → *Mobula birostris*; *Pogonias cromis* → *P. courbina*; *Hypanus americanus* → *H. berthalutzae*; *Melanophryniscus dorsalis* → *M. formosus*.

**Mudaram de lista:** *Mycetopoda legumen*, *Diplodon koseritzi* (→ *Rhipidodonta*) e *Potamolithus karsticus* saíram da 444 e foram para a lista de aquáticos.

**Marcação de possivelmente extinta:**

- Passaram a CR (PE): *Cyanopsitta spixii* (ararinha-azul), *Phyllomys unicolor* e *Mycetagroicus urbanus*.
- Perderam a marcação: 12 táxons aquáticos, o que provavelmente é efeito do formato da 1.667, como explicado na §3.

**Saídas que pedem verificação**, com interesse para o Cerrado e para o projeto:

- *Lycalopex vetulus* (raposinha-do-campo), *Leopardus colocolo*, *Kerodon rupestris*, *Thalpomys cerradensis* e *Chaetomys subspinosus*;
- *Harpia harpyja* e *Morphnus guianensis*;
- *Sporophila hypoxantha*, *S. palustris* e *S. ruficollis*;
- *Xanthopsar flavus*.

Uma saída da lista nominal pode significar reavaliação para NT/LC/DD, mudança taxonômica não pareada ou omissão. Só a ficha de avaliação do ICMBio/SALVE responde. Alguns grupos tiveram muita troca nos dois sentidos (ex.: *Melanorivulus*: 9 saíram e 6 entraram), o que sugere revisão taxonômica.

## 5. Implicações para o projeto (fauna)

1. Para o status da fauna, usar a 1.704 (terrestre) e a 1.667 (aquáticos). A 148/2022 só serve para análises históricas (`kb/fauna/lista_148_2022_historico.md`).
2. A lista aquática não tem marcação PE. Se a análise precisar distinguir espécies possivelmente extintas, a informação tem de vir das avaliações publicadas no MMA e no ICMBio/SALVE, por força do art. 9º da 1.666.
3. Os códigos `PEX`, `EW`, `EX` e `RE` do filtro `redlist` do speciesLink refletem a 148/2022. A atribuição de categoria deve ser feita localmente a partir destes CSVs (decisão D2 em `kb/especies_ameacadas.md`).
4. **Possível camada espacial:** os Planos de Recuperação (1.666, arts. 5º–6º) podem definir restrições espaciais e áreas críticas (berçários, agregações reprodutivas). Eles são publicados no site do MMA. Vale levantar quais existem para espécies continentais do Cerrado. Não verificado.
