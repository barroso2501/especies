# Plano: a associação entre nativa e riqueza resiste a relevo e clima?

**Situação (30/12/2026):** plano aprovado pelo Mario, com solo só como sensibilidade, antes de extrair qualquer dado de relevo, clima ou solo. Executado no mesmo dia. Se algo mudar depois de ver os resultados, a mudança será registrada aqui com data e motivo.

**Pergunta principal:** na Mata Atlântica, a diferença de +8% (4 a 13) na riqueza a 70% de cobertura entre hexágonos com 22% e 62% de nativa se mantém entre hexágonos de relevo e clima parecidos? O Cerrado (+7%, 1 a 13) é a segunda pergunta. Amazônia e Caatinga entram só como descrição, porque não havia associação a testar.

## Resultado (30/12/2026)

O critério foi aplicado sem mudanças. **Mata Atlântica: inconclusivo** (de +8% para +3%, −2 a 8; restam 36% do efeito). **Cerrado: inconclusivo** (de +7% para +3%, −3 a 10; restam 44%). Tabelas em `modelo_riqueza/ambiente_*.csv`; script `scripts/modelo_ambiente.R`.

## Variáveis

| Variável | Papel | Fonte | Período | Por quê |
|---|---|---|---|---|
| Declividade média (graus) | principal | MERIT DEM, ~90 m | estático | a nativa tende a restar em terreno íngreme (hipótese a testar) |
| Altitude média (m) | principal | MERIT DEM | estático | resume temperatura e troca de floras |
| Precipitação anual (mm) | principal | TerraClimate, ~4,6 km | 1991–2020 | água disponível |
| Déficit hídrico anual (mm) | principal | TerraClimate | 1991–2020 | seca; separa lugares com a mesma chuva |
| Sazonalidade da chuva (%) | sensibilidade | TerraClimate | 1991–2020 | distribuição da chuva no ano |
| Temperatura média (°C) | sensibilidade, no lugar da altitude | TerraClimate | 1991–2020 | repete muito a altitude; não entram juntas |
| Desvio-padrão da altitude (m) | sensibilidade, no lugar da declividade | MERIT DEM | estático | heterogeneidade do relevo |
| Areia, 0 a 30 cm (%) | sensibilidade | SoilGrids 2.0, 250 m | estático | ver a seção Solo |

As quatro principais entram em curvas suaves (até 3 graus de liberdade cada), iguais em todos os biomas. Não haverá seleção de variáveis pelo resultado. As médias usam só a parte terrestre mapeada em 2024, a mesma base da % de nativa.

**Por que o MERIT:** ele corrige a altura das árvores. Num modelo de elevação que ainda contém a copa, a floresta alteraria a declividade, e o controle carregaria parte da própria nativa. A correção reduz o problema, não o elimina. A licença gratuita é não comercial (CC BY-NC) ou ODbL.

**Limite do clima:** a célula de 4,6 km não vê vales e encostas, e a base não capta bem o efeito local do relevo sobre a chuva. Na Serra do Mar isso importa.

## Solo

Dá para incluir na mesma rodada, e o script já extrai areia e argila. Fica **só como sensibilidade**, por dois motivos:

1. O SoilGrids é um mapa previsto por modelo, e entre os preditores há uso da terra e índices de vegetação. Controlar por ele pode retirar parte do próprio efeito da nativa.
2. pH e carbono ficam de fora de propósito: calagem e conversão os alteram. A textura muda menos com o uso.

**Lacuna declarada:** fertilidade e profundidade do solo continuam sem controle. O teste com areia não autoriza dizer que o solo foi controlado.

## Como será testado

Mesmo modelo já ajustado: Gama, esforço, domínios, termo espacial, com e sem domínios. Compara-se o modelo com nativa e o modelo com nativa, relevo e clima, **nos mesmos hexágonos**. Entram hexágonos com pelo menos 80% da terra com dado de relevo e de clima.

| Leitura | Condição, na Mata Atlântica, versão com domínios |
|---|---|
| **Resiste** | (a) a diferença fica com pelo menos metade do tamanho original, em escala logarítmica (cerca de +4%), e o intervalo de 95% não inclui zero; (b) o mesmo vale sem domínios; (c) o sinal é positivo sem o termo espacial e com 500 eventos ou mais; e (d) somar a nativa a relevo e clima melhora a previsão nos blocos deixados de fora |
| **Não resiste** | a diferença cai para menos de um quarto do original (cerca de +2%) ou muda de sinal, e o intervalo ainda exclui o valor original |
| **Não separável** | o intervalo fica tão largo que nem o efeito original (+8%) se distinguiria de zero |
| **Inconclusivo** | qualquer outro caso |

As sensibilidades não mudam a leitura; se discordarem dela, isso é relatado junto. No Cerrado vale a mesma tabela, com o efeito original de lá.

## Teste crítico do plano

1. **"Inconclusivo" é um desfecho provável.** O erro atual já é de cerca de 2 pontos. Se relevo e clima explicarem metade da variação da nativa, ele sobe para cerca de 3, e só um efeito acima de 6% excluiria zero.
2. **Resistir não prova causa.** Acesso, unidades de conservação e fertilidade continuam de fora, e a nativa de 2024 continua posterior a muitas coletas.
3. **Não resistir não prova que a nativa não importa.** Se a floresta só restou nas encostas, os dados não separam as duas coisas.
4. **A média do hexágono esconde o arranjo interno.** Dois hexágonos com a mesma declividade média podem ter a floresta na encosta ou no vale. Comparar o relevo dentro e fora da nativa seria outra extração.
5. **O corte de metade é uma convenção**, escolhida antes dos dados, sem base estatística própria.

## Arquivos e reprodutibilidade

`gee/ambiente_por_hexagono.js` (extração) e `scripts/conferir_ambiente.py` (conferência). O script do GEE foi executado fora do GEE, com a biblioteca oficial e dados sintéticos: 111 valores iguais ao cálculo direto. O teste de 14 hexágonos no GEE (Mario, 30/12/2026) passou na conferência: faixas, unidades e coberturas corretas, e parte terrestre igual à do perfil (diferença máxima de 0,0008). O país rodou no mesmo dia e passou na conferência (`dados/conferencia_ambiente.txt`): 21.841 de 21.884 hexágonos com dado suficiente; dos outros 43, a maioria é ilha ou fração mínima de costa ou fronteira, e quatro ficam na Amazônia, com 73% a 80% da terra coberta pelo relevo. Nível: períodos e versões fixados no script. Versionado no GitHub (pull request de 30/12/2026). Falta guardar o identificador da tarefa.

Fontes: [MERIT DEM](https://developers.google.com/earth-engine/datasets/catalog/MERIT_DEM_v1_0_3), [TerraClimate](https://developers.google.com/earth-engine/datasets/catalog/IDAHO_EPSCOR_TERRACLIMATE), [SoilGrids 2.0](https://soil.copernicus.org/articles/7/217/2021/), [SoilGrids no GEE](https://gee-community-catalog.org/projects/isric/).
