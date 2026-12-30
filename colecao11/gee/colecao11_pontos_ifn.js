/*
 * colecao11_pontos_ifn.js    (Google Earth Engine, Code Editor)
 *
 * O QUE FAZ: em cada ponto do Inventário Florestal Nacional (IFN), extrai a classe da Coleção 11 do MapBiomas em cada ano de
 * 2010 a 2025, de duas formas: no pixel do ponto e num círculo de 100 m em volta (o conglomerado do IFN ocupa cerca disso).
 *
 * PARA QUE SERVE: dar um INDÍCIO de quais nós da malha sem árvores registradas não tinham mesmo árvores. Não é prova:
 *   - pastagem e lavoura podem ter árvores isoladas com DAP de 10 cm ou mais;
 *   - campo natural não tem árvores e é vegetação nativa;
 *   - o MapBiomas erra, sobretudo entre pastagem e savana no Cerrado.
 *
 * Saem todos os anos porque a maioria dos nós indefinidos não tem data de visita (coluna ano = 0). A escolha do ano, a
 * calibração com os nós de situação conhecida e a leitura do resultado são feitas depois, fora do GEE.
 *
 * COMO USAR: suba ifn_pontos_gee.zip como asset, ajuste ASSET_PONTOS, rode com MODO = 'teste' e depois com MODO = 'pais'.
 */

// ---------- O que você pode mudar ----------
var ASSET_PONTOS = 'projects/ee-barroso2501/assets/ifn_pontos_gee';   // nome a usar na subida
var MODO = 'teste';                                                // 'teste' = 10 pontos no Console; 'pais' = exporta os 22.605
var RAIO_M = 100;                                                  // raio do círculo em volta do ponto, em metros
var PASTA_DRIVE = 'colecao11_hexagonos';

// ---------- Dados do MapBiomas ----------
var ASSET_MAPBIOMAS = 'projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3';
var mapbiomas = ee.Image(ASSET_MAPBIOMAS);
var PROJECAO = mapbiomas.select(0).projection();                   // pixel original de 30 m, sem reamostrar
var ANOS = [];
for (var a = 2010; a <= 2025; a++) { ANOS.push(a); }

// Junta os 16 anos numa imagem só, com um nome de banda por ano. Onde não há mapeamento, coloca 0.
function empilhar(prefixo) {
  return mapbiomas.select(ANOS.map(function (y) { return 'classification_' + y; }),
                          ANOS.map(function (y) { return prefixo + y; })).unmask(0, false).toInt();
}

// ---------- Pontos ----------
var COLUNAS_PONTO = ['pt_id', 'ua', 'uf', 'malha', 'situacao', 'coord', 'ano', 'hex_id'];
var pontos = ee.FeatureCollection(ASSET_PONTOS).select(COLUNAS_PONTO);
print('Pontos no asset (devem ser 22.605):', pontos.size());
if (MODO === 'teste') {
  // Cinco pontos com árvore registrada e cinco classificados como zero, para olhar no mapa
  pontos = pontos.filter(ee.Filter.eq('situacao', 'com_arvore')).limit(5)
    .merge(pontos.filter(ee.Filter.eq('situacao', 'zero')).limit(5));
}

// ---------- 1. Classe no pixel do ponto: colunas p2010 a p2025 ----------
var comPixel = empilhar('p').reduceRegions({
  collection: pontos, reducer: ee.Reducer.first(), scale: 30, crs: PROJECAO
});

// ---------- 2. Classes no círculo: colunas e2010 a e2025, em texto do tipo "3:30.50;15:4.40" (classe:nº de pixels) ----------
var circulos = comPixel.map(function (f) { return f.buffer(RAIO_M); });
var comEntorno = empilhar('e').reduceRegions({
  collection: circulos, reducer: ee.Reducer.frequencyHistogram(), scale: 30, crs: PROJECAO
});
var COLUNAS_PIXEL = ANOS.map(function (y) { return 'p' + y; });
var COLUNAS_ENTORNO = ANOS.map(function (y) { return 'e' + y; });
var resultado = comEntorno.map(function (f) {
  // Converte a contagem de cada ano em texto, para caber numa coluna do CSV
  var textos = COLUNAS_ENTORNO.map(function (coluna) {
    var contagem = ee.Dictionary(f.get(coluna));
    return contagem.keys().map(function (classe) {
      return ee.String(classe).cat(':').cat(ee.Number(contagem.get(classe)).format('%.2f'));
    }).join(';');
  });
  return ee.Feature(null, f.toDictionary(COLUNAS_PONTO.concat(COLUNAS_PIXEL)))
    .set(ee.Dictionary.fromLists(COLUNAS_ENTORNO, textos));
});

// ---------- Saída ----------
if (MODO === 'teste') {
  print('TESTE. Compare p2025 com a classe que aparece no mapa, usando a aba Inspector sobre o ponto:', resultado);
  Map.centerObject(pontos, 5);
  Map.addLayer(mapbiomas.select('classification_2025').randomVisualizer(), {}, 'Coleção 11, 2025 (cores ao acaso)');
  Map.addLayer(pontos, {color: 'ff0000'}, 'Pontos do teste');
} else {
  Export.table.toDrive({
    collection: resultado, description: 'colecao11_pontos_ifn', folder: PASTA_DRIVE,
    fileNamePrefix: 'colecao11_pontos_ifn', fileFormat: 'CSV',
    selectors: COLUNAS_PONTO.concat(COLUNAS_PIXEL, COLUNAS_ENTORNO)
  });
}

/*
 * O QUE PODE QUEBRAR E COMO PERCEBER
 * - "asset not found": endereço errado em ASSET_PONTOS, ou a subida ainda não terminou.
 * - Classe 0 em ponto no interior do Brasil: o ponto subiu com a coordenada errada. Na fronteira e na costa, 0 é normal.
 * - Soma dos pixels de um círculo fora da faixa de 34 a 43 (cerca de 35 no equador e 42 no extremo sul): o raio foi mudado ou a escala não é 30 m.
 */
