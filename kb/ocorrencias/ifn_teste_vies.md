---
titulo: Teste de viés dos hexágonos padronizáveis com o IFN (exploratório)
grupo: OCORRÊNCIAS (flora) × GRADE
visao_geral: kb/especies_ameacadas.md (D7, D10)
scripts: ifn/scripts/teste_vies_ifn.py, ifn/scripts/figura_vies_ifn.py (nos arquivos do projeto)
dados: ifn/dados/; brutos em ifn/brutos/
gerado_em: 2026-12-28
atualizado_em: 2026-12-29 (base _6)
status: exploratório; não altera a D7 (IFN fora das métricas)
---

# Os hexágonos padronizáveis têm vegetação lenhosa diferente?

**Pergunta:** dentro do mesmo domínio natural, hexágonos padronizáveis (D10, cobertura 0,7) e não padronizáveis diferem na estrutura lenhosa medida pelo IFN?

## 0. Resultado válido: base _6 (29/12/2026)

A base _5 tinha cópias da mesma coleta (D12). O teste foi refeito com a _6, com o mesmo método, semente e script. Dos 7.036 hexágonos com IFN, 1.401 são padronizáveis (eram 2.533). Saídas em `d10_base6/ifn/`. **As seções 3 e 4 são da _5 e ficam como histórico: as duas conclusões positivas não se sustentam.**

| Bioma | Área basal, pad. × não (m²/ha) | PS (faixa do acaso) | p (Holm) | Nós sem registro, pad. × não | p |
|---|---|---|---|---|---|
| Mata Atlântica | 4,6 × 3,7 | 55% (45–55) | 0,051 (0,23) | 31% × 28% | 0,36 |
| Pampa | 4,3 × 3,3 | 56% (39–62) | 0,32 (0,96) | — | — |
| Cerrado | 3,4 × 3,3 | 51% (46–54) | 0,60 (1) | 22% × 25% | 0,39 |
| Caatinga | 1,2 × 1,3 | 49% (46–54) | 0,66 (1) | 26% × 29% | 0,31 |
| Amazônia | 9,5 × 12,9 | 44% (44–56) | 0,047 (0,23) | 23% × 29% (só MA e TO) | 0,54 |

- **Mata Atlântica: de conclusivo para sugestivo.** A direção é a mesma (mais árvore nativa nos padronizáveis), mas o efeito caiu de 58% para 55% e não passa na correção de Holm. Nas sensibilidades, p vai de 0,02 a 0,13. Com as falhas resolvidas = zero, p = 0,15; só com eventos até 2010, p = 0,13.
- **Cerrado:** a diferença em nós sem registro (20% × 30%, p = 0,0005) desaparece. Era atribuída a onde o IFN mediu; agora não há diferença a explicar.
- **Amazônia:** a tendência de menos floresta nos padronizáveis fica mais forte (p = 0,047), mas não passa na correção.
- **Leitura:** com menos padronizáveis, o teste também perde poder. O efeito menor na Mata Atlântica indica que não é só isso, mas "não conclusivo" não quer dizer "sem viés".
- **A proposta de ler a riqueza da Mata Atlântica junto com a cobertura nativa** perde o apoio estatístico deste teste. A Coleção 11 deu o apoio que faltava em 29/12/2026 (`kb/grade/vies_cobertura_nativa.md`).

## 1. Método

- **Pontos:** 7.629 conglomerados do DAP ≥ 10 na malha nacional (nós em múltiplos exatos de 0,18°), em 7.036 hexágonos, 2.533 padronizáveis. Os 715 fora da malha (adensamentos locais, sobretudo em RJ e AM, e quase todos os de SC e DF) saíram.
- **Área comparável:** fustes vivos nas subparcelas 1 a 10. As subparcelas 11 a 20 só trazem DAP ≥ 40 e quase só na Amazônia (padrão visto nos dados). Área de 0,4 ha: quatro subunidades de 20 × 50 m, segundo o folder do IFN de 2016. A comparação não depende desse valor, que só muda a unidade.
- **Medidas:** área basal sem eucalipto e pinus (principal); densidade, altura, ocupação das subparcelas e plantio (exploratórias); presença de árvore registrada no nó da malha.
- **PS (chance de superioridade):** probabilidade de um padronizável ter valor maior que um não padronizável do mesmo domínio. 50% = iguais.
- **Nulo espacial:** 1.999 mapas tão agregados quanto o real (499 nas sensibilidades), com o mesmo número de padronizáveis por domínio. Correção de Holm entre os biomas.

