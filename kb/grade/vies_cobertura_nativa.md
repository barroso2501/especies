---
titulo: Cobertura nativa dos hexágonos padronizáveis e não padronizáveis (Coleção 11)
grupo: GRADE ESPACIAL
visao_geral: kb/especies_ameacadas.md (D10, D11)
scripts: colecao11/scripts/perfil_hexagonos.py, colecao11/scripts/teste_vies_cobertura.py (arquivos do projeto)
dados: colecao11/dados/; bruto em colecao11/brutos/area_classes_referencia.csv
gerado_em: 2026-12-29
atualizado_em: 2026-12-30 (ano principal 2024; os resultados com 2025 estão em colecao11/dados/ano_2025/)
status: resultado exploratório; nativa adotada como covariável da riqueza (D10, Mario, 29/12/2026)
---

# Os hexágonos padronizáveis têm cobertura nativa diferente?

**Pergunta:** dentro do mesmo domínio natural, os padronizáveis (cobertura amostral 0,7, base _6) e os demais diferem na cobertura nativa da Coleção 11? Mesma pergunta do teste do IFN (`kb/ocorrencias/ifn_teste_vies.md`), com uma régua que cobre o hexágono inteiro.

## 1. Conferência da tabela do país

- 21.884 hexágonos × 4 anos (1985, 2000, 2024 e 2025), sem repetições; soma das classes a até 0,011% de 40.000 ha; nenhuma classe fora da legenda; os 14 hexágonos do teste saem idênticos.
- **Totais iguais aos divulgados pelo MapBiomas** (12/08/2026): nativa em 79% do país em 1985 e 65% em 2025; pastagem 165,6 Mha; agricultura 66,5 Mha. Nas perdas por bioma, a diferença é pequena (Amazônia 54,7 contra 53,9 Mha; Cerrado 51,4 contra 51,7) e esperada, porque aqui cada hexágono vai inteiro para o bioma dominante.
- **2024 (30/12/2026):** passou nas mesmas checagens. A área nativa bate com a do CSV de degradação em todos os hexágonos (diferença máxima de 0,02 ha), e nenhum hexágono passa de 100% de nativa.
- 21 hexágonos têm área mapeada menor que a parte no Brasil (mais de 2 pontos): quatro ilhas oceânicas, pontos de costa e fronteira. Os três da região de Florianópolis devem refletir baías que o IBGE conta como terra (inferência pela posição).

## 2. Resultado

Medida principal: % de nativa em 2024 sobre a área terrestre mapeada. PS = chance de um padronizável ter mais nativa que um não padronizável do mesmo domínio (50% = iguais). Nulo espacial de 1.999 mapas (499 nas sensibilidades), como no IFN. Valores típicos = medianas ponderadas por domínio.

| Bioma | Padronizáveis | Nativa 2024, pad. × não | PS (faixa do acaso) | p | p (Holm) | Leitura |
|---|---|---|---|---|---|---|
| Amazônia | 829 | 80% × 89% | 35% (47–53) | 0,0005 | 0,003 | Padronizáveis têm **menos** nativa |
| Mata Atlântica | 867 | 37% × 30% | 60% (46–55) | 0,0005 | 0,003 | Padronizáveis têm **mais** nativa |
| Pampa | 71 | 53% × 46% | 58% (41–58) | 0,06 | 0,24 | Sugestivo de mais; poucos hexágonos |
| Caatinga | 641 | 67% × 66% | 53% (43–57) | 0,41 | 1 | Sem diferença detectada |
| Cerrado | 719 | 51% × 50% | 51% (45–55) | 0,53 | 1 | Sem diferença detectada |
| Pantanal | 55 | 96% × 96% | 47% (38–62) | 0,67 | 1 | Sem diferença detectada; pouco poder |

- **Amazônia e Mata Atlântica** mantêm sinal e p = 0,002 (o mínimo possível nas sensibilidades) nas sete variações: cobertura 0,6 e 0,8, eventos desde 1985 e desde 2000, 50% de terra, 75% no domínio e menos de 1% de área urbana. Também não mudam sem 29 e 32 nem com todo o mosaico (21) contado como nativo.
- **Mata Atlântica:** a diferença já existia em 1985 (42% × 35%), e a perda desde então é parecida nos dois grupos. A fração de padronizáveis sobe de 18% nos hexágonos com até 10% de nativa para 61% nos com mais de 90%. A direção não vale em todos os domínios: no Litoral Oriental e no Litoral Sudeste Oriental, os padronizáveis têm menos nativa.
- **Amazônia:** em 1985 a diferença era pequena em pontos (98% × 99%), mas já consistente (PS 34%); a perda até 2024 foi de 15 pontos nos padronizáveis e 8 nos demais. O contraste é forte na Aberta Sul-Oriental (43% × 99%, só 18 padronizáveis) e na Densa Centro-Meridional (62% × 91%).
- **Área urbana** é maior nos padronizáveis em todos os biomas (no Pantanal, medianas perto de zero), mas retirar os hexágonos com 1% ou mais de área urbana não muda os resultados.

## 3. Relação com o teste do IFN

As direções coincidem: na base _6, o IFN tinha tendência de mais árvore na Mata Atlântica (p = 0,051) e de menos na Amazônia (p = 0,047), nenhuma passando na correção. A Coleção 11 dá apoio independente à direção. Não resolve quanto da estrutura da floresta difere.

## 4. O que isso permite dizer

