/*
 * Verifica quais produtos do módulo de degradação do MapBiomas a sua conta abre no GEE.
 * Projeto Espécies Ameaçadas, decisão D11. Criado em 28/12/2026; revisto no mesmo dia para
 * a versão 2.1 do módulo (Coleção 11).
 * STATUS: escrito sem acesso ao GEE; ainda não foi executado.
 *
 * Como usar: colar em https://code.earthengine.google.com, clicar em Run e ler a aba Console.
 * O script só lê. Não exporta nem altera nada.
 */

// Pasta de trabalho do módulo para a Coleção 11 (nomes lidos no código público da equipe).
var PASTA_COL11 = 'projects/mapbiomas-brazil/assets/DEGRADATION/COLLECTION-11/';

// Pasta pública oficial.
var PASTA_PUBLICA = 'projects/mapbiomas-public/assets/brazil/lulc/';

// Imagens a testar: nome legível e caminho.
var IMAGENS = [
  ['v2.1 (col. 11) | distância à borda', PASTA_COL11 + 'public/degradation_edge_area_col11_v1'],
  ['v2.1 (col. 11) | idade da borda', PASTA_COL11 + 'public/degradation_edge_age_col11_v1'],
  ['v2.1 (col. 11) | frequência de fogo', PASTA_COL11 + 'public/degradation_fireFrequency_col11_v1'],
  ['v2.1 (col. 11) | tempo desde o fogo', PASTA_COL11 + 'public/degradation_fireAge_col11_v1'],
  ['insumo col. 11 | desmatamento e veg. secundária',
    PASTA_PUBLICA + 'collection11/mapbiomas_brazil_collection11_deforestation_secondary_vegetation_v5'],
  // Controle: a col. 10.1 consta como pública; se ela não abrir, o problema é da conta.
  ['controle col. 10.1 | tamanho do fragmento',
    PASTA_PUBLICA + 'collection10_1/mapbiomas_brazil_collection10_1_degradation_patch_size_v1']
];

// Pede os nomes das bandas de cada imagem. Se vierem, ela existe e abre na sua conta.
IMAGENS.forEach(function (item) {
  ee.Image(item[1]).bandNames().evaluate(function (bandas, erro) {
    if (erro) {
      print('NÃO ABRE | ' + item[0], erro);
    } else {
      print('ABRE     | ' + item[0] + ' | ' + bandas.length + ' bandas', bandas);
    }
  });
});

// O tamanho do fragmento da col. 11 é uma coleção, com uma imagem por ano.
ee.ImageCollection(PASTA_COL11 + 'area').aggregate_array('system:index')
  .evaluate(function (nomes, erro) {
    if (erro) {
      print('NÃO ABRE | v2.1 (col. 11) | tamanho do fragmento', erro);
    } else {
      print('ABRE     | v2.1 (col. 11) | tamanho do fragmento | ' + nomes.length + ' imagens', nomes);
    }
  });

/*
 * O que pode quebrar e como perceber:
 * - "NÃO ABRE" em tudo, inclusive no controle da col. 10.1: login ou projeto do GEE.
 * - "NÃO ABRE" só nos itens v2.1: sem permissão de leitura, ou o caminho mudou.
 *   Pedir à equipe do módulo o caminho oficial.
 */
