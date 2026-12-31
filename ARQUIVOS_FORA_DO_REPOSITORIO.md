# Arquivos que ficam fora deste repositório

O repositório é público. Os arquivos abaixo existem nos arquivos do projeto e não estão aqui. O sha256 permite confirmar que uma cópia é a mesma usada nas análises.

## Ocorrências por espécie e hexágono (inclui ameaçadas); derivadas do GBIF e do speciesLink

| Arquivo | sha256 |
|---|---|
| `familias_especies/base_6/copias_a_revisar.parquet` | `5591ccf833900e0bd5f64379a05944a17e4a2b3aa3a61f89aeaa8337a05d3244` |
| `familias_especies/base_6/ocorrencias_flora_integrada_6.parquet` | `1f6542863f47690101dea3b79dd0e9b96c123929ee48ed2dcfdec0c24106f4cf` |
| `familias_especies/duplicacao/amostra_60.csv` | `5b13808977d166cfea84d9138c1997e94e366b7e2afa2112ff7fc82e41b67cc0` |
| `familias_especies/duplicacao/duplicatas_gbif.parquet` | `74fa63c46b48bccbcd0fa507f0913eb7b5b3bb04cbc155fa266199264a6da961` |
| `ocorrencias_flora_integrada.zip` | `a99022377b015fe9d7670a20dd42e2012db4b7ac1204db583109f471d8bb14a3` |

## Download bruto do GBIF: refazer em https://doi.org/10.15468/dl.4qrtve

| Arquivo | sha256 |
|---|---|
| `0010018-261214114630708.zip (seis partes unidas)` | `045fc67fe9dc570ebc4002025d3fedcba3760fa3821904b2a193654923d21c85` |

## Estudo de caso de *Chresta curumbensis*: liga espécie a local, e traz coletores e coordenadas

| Arquivo | sha256 |
|---|---|
| `familias_especies/comparacao_tese_chresta/comparacao_tese_base.png` | `01d9c1b5bbb6f756c10c1906c1b7fff332564a79b12ec431b108dfb389d7bc57` |
| `familias_especies/comparacao_tese_chresta/exsicatas_tese.csv` | `bcebcf975a07145174f183b1b5f1e6e4e9aeefa65fd002db5938013b956f22ec` |
| `familias_especies/comparacao_tese_chresta/gbif_registros.csv` | `8e65f31410f0ab527e48cf96e024944180920828a10fed436d62f3a2b3e514e7` |
| `familias_especies/comparacao_tese_chresta/pontos_fig19A.csv` | `07bd88eb5d303ef7e6fbb33b0f955f1d78dd037dc973e31a69b8b04e75c56a1c` |
| `familias_especies/estado_hexagonos_chresta/comparacao_com_a_regiao.csv` | `44b789609e2166d5170bdc432aee3cc9aabb9f2f48f662c2ce44dca087ad36af` |
| `familias_especies/estado_hexagonos_chresta/estado_hexagonos.png` | `e034b0febc733abee6d16fb0128e1a3014827db62a4c8af8193ba9aadcd14b0c` |
| `familias_especies/estado_hexagonos_chresta/hexagonos_com_registro.csv` | `22ec243893e34ebcf35f942f9e07bcb1eddde5894cefa431611e2a05aedcede4` |
| `familias_especies/estado_hexagonos_chresta/proveniencia.json` | `e4b2e233bb21f031e586d5aff3d65e3555390177693099f67d04f20d010b6d5c` |
| `familias_especies/estado_hexagonos_chresta/regiao_de_comparacao.csv` | `d7d005fc97adb204cd32b9a9287651d8028c522429d13c72670fe75429f1cdca` |
| `familias_especies/mapas/chresta_curumbensis.png` | `98908cc36cd09578545031093548854fe5eae270c27c2fa99ef6a427939064aa` |

## Inventário Florestal Nacional (Serviço Florestal Brasileiro): baixar em https://dados.florestal.gov.br

| Arquivo | sha256 |
|---|---|
| `colecao11/entrada_gee/ifn_pontos_gee.zip` | `cbaf58e313d507b78c3287368ef56d8f7520a30dbb98442943d7dfd578e42681` |
| `especies_por_uf_ifn_brasil_21_05_2024.csv` | `0db29b7bc1283399d09402ec0ef231a57fb5aab766d9db897d987ffa451a6308` |
| `ifn/brutos/atualizacao_ifn_D7_2026-12-20.zip` | `77c0bbe1939172fd0092a5d233672ef35642cf764ef905919d3ecfa4ebef1aeb` |
| `ifn/brutos/dadosabertos_snif_dap_10_por_uf_2024_sfb_29052025.zip` | `647dfecd656f13b6deb8b6f2c33b7b0b81fd2f1e560e31d7077826e9c3f402c0` |
| `ifn/brutos/dap_5.zip` | `83739c53b37ad5bf96cbb7ef620a66302380af79aadf4fb09afa742a5f4faed3` |
| `ifn/brutos/dap_5_mg.csv` | `ba4d5b436b60d57b58113a8d3970da22a93ccc30290b66a9be472af2a87e929f` |

## IBGE e geobr, camadas de terceiros

| Arquivo | sha256 |
|---|---|
| `ifn/insumos/states_2020_simplified_geobr_v2.0.0.parquet` | `008a0e967eb4664442e7c3cdc2bf2272e58a3c839d353b5aa562201f5652c7a2` |
| `territorio_brasileiro/dmRgNtTrBmBr_v2025_vetor_e250K.zip` | `990139c77f92cd29adc948e2b48b3f2f405d8c39e782e06f7352e06b924ee76c` |

## Arquivo grande (42 MB): saída bruta do GEE; refazer com `degradacao/scripts/degradacao_por_hexagono.js`

| Arquivo | sha256 |
|---|---|
| `degradacao_hexagonos.csv` | `6ac1c8274d5673687d8423355aad8e1ccf262a907f0ce4651f094479b453197d` |

## Atlas das Paisagens

- **Exceção às ocorrências (31/12/2026):** por decisão de Mario Barroso, `atlas_prototipo/pagina/esp/` publica as espécies nativas por hexágono de 400 km², ameaçadas incluídas. A base de eventos continua fora.
- **Imagens da Flora Brasiliensis** (`atlas_prototipo/pagina/img/`): fora até a licença ser confirmada.
- **`atlas_piloto/` e `atlas_carste/`:** entradas dos scripts, só nos arquivos do projeto.

## Também fora, sem hash

- **speciesLink, dados brutos e preparados:** não estão nem nos arquivos do projeto. Refazer com `scripts/baixar_specieslink.py`, que exige chave de API própria.
- **`familias_especies/dados_base5/`:** panorama antigo, da base _5, substituído por `familias_especies/dados/`.
- **`territorio_brasileiro/liv102232.pdf`** e pacotes zip que só repetiam arquivos já soltos.

## Diferenças propositais entre a KB daqui e a do projeto

- `kb/ocorrencias/inaturalist.md`: o nome de uma instituição virou "produtos institucionais" (duas vezes).
- `kb/grade/modelo_riqueza.md`: foi retirado o nome de uma espécie ameaçada citada junto ao código do hexágono.