## 2. Pontos sem árvores

`Sem_arvores_na_UA` é "N" em todas as linhas: **os conglomerados sem árvores não estão nos arquivos.** A malha regular permite achar os nós sem registro, mas não separar "sem árvore" de "não medido". Essa análise só usa UFs com 60% ou mais dos nós com registro: AL, BA, CE, ES, GO, MA, PB, PE, PR, RJ, RN e TO.

## 3. Resultado com a base _5 (histórico)

| Bioma | Área basal, pad. × não (m²/ha) | PS (faixa do acaso) | p | Nós sem registro, pad. × não | p |
|---|---|---|---|---|---|
| Mata Atlântica | 5,1 × 3,0 | 58% (45–55) | 0,002 (Holm 0,010) | 30% × 27% | 0,26 |
| Pampa | 4,9 × 3,2 | 56% (40–60) | 0,18 | — | — |
| Cerrado | 3,3 × 3,1 | 51% (47–53) | 0,65 | 20% × 30% | 0,0005 |
| Caatinga | 1,3 × 1,4 | 49% (47–54) | 0,49 | 27% × 26% | 0,90 |
| Amazônia | 11,1 × 13,3 | 47% (45–55) | 0,24 | 19% × 25% (só MA e TO) | 0,50 |
| Pantanal | não testado: 8 hexágonos com IFN | | | | |

- **Mata Atlântica:** padronizáveis têm mais árvore nativa. Vale nos seis domínios comparáveis, dentro da mesma UF, sem qualquer UF (sem PR, p = 0,04) e só com eventos até 2010 (p = 0,02). Na cobertura 0,8 enfraquece (p = 0,06).
- **Mata Atlântica, efeito das falhas da malha:** a diferença se mantém com as falhas resolvidas contadas como zero (§3.1) e perde apoio se metade ou mais das indefinidas for zero árvore.
- **Cerrado:** onde há árvores, a estrutura é igual. A diferença em nós sem registro **não pode ser atribuída à vegetação** (§3.1).
- **Caatinga:** nenhuma diferença; a faixa estreita descarta diferenças grandes.
- **Amazônia:** inconclusivo. A tendência é de menos floresta nos padronizáveis e aparece com eventos até 2010 (área basal p = 0,05; ocupação p = 0,02), sem correção para múltiplos testes. O IFN cobre 7% dos nós do AM e 16% do PA.
- **Pampa:** inconclusivo. A tendência é de mais árvores nos padronizáveis (p = 0,006 com eventos até 2010; 0,016 desde 2000), com só 72 padronizáveis.

### 3.1 Falhas da malha resolvidas com DAP 5 e coletas botânicas (28/12/2026)

Regra: **zero** = há DAP 5, ou só coleta de herbáceas (F9) ou bambu (F7); **regeneração** = coleta F8 sem F6 nem DAP 5 (provável zero, não provado); **indefinida** = sem prova de visita, com F6 sem medida nos arquivos, com F12 ou formulário vazio, ou com o conglomerado medido em outra coordenada. Que "só F9" signifique zero árvore grossa é inferência: supõe que os arquivos de DAP estejam completos para os pontos visitados.

| UFs bem cobertas | Falhas | Zero | Regeneração | Indefinidas |
|---|---|---|---|---|
| Todas | 1.533 | 181 | 59 | 1.293 (84%) |
| Mata Atlântica | 345 | 45 | 15 | 285 (83%) |
| Cerrado | 616 | 85 | 30 | 501 (81%) |

