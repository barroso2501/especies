---
titulo: Bases de plantas e de ambiente nos hexágonos (documentação de síntese)
grupo: GRADE ESPACIAL
visao_geral: kb/especies_ameacadas.md (D5, D8 a D12)
scripts: documentacao_bases/conferir_bases.py, precisao_coordenadas.py, troca_de_hexagono.py, figura_duas_bases.py (arquivos do projeto)
dados: documentacao_bases/ nos arquivos do projeto
gerado_em: 2026-12-30
status: síntese do que existe; registra o propósito dito pelo Mario (§0)
---

# Bases de plantas e de ambiente nos hexágonos

## 0. Propósito (Mario, 30/12/2026)

- **Pergunta:** usar escalas compatíveis para encontrar padrões de riqueza, vazios e incertezas que falem sobre a diversidade de plantas **conhecida** no Brasil.
- **O hexágono é generalização proposital,** compatível com a incerteza das localizações. A base guardar o hexágono e não o ponto é desenho, não lacuna.
- **Registro não é persistência:** é um evento circunscrito no tempo e no espaço.
- **Teste crítico:** (1) o hexágono absorve bem erros de até 1 km, mas o erro real da maioria dos registros é desconhecido (§2); (2) generaliza o espaço, não o tempo: um hexágono junta coletas de décadas diferentes, e a cobertura é de 2024; (3) o erro residual pesa pouco em padrão regional e mais em hexágono isolado.

Texto completo, com tabelas por bioma e dicionário de colunas: [documento](https://claude.ai/artifact/2mSWChhS1sichcPQKJjsNJ). O Mario definiu em 30/12/2026 que o principal do projeto são as duas bases; os testes de viés e o modelo de riqueza são secundários e servem para dizer até onde elas podem ser usadas.

## 1. Tabelas válidas

| Base | Arquivo |
|---|---|
| Plantas, eventos | `familias_especies/base_6/ocorrencias_flora_integrada_6.parquet` |
| Plantas, por hexágono | `d10_base6/mapas/mapa_flora_integrada_base6_por_hex.parquet`, `d10_base6/niveis/hex_cobertura_base5_base6.parquet`, `colecao11/dados/riqueza_07_por_hexagono.csv` |
| Plantas, por espécie e família | `familias_especies/dados/` |
| Ambiente, uso e cobertura | `colecao11/dados/perfil_hexagonos.csv` |
| Ambiente, degradação | `degradacao/dados/metricas_degradacao_d11_2024.csv` |
| Ambiente, relevo, clima e solo | `colecao11/dados/ambiente_hexagonos_limpo.csv` |
| Rótulos (bioma, domínio, região) | `biomas_2025/dados/hex_biomas_2019_2025.parquet` |

Conferido em 30/12/2026: as seis tabelas nacionais por hexágono (as de plantas, menos a de riqueza padronizada, as três de ambiente e a de rótulos) têm os mesmos 21.884 `hex_id`, sem repetição. A de riqueza padronizada tem 3.182, porque quatro dos 3.186 padronizáveis não têm bioma continental.

## 2. Incerteza das localizações (medida em 30/12/2026)

Registros que cairiam no hexágono errado, por tamanho do erro (simulação, `documentacao_bases/troca_de_hexagono.py`): 0,5 km, 2,9%; 1 km, 5,9%; 3 km, 17,4%; 5 km, 28,5%; 10 km, 54,6%.

- **Incerteza declarada:** 7,7% dos 2.349.183 eventos de nativas do GBIF. Espécimes, 1,6%, mediana de 3.036 m; observações, 58,5%, mediana de 25 m. O filtro já tirou o que passa de 5 km, então a distribuição é truncada. Os espécimes que declaram podem não representar os demais.
- **Coordenada no minuto inteiro** (tolerância de 0,002 minuto nas duas): 14,7% no total; 43,7% de 1941 a 1988, 37,1% de 1989 a 1999, 4,9% desde 2000.
- **speciesLink não medido** (5% dos eventos de nativas).
- Se um dia for preciso voltar ao ponto: os 3.293.391 eventos do GBIF foram reencontrados no bruto pelo `gbifID`, todos no mesmo hexágono da base.

## 3. Padrões e recortes regionais

- **Vazios:** 4.940 hexágonos sem evento de nativas e 8.301 com 1 a 19 (61% do país). É vazio de informação, não de espécies.
- **Recortes regionais** se fazem agregando hexágonos inteiros. Riqueza regional não é soma nem média de hexágonos: recontar espécies e recalcular a cobertura a partir dos eventos. Regiões de áreas diferentes não se comparam direto.
- **Leitura regional, não local:** o hexágono ocupa 2,1 cm em 1:1.000.000.

## 4. Reprodutibilidade

Nível intermediário: scripts reexecutáveis, hashes em `documentacao_bases/proveniencia.json`. Versionado no GitHub (pull request de 30/12/2026), sem a base de eventos. Falta fixar o ambiente. Refazer a base de plantas do zero depende do bruto do speciesLink, que não está no projeto.
