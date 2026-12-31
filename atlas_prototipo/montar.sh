#!/bin/sh
# Refaz os dados da página. Uso: sh montar.sh <clone de chapadas-jalapao>   (rodar de dentro de atlas_prototipo)
set -e
T=$(mktemp -d)
node scripts/extrair_textos.js "$1/docs/index.html" "$T/textos.json"
python3 scripts/preparar_dados.py "$1" ../atlas_piloto/dados/302_chapadao_ocidental_baiano "$T/textos.json" ../vazios/dados/hexagonos_coleta_perda.csv pagina