Área basal na Mata Atlântica:

| Tratamento das falhas | PS | p |
|---|---|---|
| Ignoradas (teste principal) | 58% | 0,002 |
| Resolvidas = zero (todas as UFs) | 57% | 0,006 |
| Mais as de regeneração | 56% | 0,016 |
| Só UFs bem cobertas, resolvidas + regeneração | 58% | 0,012 |
| Idem, + 25% das indefinidas = zero (mediana de 9 sorteios) | 56% | 0,036 |
| Idem, + 50% | 55% | 0,11 |
| Idem, + 100% | 53% | 0,24 |

**Cerrado:** entre os pontos de destino conhecido, os sem árvore são 5% dos padronizáveis e 7% dos não padronizáveis nas UFs bem cobertas (p = 0,14). Com todas as UFs são 9% × 12% (p = 0,01), mas a diferença some dentro da mesma UF (p = 0,11) e com eventos até 2010 (p = 0,42). O 20% × 30% da tabela vem sobretudo de nós sem prova de visita: pode refletir onde o IFN mediu ou divulgou, não a vegetação.

## 4. O que a _5 permitia dizer (histórico)

- **Evidência:** na Mata Atlântica, o conjunto padronizável não é uma amostra neutra do domínio quanto à vegetação lenhosa.
- **Hipótese:** coleta concentrada em remanescentes e unidades de conservação. O teste não mede acesso nem unidades de conservação.
- **Consequência proposta (não decidida):** ponderar por domínio não corrige isso. Riqueza padronizada da Mata Atlântica deve ser lida junto com a cobertura nativa do hexágono (Coleção 11).

## 5. Teste crítico

1. **Não é medida direta de viés de acesso.** Diferença de vegetação pode ter outras causas, e igualdade de vegetação não prova ausência de viés de acesso.
2. **As falhas indefinidas continuam sendo o ponto mais fraco:** 83% das falhas da Mata Atlântica nas UFs bem cobertas.
3. **Um ponto por hexágono:** 0,4 ha representa 40.000 ha. O ruído reduz as diferenças; "sem diferença" não é "iguais".
4. **Circularidade:** exsicatas do IFN entram no GBIF por herbários. O corte em 2010 a elimina (primeira campanha nos arquivos: 2011), mas também retira coletas legítimas: 1.577 dos 2.533 continuam padronizáveis.
5. **Lenhosas apenas.** Não informa sobre campo, que pesa no Pampa e no Cerrado.
6. **Correção mais dura, só no caso principal** (29 testes: todas as medidas e biomas): Cerrado 0,0145; Mata Atlântica, área basal 0,054 e ocupação 0,042.
7. **MG, SP e SC** quase não têm pontos: o resultado da Mata Atlântica vem sobretudo de PR, BA, RS, RJ e ES.

## 6. Pendências

- [x] Comparar cobertura nativa (Coleção 11) nos mesmos grupos (29/12/2026): mais nativa nos padronizáveis da Mata Atlântica e menos nos da Amazônia, ambos conclusivos → `kb/grade/vies_cobertura_nativa.md`.
- [ ] Comparar distância a estradas e unidades de conservação nos mesmos grupos.
- [x] Falhas da malha cruzadas com DAP 5 e coletas botânicas (28/12/2026) → §3.1.
- [ ] Resolver as falhas indefinidas: lista de conglomerados previstos, visitados e não medidos (pedir ao SFB, Fala.BR), ou cobertura do MapBiomas no nó como indício.
- [ ] O portal do SFB tem um conjunto mais novo (DAP 10, disp-set2025): https://dados.florestal.gov.br/dataset/ifn-dap-10-por-uf_disp-set2025. Verificar se traz mais pontos em MG, SP e SC.
- [x] Versionar no GitHub (pull request de 30/12/2026; os brutos do IFN ficam fora).

**Reprodutibilidade:** semente fixa, hashes das entradas e versões em `ifn/dados/proveniencia.json`; ajuste do nulo em `ajuste_nulo_espacial_ifn.csv`.
