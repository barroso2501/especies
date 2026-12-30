/*
 * degradacao_classe77_caatinga.js    (Google Earth Engine, Code Editor)
 * Projeto Espécies Ameaçadas, decisão D11 (Mario, 29/12/2026): a classe 77 fica em campo (C) e aparece separada na Caatinga.
 * STATUS: rodado no GEE pelo Mario e conferido em 29/12/2026.
 *
 * POR QUE EXISTE: o CSV do país soma a 77 (Formação Herbácea e Arbustiva) ao resto do campo. Este script extrai só a 77,
 * com as mesmas regras. O campo sem a 77 sai depois por subtração: C do país menos a coluna daqui.
 *
 * COMO USAR
 *   1. Cole no Code Editor e rode. "Hexágonos nesta rodada" tem de ser 2186.
 *   2. Na aba Tasks, inicie degradacao_classe77_caatinga e envie o CSV na conversa.
 */

// ===== 1. ENTRADAS =====
var ASSET_GRADE = 'projects/ee-barroso2501/assets/hex_40k_gee_v2';    // a mesma grade do CSV do país
var ANOS = [1985, 2000, 2024, 2025];                                  // os mesmos anos do CSV do país
var PASTA_DRIVE = 'degradacao_hexagonos';

var DEG = 'projects/mapbiomas-brazil/assets/DEGRADATION/COLLECTION-11/';
var LULC = 'projects/mapbiomas-public/assets/brazil/lulc/collection11/';
var cobertura  = ee.Image(LULC + 'mapbiomas_brazil_collection11_coverage_v3');
var secundaria = ee.Image(LULC + 'mapbiomas_brazil_collection11_deforestation_secondary_vegetation_v5');
var fogo       = ee.Image(DEG + 'public/degradation_fireFrequency_col11_v1');    // nº de queimas x 100 + classe

var AREA_HA = ee.Image.pixelArea().divide(10000);      // área de cada pixel, em hectares
var PROJECAO = cobertura.select(0).projection();       // pixel original do MapBiomas, sem reamostrar

// A 77 só ocorre em hexágonos cujo bioma dominante é a Caatinga (conferido na tabela de áreas de 1985, 2000 e 2025).
var grade = ee.FeatureCollection(ASSET_GRADE).filter(ee.Filter.eq('bioma', 'Caatinga'));

// ===== 2. MÉTRICAS DE UM ANO: cada banda guarda a área do pixel que cumpre a condição, e zero no resto =====
function bandasDoAno(ano) {
  var e77 = cobertura.select('classification_' + ano).unmask(0, false).eq(77);

  // Fogo: a divisão por 100 recupera o número de queimas acumuladas desde 1985.
  var fogoBruto = fogo.select('fire_frequency_' + ano);
  var queimas = fogoBruto.unmask(0, false).divide(100).floor();

  // Tamanho do fragmento em hectares, só para descrição. Sem valor = fragmento com menos de 0,5 ha.
  var frag = ee.Image(DEG + 'area/degradation_patch_size_col11_' + ano + '_v1').select(0);
  var temFrag = frag.mask();
  frag = frag.unmask(0, false);

  var bandas = [];
  function guardar(condicao, nome) {
    bandas.push(AREA_HA.multiply(condicao).unmask(0, false).toDouble().rename(nome));
  }
  guardar(e77, 'nat_77');                                        // área total da classe 77
  guardar(e77.and(queimas.gte(1)), 'fogo1_77');                  // queimou ao menos uma vez
  guardar(e77.multiply(queimas), 'fogosoma_77');                 // hectares x queimas, para a frequência média
  guardar(e77.and(fogoBruto.mask().not()), 'semfogo_77');        // CONTROLE: deve ser zero
  guardar(e77.and(temFrag).and(frag.lte(50)), 'frag50_77');
  guardar(e77.and(temFrag).and(frag.lte(100)), 'frag100_77');
  guardar(e77.and(frag.gt(1000)), 'frag1000m_77');
  guardar(e77.and(temFrag.not()), 'semfrag_77');                 // somar a frag50 e frag100

  // Vegetação secundária só existe a partir de 1987. 3 = secundária; 5 = recuperação para secundária.
  if (ano >= 1987) {
    var sec = secundaria.select('classification_' + ano).unmask(0, false);
    guardar(e77.and(sec.eq(3).or(sec.eq(5))), 'sec_77');
  }
  return ee.Image.cat(bandas);
}

// ===== 3. SOMA POR HEXÁGONO =====
function tabelaDoAno(ano) {
  return bandasDoAno(ano).reduceRegions({
    collection: grade.select(['hex_id', 'bioma', 'frac_br']),
    reducer: ee.Reducer.sum(), scale: 30, crs: PROJECAO, tileScale: 8
  }).map(function (f) { return f.setGeometry(null).set('ano', ano); });
}
var tabela = ee.FeatureCollection(ANOS.map(tabelaDoAno)).flatten();

// ===== 4. EXPORTAÇÃO =====
Export.table.toDrive({
  collection: tabela, description: 'degradacao_classe77_caatinga', folder: PASTA_DRIVE,
  fileNamePrefix: 'degradacao_classe77_caatinga', fileFormat: 'CSV',
  selectors: ['hex_id', 'bioma', 'frac_br', 'ano', 'nat_77', 'fogo1_77', 'fogosoma_77', 'semfogo_77',
              'frag50_77', 'frag100_77', 'frag1000m_77', 'semfrag_77', 'sec_77']
});

// ===== 5. CONFERÊNCIA =====
print('Hexágonos nesta rodada (deve ser 2186). SE FOR 0, NÃO EXPORTE: o CSV sairá vazio.', grade.size());

/*
 * O QUE PODE QUEBRAR E COMO PERCEBER
 * - Hexágonos = 0: o asset da grade mudou ou perdeu a coluna bioma.
 * - "User memory limit exceeded": trocar tileScale de 8 para 16.
 * - Conferência que farei no CSV: nat_77 tem de bater com a classe 77 da tabela de áreas, e nenhuma coluna pode passar
 *   da coluna C correspondente do CSV do país.
 * - sec_77 vazio em 1985 é o esperado: o produto começa em 1987.
 */
