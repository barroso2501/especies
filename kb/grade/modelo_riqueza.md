# Modelo de riqueza por hexágono (30/12/2026)

Modelo aditivo (GAM, distribuição Gama) por bioma: riqueza a 70% de cobertura (S70) em função do esforço, da área terrestre, da nativa de 2024 (curva), da secundária e do fogo, com domínio natural como efeito aleatório e termo espacial de curto alcance. Versão com domínios principal; sem domínios ao lado (decisões do Mario na D10). Documentos: [proposta e critérios](https://claude.ai/artifact/1Y4EQF3CxgwRRQWNBtbfvY); [resultados e teste crítico](https://claude.ai/artifact/MXLBCgS8esZar7yPdBJnmb).

## Resultado com relevo e clima (30/12/2026): este é o que vale
Critério fixado antes dos dados em `colecao11/plano_relevo_clima.md`. Diferença de S70 entre os percentis 75 e 25 de nativa, versão com domínios:

| Bioma | Sem relevo e clima | Com relevo e clima | Leitura |
|---|---|---|---|
| Mata Atlântica | +8% (4 a 13) | +3% (−2 a 8) | inconclusivo: restam 36% do efeito, o intervalo inclui zero, não melhora a previsão em blocos |
| Cerrado | +7% (1 a 13) | +3% (−3 a 10) | inconclusivo: restam 44%; com 500+ eventos, +19% (3 a 37), só como hipótese |
| Amazônia | 0% (−5 a 5) | 0% (−6 a 7) | sem associação detectada |
| Caatinga | −2% (−7 a 3) | −4% (−10 a 2) | sem associação detectada |

**Nenhum bioma mostra associação robusta entre nativa e riqueza registrada.** Na Mata Atlântica a evidência pende contra um efeito próprio da nativa, sem excluí-lo. Relevo e clima explicam de 35% a 52% da variação da nativa; com médias por hexágono, os efeitos não se separam bem. Areia do solo, só como sensibilidade, não muda a leitura.

## Resultado antes do controle de relevo e clima
Diferença de S70 entre os percentis 75 e 25 de nativa do bioma, com o mesmo esforço (intervalo de 95%):

| Bioma | Com domínios | Sem domínios | Sem o esforço | Leitura |
|---|---|---|---|---|
| Mata Atlântica | +8% (4 a 13) | +8% (4 a 13) | +36% | passou nos critérios de então; caiu com relevo e clima |
| Cerrado | +7% (1 a 13) | +7% (1 a 14) | +15% | indício: não melhora a previsão em blocos com o termo espacial; Holm 0,30 |
| Amazônia | 0% (−5 a 5) | 0% (−5 a 5) | −27% | sem associação detectada |
| Caatinga | −2% (−7 a 3) | 0% (−5 a 5) | +10% | sem associação detectada |

Pampa e Pantanal: inconclusivos (71 e 55 hexágonos). Secundária e fogo: nenhuma associação passou nos critérios; na Mata Atlântica a secundária não se separa da nativa.

## Teste crítico
1. Na contraprova (riqueza observada, sem corte de cobertura) o efeito cai para +3% na Mata Atlântica e +1,5% no Cerrado: tamanho real incerto.
2. O esforço pode estar retirando riqueza real, se coletores vão a lugares ricos.
3. Associação, não causa: nativa de 2024, coletas de muitas décadas.
4. Acesso, unidades de conservação e fertilidade do solo seguem fora do modelo; o clima tem célula de 4,6 km.
5. Levantamentos de uma espécie só distorcem a S70 (H-85_47: 2.016 eventos, 73% de uma única espécie, S70 de 1,5). Sem hexágonos em que uma espécie soma 20% ou mais, a Mata Atlântica se mantém e o Cerrado cai para +5%, com intervalo que inclui zero.
6. S70 descreve as espécies comuns; nada aqui vale para ameaçadas raras.

## Arquivos
`colecao11/modelo_riqueza/` (dados, efeitos, validação em blocos, curva, figura, versões) e `colecao11/scripts/` (`preparar_dados_modelo.py`, `modelo_riqueza.R`, `figura_modelo_riqueza.py`, `modelo_ambiente.R`, `conferir_ambiente.py`). Relevo, clima e solo: `colecao11/dados/ambiente_hexagonos_limpo.csv`.

**Pendente:** acesso (estradas, rios) e unidades de conservação. Versionado no GitHub (pull request de 30/12/2026).
