# Protótipo navegável do Atlas

**Versão congelada: 0.1.0, de 31/12/2026.** Ver `CONGELADO.md`: o que mudou em relação à versão avaliada, entradas que não estão aqui e pendências.

Protótipo de 31/12/2026 para avaliação. Não altera o Atlas publicado nem a ficha aprovada (`../atlas_piloto`).

- `pagina/`: site pronto (HTML, CSS, JavaScript e dados em JSON), sem etapa de compilação. Funciona no GitHub Pages copiando a pasta.
- `montar.sh <clone de chapadas-jalapao>`: refaz os JSON. Precisa de Python 3 e Node. `proveniencia.json` guarda o commit do Atlas e o SHA-256 de cada JSON.
- Para abrir no computador: `cd pagina && python3 -m http.server` e abrir http://localhost:8000. Abrir o arquivo direto não funciona, porque o navegador bloqueia a leitura dos dados.
- Números novos: os das montanhas (abaixo) e o cruzamento 3 x 3 (trajetória da nativa x história da coleta, classes da D13 e D14). O script para se ele não bater com a ficha.
- Ficha completa só para o Chapadão Ocidental Baiano (uid 21). Para outra: gerar `ficha.json` no atlas_piloto, copiar o relevo de `docs/detalhe/` e incluir o uid em `COMPLETAS`, em `atlas.js`. A frase de abertura e o título da aba Ambiente foram escritos para esta chapada e precisam de revisão.

O que pode quebrar: se um JSON faltar, a tela mostra "Não consegui carregar". Se a base de flora ou a grade mudar, `montar.sh` para com "cruzamento não bate com a ficha".

Navegação por tipo de feição (31/12/2026): Chapadas (41 unidades), Montanhas, Carste carbonático e Rochas ferruginosas (primeiros números) e Outras (a definir). Para prever um tipo novo, acrescente uma linha em `TIPOS` e um texto em `PREP`, em `atlas.js`. "Atlas das Paisagens" é o nome provisório escolhido pelo Mario em 31/12/2026.

## Montanhas

`scripts/preparar_montanhas.py` refaz `pagina/montanhas.json` e `dados/montanhas/`. Os comandos e os dois arquivos do IBGE (macrocompartimentos 1:1.000.000 e geomorfologia 1:250.000, 2026) estão no começo do script; os SHA-256 e as versões das bibliotecas, em `dados/montanhas/proveniencia.json`. Os arquivos do IBGE não estão guardados aqui: baixam de geoftp.ibge.gov.br (24 MB e 534 MB).
- Regra: hexágono com ao menos 50% de montanha. São 343, que cobrem 65% das montanhas; 24% da área deles é entorno.
- Teste do corte: com um terço, ou com todas as montanhas ponderadas pela área, a parte bem amostrada vai de 41% para 38% e 37%.
- Provisório: a divisão em unidades, que usa o nome da unidade geomorfológica com mais montanha no hexágono.
- O que pode quebrar: se o IBGE mudar o nome da camada ou da classe "Montanhas", o script para ou devolve zero polígonos.

## Fichas de Montanhas, Carste carbonático e Rochas ferruginosas

`python scripts/preparar_recortes.py <project-files> <especies_hex_chapadas.csv>` refaz `pagina/recortes.json` em segundos, depois de `preparar_montanhas.py`. SHA-256 das entradas em `dados/proveniencia_recortes.json`. A definição do carste e do ferro está em `../atlas_carste/LEIA-ME.md`.
- "Resto dos mesmos domínios": demais hexágonos dos domínios do recorte, com peso para cada domínio contar o mesmo que conta no recorte. Por isso difere da coluna `resto` de `atlas_carste/dados/ficha_50/descritores.csv`, que não tem peso.
- Carste: a página usa os 377 hexágonos; a ficha de `atlas_carste`, 375. A maior diferença é de 2 pontos, na nativa dentro de APA.
- Ferro: Pará (33) e Minas e Bahia (19) sempre separados, em contagem de hexágonos, sem barra de comparação com o resto.
- Cavidades: só o total por recorte. `recortes.json` não tem contagem por hexágono nem coordenadas.
- O que pode quebrar: lista de hexágonos de outra grade ou descritor que não bata com o Brasil da ficha param o script.

## Três níveis e tabela de espécies (31/12/2026)

- Resumo, Destaques e Dados são níveis do mesmo recorte, com os mesmos valores. O nível vai no fim do endereço: `#carste~1`, `~2`, `~3`.
- `python scripts/preparar_especies.py <project-files> <especies_hex_chapadas.csv>` refaz `pagina/esp/` em cerca de 15 s (requer duckdb, geopandas). Roda depois de `preparar_recortes.py`.
- Entram as 32.610 espécies nativas com registro na base _6, ameaçadas incluídas (decisão do Mario): 1.268.259 pares espécie x hexágono. São 36 tabelas (5,0 MB no total) e 64 pedaços de mapa (2,7 MB no total; até 57 kB cada). Cada um só é baixado quando a tela pede.
- Fora: exóticas e registros só até gênero, porque a ficha conta só nativas até espécie.
- A posição é o hexágono, nunca a coordenada. O script confere que nenhuma espécie sumiu e que o total por chapada é igual ao do Atlas publicado.
- `scripts/preparar_relevo_leve.py` gera o relevo da primeira tela: 338 kB em vez de 1,9 MB.
- O que pode quebrar: se `esp/` faltar, só o nível Dados avisa que a tabela não carregou.


## Página de início (31/12/2026)

- Endereço `#inicio`, que também abre quando o link não traz nada depois do `#`. Os demais endereços abrem direto, sem passar por ela.
- Textos e desenho em `pagina/inicio.js`; mapas e números em `pagina/inicio.json`; recortes das pranchas em `pagina/img/`.
- Refazer: `python3 scripts/preparar_inicio.py <pasta com as três imagens> <pasta dados/ do repositório especies>`, depois de `preparar_especies.py` e `preparar_recortes.py`. Os resumos dos arquivos de entrada ficam em `dados/proveniencia_inicio.json`.
- O que pode quebrar: se a base ou a lista da Flora e Funga do Brasil mudar, o script para com erro caso um dos nomes mostrados deixe de ser sinônimo de *Blepharocalyx salicifolius*. Os textos "5,9 milhões", "3,5 milhões", "2,5 milhões", "6%" e "29%" estão escritos em `inicio.js` e precisam de revisão manual.
- Marca do MapBiomas: a página não usa nem redesenha o logo. Só a malha de hexágonos do projeto e cores próximas da paleta.
- Pranchas: **não estão nesta versão**. Licença da digitalização em verificação; ver `CONGELADO.md`.