- **Evidência:** na Amazônia e na Mata Atlântica, o conjunto padronizável não é uma amostra neutra da cobertura nativa do domínio, e o desvio tem **sentidos opostos**.
- **Hipótese:** na Amazônia, coleta junto de estradas, rios e frentes de ocupação; na Mata Atlântica, coleta concentrada em remanescentes e unidades de conservação. O teste não mede acesso nem unidades de conservação.
- **Consequência:** não comparar a riqueza padronizada da Amazônia com a da Mata Atlântica sem considerar isso. Ponderar só por domínio não corrige.
- **Decidido (Mario, 29/12/2026):** usar a cobertura nativa como covariável (seção 6).
- **Alternativa descartada:** ponderar por domínio × faixa de nativa (0–25, 25–50, 50–75, 75–100%). Quase não há células vazias (até 0,7% dos hexágonos, no Cerrado), mas o tamanho efetivo cai para 59% na Amazônia e 72% na Mata Atlântica.

## 5. Teste crítico

1. **As datas não casam.** Os padronizáveis usam coletas de todos os anos; a cobertura é de 2024. Na Amazônia, parte das coletas pode ser de vegetação que já não existe. O padrão também aparece com cobertura de 1985 e com eventos desde 2000.
2. **Associação, não causa.** Nada aqui prova que estradas ou unidades de conservação sejam o motivo.
3. **Cobertura não é integridade.** Floresta degradada conta como nativa. As métricas de degradação podem mudar a leitura.
4. **"Sem diferença" não é "iguais".** No Cerrado e no Pantanal o nulo é largo.
5. **Nulo na Amazônia:** gera menos vizinhos imediatos que o real (521 contra 607 pares), o que torna o p um pouco otimista. A distância entre o observado e a faixa do acaso é grande demais para depender disso.
6. **Medidas exploratórias** (F, S, C, 1985, perda, urbana) não têm correção para múltiplos testes.
7. **Erro do mapa:** a confusão entre pastagem e savana pesa mais no Cerrado e pode esconder uma diferença pequena.

## 6. Diagnóstico da covariável

Script `colecao11/scripts/diagnostico_covariavel_nativa.py`; saídas `diagnostico_covariavel_*.csv`. Não ajusta modelo de riqueza. "Na faixa" = nativa entre os percentis 5 e 95 dos padronizáveis do mesmo domínio, com folga de 2 pontos. Correlações de Spearman, dentro do domínio.

| Bioma | Hexágonos na faixa | Nativa 2024 × 1985 | Nativa 2024 × perda | Nativa × nº de eventos (só padronizáveis) |
|---|---|---|---|---|
| Amazônia | 95% | 0,72 | −0,92 | −0,07 |
| Caatinga | 90% | 0,87 | −0,43 | −0,03 |
| Cerrado | 90% | 0,76 | −0,30 | 0,12 |
| Mata Atlântica | 94% | 0,90 | 0,15 | 0,23 |
| Pampa | 89% | 0,81 | −0,42 | 0,47 |
| Pantanal | 97% | 0,79 | −0,98 | −0,13 |

- **Há sobreposição suficiente nos biomas,** mas não em todos os domínios: Planícies do Bananal (55%), Savana da Amazônia Setentrional (56%) e Floresta Sempre Verde Meridional (66%) são os piores. O Litoral Equatorial Sul tem só 3 padronizáveis.
- **Não pôr nativa de 2024 e perda no mesmo modelo** na Amazônia e no Pantanal: são quase a mesma variável.
- **Vegetação secundária conta como nativa** no uso e cobertura. Com as duas no modelo, os coeficientes ficam ligados; examinar a colinearidade antes de interpretar.
- **A cobertura amostral quase não varia com a nativa** entre os padronizáveis (de −0,05 a 0,17), como esperado depois da padronização.
- **Classe 77:** entra na nativa e no grupo C. É 1,1% da nativa da Caatinga em 2024 e passa de 10% em 53 hexágonos. Separá-la não muda a covariável. Em 2025, é 52% do campo quando C inclui 29 e 32 (coluna `c77_pct_do_campo`); a thread de degradação obteve cerca de 61% porque conta 29 e 32 à parte.

### 6.1 Ano da covariável: 2024 (Mario, 29/12/2026; aplicado em 30/12/2026)

As seções 2 e 6 usam 2024. A troca não muda nenhuma leitura feita com 2025.

| Bioma | Spearman 2024 × 2025 | Hexágonos com diferença acima de 5 pontos |
|---|---|---|
| Amazônia | 0,993 | 31 |
| Caatinga | 0,997 | 45 |
| Cerrado | 0,999 | 92 |
| Mata Atlântica | 1,000 | 1 |
| Pampa | 0,997 | 8 |
| Pantanal | 0,999 | 0 |

- **No Pantanal, a diferença entre os anos era água, não vegetação.** Sobre toda a área mapeada, 58 hexágonos mudavam mais de 5 pontos; sem a água, nenhum. Isso apoia o denominador sem a classe 33.
- **Não misturar anos** no numerador e no denominador: com a água de 2025, 2.255 hexágonos passariam de 100% de nativa.

## 7. Pendências

- [ ] Definir a forma do modelo de riqueza.
- [ ] Testar acesso (estradas, rios, cidades) e unidades de conservação nos mesmos grupos.
- [x] Versionar no GitHub (pull request de 30/12/2026).

**Reprodutibilidade:** semente fixa, hashes e versões em `colecao11/dados/proveniencia*.json`; ajuste do nulo em `ajuste_nulo_espacial_cobertura.csv`.
