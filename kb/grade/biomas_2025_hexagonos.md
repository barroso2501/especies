---
titulo: Biomas IBGE 2025 na grade de 40.000 ha e outras camadas do vetor de Domínios e Regiões Naturais
grupo: GRADE ESPACIAL
visao_geral: kb/especies_ameacadas.md (D10 e D11)
scripts: scripts/biomas_hexagonos_2019_vs_2025.py, scripts/mapa_mudancas_biomas.py, scripts/biomas_hexagonos_completude.py (corrigido)
dados: biomas_2025/ nos arquivos do projeto; no GitHub, dados/biomas_2025/
gerado_em: 2026-12-28
status: camada de 2025 atribuída à grade; tabela por bioma da D10 recalculada em 28/12/2026
---

# Biomas IBGE 2025 na grade

## 1. A camada é mesmo a de 2025?

Sim. O vetor `dmRgNtTrBmBr_v2025_vetor_e250K.zip` (sha256 `990139c7…4ee76c`) não traz uma camada só de biomas, mas o campo `nm_bm` das regiões dá o bioma, e os biomas saem ao unir as regiões. Evidências:

1. O livro do IBGE (liv102232, Quadro 2) lista como insumo "Biomas e Sistema Costeiro-marinho do Brasil", versão **2025**. O Quadro 1 do mesmo livro cita "IBGE (2019)" para o bioma; as áreas abaixo mostram que o limite usado é o de 2025.
2. As áreas calculadas batem com as da Nota Metodológica IBGE 01/2025 (liv102235): Cerrado 2.004.423 km², Mata Atlântica 1.086.938 km² mais 38 km² de ilhas oceânicas, que este vetor separa como classe 7 (na nota, 1.086.977).
3. O bioma dominante é idêntico, em todos os hexágonos, ao obtido com os biomas 2025 redistribuídos pelo geobr (`biomes_2025`, release v2.0.0), fora os 7 hexágonos de ilhas oceânicas.

## 2. O que mudou de 2019 para 2025

Só o limite entre Mata Atlântica e Cerrado. Os outros quatro biomas não mudaram.

| Bioma | Área 2019 (km²) | Área 2025 (km²) | Hexágonos 2019 | Hexágonos 2025 |
|---|---|---|---|---|
| Amazônia | 4.215.433 | 4.215.436 | 10.838 | 10.838 |
| Caatinga | 862.640 | 862.640 | 2.186 | 2.186 |
| Cerrado | 1.984.554 | 2.004.423 | 4.973 | 5.027 |
| Mata Atlântica | 1.106.846 | 1.086.938 | 2.934 | 2.873 |
| Pampa | 193.947 | 193.946 | 534 | 534 |
| Pantanal | 150.961 | 150.960 | 406 | 406 |
| Ilhas oceânicas | — | 38 | — | 7 |

- **Mata Atlântica → Cerrado:** 25.308 km² (Triângulo Mineiro e norte/nordeste paulista, e refúgios do Espinhaço). **Cerrado → Mata Atlântica:** 5.439 km² (noroeste de Belo Horizonte, borda leste do Espinhaço, noroeste paulista). Saldo: 19.869 km².
- **Hexágonos:** 76 trocam de bioma dominante (65 e 11). Hexágonos de transição (dominante < 75%) caem de 636 para 581.
- **Percentuais:** pelas áreas, o Cerrado ganha 1,0% e a Mata Atlântica perde 1,8% da própria área. O título da notícia do IBGE traz os percentuais ao contrário (−1,0% e +1,8%). Ao citar, calcular a partir das áreas.
- **Tamanho amostral das contagens:** 21.884 hexágonos com `frac_brasil > 0` na grade regenerada; 13 sem bioma (pontas de costa e fronteira e os círculos aproximados das ilhas).

## 3. Erro encontrado na D10 (24/12/2026)

`biomas_hexagonos_completude.py` lia a coluna `area` com `pares.area`, que no GeoPandas devolve a área da **geometria** (o hexágono inteiro). Todo bioma que tocava um hexágono de borda recebia peso igual, e o empate era resolvido pela ordem alfabética.

