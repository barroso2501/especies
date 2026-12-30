# Coleção 11 do MapBiomas por hexágono: passo a passo

**Situação (29/12/2026):** a tabela de áreas (1985, 2000, 2024 e 2025) rodou para o país e foi conferida; resultados em `dados/`. As tabelas `transicoes` e `trajetoria` e o script dos pontos do IFN ainda não rodaram no GEE.

| Arquivo | Para quê |
|---|---|
| `entrada_gee/hex_40k_gee.zip` | grade: 21.884 hexágonos com área no Brasil, `hex_id` preservado |
| `entrada_gee/ifn_pontos_gee.zip` | 22.605 pontos do IFN: 21.890 nós da malha e 715 conglomerados fora dela |
| `gee/colecao11_por_hexagono.js` | área por classe, transições e trajetória por hexágono |
| `gee/colecao11_pontos_ifn.js` | classe em cada ponto do IFN, 2010 a 2025 |
| `gee/ambiente_por_hexagono.js` | relevo, clima e textura do solo por hexágono (rodado para o país em 30/12/2026; plano em `plano_relevo_clima.md`) |
| `scripts/conferir_ambiente.py` | confere o CSV de relevo, clima e solo |
| `scripts/perfil_hexagonos.py` | confere as somas e calcula nativa, perfil F/S/C, perda e estabilidade |
| `scripts/preparar_entradas_gee.py` | gerou os dois zips |

## 1. Subir a grade

1. Abra https://code.earthengine.google.com, aba **Assets**, botão **New**, opção **Shape files**.
2. Escolha `hex_40k_gee.zip`, sem descompactar, e dê o nome `hex_40k_gee_v2`. O asset `hex_40k_gee`, sem `_v2`, contém a grade antiga (15.426 células, coluna `GRID_ID`) e não serve; não precisa apagá-lo. Clique em **Upload** e acompanhe na aba **Tasks**.
3. Quando terminar, confira o endereço: `projects/ee-barroso2501/assets/hex_40k_gee_v2`. Ele já está nos scripts.

## 2. Teste pequeno (14 hexágonos)

1. Cole `colecao11_por_hexagono.js` num script novo. O endereço da grade já está preenchido.
2. Troque para `MODO = 'teste'` e clique em **Run**.
3. No Console, confira se aparecem **21.884** hexágonos no asset e **14** nesta rodada. Se surgir um aviso **PARE**, não inicie as tarefas.
4. Abra a tabela **CONFERÊNCIA 2025** e veja, em cada hexágono:
   - `diferenca_pct` entre -0,1 e 0,1: a soma das classes fecha com a área do hexágono;
   - `fora_da_legenda_ha` igual a 0;
   - `frac_mapeada` perto de `frac_br` (na costa pode ser maior, porque o MapBiomas também mapeia água).
5. No mapa, confira se os hexágonos vermelhos estão no Brasil e no bioma certo.

Se algo falhar, pare aqui e me mande a mensagem de erro ou uma captura do Console.

## 3. País inteiro

1. Deixe `MODO = 'pais'` (já vem assim) e clique em **Run**.
2. Na aba **Tasks**, inicie `area_classes_2024`. É o ano principal das análises; os quatro anos (1985, 2000, 2024 e 2025) já foram rodados. Os anos ficam em `ANOS_REFERENCIA`.
3. Quando terminar, abra a tarefa e anote o consumo em **EECU**. A série de 41 anos deve gastar perto de 14 vezes isso (estimativa por proporção). A conta não comercial básica tem 150 EECU-horas por mês; acima disso as tarefas continuam, mais lentas.
4. Se couber, ligue `areaSerieCompleta`, `transicoes` e `trajetoria` no bloco `EXPORTAR` e rode de novo.

## 4. Pontos do IFN

Suba `ifn_pontos_gee.zip` do mesmo jeito, com o nome `ifn_pontos_gee` (o endereço já está em `colecao11_pontos_ifn.js`), rode com `'teste'` e depois com `'pais'`.

## 4b. Relevo, clima e solo

1. Cole `ambiente_por_hexagono.js` num script novo e clique em **Run**. Ele já vem com `MODO = 'teste'`.
2. No Console, confira **21.884** hexágonos no asset, **14** na rodada e **360** meses de clima, e se a tabela está nas faixas indicadas. Com aviso **PARE**, não siga.
3. Se aparecer erro com `soilgrids`, troque `INCLUIR_SOLO` para `false`.
4. Troque para `MODO = 'pais'`, rode e inicie `ambiente_hexagonos` na aba **Tasks**. Envie o CSV na conversa.

## 5. Trazer os resultados

Baixe do Google Drive a pasta `colecao11_hexagonos` e envie os CSV na conversa. Para rodar por conta própria:

`python perfil_hexagonos.py <pasta_dos_csv> <pasta_saida>`

Leia primeiro `conferencia.txt`: qualquer linha com `ERRO` precisa ser entendida antes de usar as tabelas. O `ERRO` de área mapeada em 84 linhas (21 hexágonos em 4 anos) é esperado: são ilhas, baías e fronteira.

## O que pode quebrar

| Sinal | Causa provável | O que fazer |
|---|---|---|
| `asset not found` | endereço errado ou subida incompleta | conferir na aba Assets |
| CSV só com o cabeçalho | nenhum hexágono encontrado: `ASSET_GRADE` aponta para outro arquivo | conferir se `ASSET_GRADE` termina em `hex_40k_gee_v2` |
| `User memory limit exceeded` numa tarefa | blocos grandes demais | trocar `tileScale: 4` por 8 ou 16, ou rodar com `LOTES = [1]`, depois `[2]`, até 8 |
| `Computation timed out` só no Console | a conferência passou de 5 minutos | exportar a tabela de teste e conferir o CSV |
| `fora_da_legenda_ha` maior que 0 | classe nova na legenda | acrescentar em `CLASSES` e no script Python |

## Limites

- **O indício do IFN não é prova.** Pastagem pode ter árvores isoladas, e campo natural sem árvore é vegetação nativa.
- A maioria dos nós indefinidos não tem data de visita (`ano` = 0). Por isso saem todos os anos, de 2010 a 2025.
- Os cortes de 10% e 70% são provisórios e ficam no script Python. Mudá-los não exige rodar o GEE de novo.

## Reprodutibilidade

Nível atual: scripts reexecutáveis, versão do asset fixada (`coverage_v3`) e hashes das entradas em `entrada_gee/proveniencia_entradas.json`. Versionado no GitHub (pull request de 30/12/2026), menos `ifn_pontos_gee.zip`. Falta guardar o identificador das tarefas do GEE depois da rodada.
