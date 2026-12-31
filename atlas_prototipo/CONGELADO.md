# Atlas das Paisagens, protótipo: versão congelada 0.1.0

Data: 31/12/2026. O nome "Atlas das Paisagens" é provisório. O conteúdo não muda mais nesta versão; correções entram numa versão nova.

Os arquivos de `pagina/` foram conferidos por SHA-256 com a versão avaliada do protótipo. Para conferir esta cópia: `cd atlas_prototipo && sha256sum -c SHA256SUMS`.

## Diferenças em relação à versão avaliada

- **Sem as imagens da Flora Brasiliensis:** a prancha da capa, três folhas e um trecho do texto impresso (cinco arquivos em `pagina/img/`) saíram, e a imagem de teste da capa também. A página usa hexágonos e texto no lugar.
- Mudaram só `pagina/inicio.js` e `pagina/atlas.js`. Dados e números são os mesmos.
- **Para incluir as imagens depois:** gerar `pagina/img/` com `scripts/preparar_inicio.py`, trocar `PRANCHAS=false` por `true` no começo de `pagina/inicio.js` e tirar `atlas_prototipo/pagina/img/` do `.gitignore`.

## Espécies

`pagina/esp/` traz as 32.610 espécies nativas com registro e os hexágonos de 400 km² em que cada uma foi coletada, ameaçadas incluídas. Decisão de Mario Barroso em 31/12/2026, porque a informação já é pública nas fontes. Não há coordenada, coletor nem identificador de registro.

## Pendências para a próxima leva

- **Pranchas da Flora Brasiliensis:** a obra está em domínio público, mas as condições de uso das cópias digitais (CRIA e Jardim Botânico de Missouri) não foram confirmadas. Falta perguntar ao CRIA.
- **Licença do MapBiomas:** as páginas consultadas divergem entre CC BY 4.0 e CC BY-SA. Falta confirmar e definir a licença destas tabelas.
- **MERIT DEM** (altitude e declividade): CC BY-NC 4.0 ou ODbL 1.0.
- **WDPA, CECAV e CANIE:** só há resultados agregados aqui; falta conferir os termos de uso.
- **Marca MapBiomas:** a página não usa o logo e diz que não é produto oficial da rede. Falta confirmar com o MapBiomas o uso do nome e das cores próximas da paleta.
- **Nome do Atlas:** provisório.

## Reprodutibilidade: nível intermediário

A página funciona só com esta pasta. **Refazer os dados não:** os scripts pedem entradas que não estão no repositório.

- Base de ocorrências `_6` e `degradacao_hexagonos.csv` (hash em `../ARQUIVOS_FORA_DO_REPOSITORIO.md`).
- `atlas_piloto/` e `atlas_carste/` (ficha piloto, proteção e recortes de carste e ferro), nos arquivos do projeto.
- Clone de `barroso2501/chapadas-jalapao`, no commit gravado em `proveniencia.json`.
- Mapas do IBGE, com os endereços em `LEIA-ME.md`.

Os hashes das entradas estão em `dados/proveniencia*.json`. Falta um arquivo único com as versões das bibliotecas.