- Rodar o código antigo reproduz os números publicados (1.640 de transição; Cerrado 5.004; Mata Atlântica 2.647; Caatinga 2.379; Pampa 466; Pantanal 327; Amazônia 11.048 contra 11.047).
- **Cerca de 820 hexágonos** saíram com o bioma dominante errado, dez vezes mais do que a troca de 2019 para 2025. O viés segue o alfabeto: Amazônia e Caatinga inflados; Mata Atlântica, Pampa e Pantanal reduzidos.
- **Não usar** a tabela por bioma da D10, `biomas_flora_hex_bioma.parquet`, `_resumo_biomas.csv` nem `_completude_ffb_grupos.csv` gerados em 24/12/2026.
- **Não foram afetados:** grade, mapas de esforço, completude e riqueza por hexágono, e os 5.552 hexágonos padronizáveis do país. Nenhum deles usa o bioma.
- **Recálculo (28/12/2026):** com a última base de ocorrências de 24/12 (a única das seis versões sem eventos fora do Brasil; 2.971.965 eventos de nativas), o script antigo reproduz a tabela publicada e o corrigido gera a nova, na D10. As proporções mudam no máximo 3 pontos. **Em 29/12/2026 a base _5 foi substituída pela _6 (D12)**, e os padronizáveis caíram de 5.552 para 3.186.
- **Correção:** script corrigido, com uma trava que compara a soma das frações com a área de cada bioma (desvio máximo hoje: 0,13%).

## 4. Outras informações do vetor e para que servem

O IBGE organiza 52 domínios e 271 regiões naturais dentro dos biomas, a partir de geologia, relevo, solos, vegetação e clima. **Nada aqui foi adotado como unidade de análise; a decisão é do Mario.**

| Camada | Uso no projeto | Situação |
|---|---|---|
| Domínios naturais (52) | Estrato dentro do bioma para testar a representatividade dos hexágonos padronizáveis (D10) e comparar perfis F/S/C (D11). Mediana de 306 hexágonos por domínio; 89% dos hexágonos têm 75% ou mais da área num só domínio | **Proposta:** estrato secundário |
| Tipo de região: Áreas de Transição | 3.373 hexágonos em faixas de contato. Com a Chapada Diamantina (206), os Campos Rupestres (305) e as campinaranas e savanas amazônicas (113, 114), ajudam a separar borda, enclave e erro nas espécies fora da lista da FFB | **Proposta:** teste da pendência da D10 |
| Regiões naturais (271) | Rótulo descritivo dos hexágonos. 82 regiões dominam menos de 30 hexágonos: finas demais para estatística | Só descrição |
| Ilhas oceânicas | Polígonos reais de Rocas e de São Pedro e São Paulo, ausentes do BR_Pais_2025; podem substituir os círculos aproximados da D5 | **Proposta:** decidir com a D5 |
| Sistema Costeiro (19 regiões) | Descreve a costa emersa. **Não** resolve a separação entre registro terrestre e marinho, porque não cobre o mar | Não serve à D5 |

Teste crítico:
1. **Domínio não é unidade florística.** Foi delimitado por meio físico e vegetação, sem dados de composição de espécies. Que ele explique riqueza ou composição melhor que o bioma é hipótese a testar.
2. **Circularidade parcial com a D11.** O mapa usa a vegetação do IBGE; encontrar mais savana (MapBiomas) nos domínios de savana é esperado, não é achado.
3. **"Áreas de Transição entre Domínios" não é um domínio homogêneo:** o nome se repete em seis biomas, com códigos diferentes. Usar sempre o código.
4. **Domínios FFB ≠ domínios IBGE.** Na FFB, "domínio fitogeográfico" equivale ao bioma; não há lista de espécies por domínio do IBGE.
5. **Mata Atlântica do IBGE não é a da Lei 11.428/2006**, que tem mapa próprio de aplicação. [VERIFICAR] se a revisão de 2025 tem algum efeito jurídico.

## 5. Reprodutibilidade

Nível: scripts reexecutáveis, hashes das entradas e versões das bibliotecas em `proveniencia.json`. A grade foi regenerada com `gerar_grade_hex_40k_albers.py` e o `country_2025` do geobr: 21.947 células, com a mesma contagem interior/borda (20.681 / 1.203 / 63) da original. Os biomas 2019 vieram do geobr (`biomes_2019`), não do `lm_bioma_250.shp` enviado pelo Mario; as áreas coincidem com as da nota do IBGE. Versionada no GitHub em `dados/biomas_2025/`.
