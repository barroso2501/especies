/*
 * degradacao_por_hexagono.js    (Google Earth Engine, Code Editor)
 * Projeto Espécies Ameaçadas, decisão D11. Criado em 29/12/2026.
 * STATUS: teste de 14 hexágonos rodado no GEE e conferido em 29/12/2026. Pronto para o país (MODO já está em 'pais').
 *
 * O QUE FAZ: para cada hexágono de 40.000 ha, soma em hectares quanto da vegetação nativa está em fragmentos pequenos
 * ou grandes, perto de borda, já queimou e é secundária. Usa os rasters prontos do Módulo de Degradação do MapBiomas,
 * versão 2.1 (Coleção 11), e a cobertura da Coleção 11 para separar as fisionomias.
 * As porcentagens NÃO são calculadas aqui: saem depois, dividindo pelas colunas nat_*.
 *
 * COMO USAR
 *   1. A grade é a mesma do script colecao11_por_hexagono.js (asset hex_40k_gee_v2). O endereço já está em ASSET_GRADE.
 *   2. Rode e leia o Console. "Hexágonos nesta rodada" tem de ser 21884.
 *   3. Na aba Tasks, inicie degradacao_hexagonos e envie o CSV na conversa.
 *   4. Para repetir o teste, troque MODO para 'teste' (14 hexágonos).
 *
 * AO USAR O CSV: some semfrag_* a frag50_* e a frag100_*. O módulo grava o tamanho em hectares inteiros, e os
 * fragmentos com menos de 0,5 ha ficam sem valor. São fragmentos pequenos, não falta de dado.
 */


// =====================================================================================================
// 1. O QUE VOCÊ PODE MUDAR
// =====================================================================================================

// Endereço da grade na sua conta. O final _v2 é importante: hex_40k_gee, sem _v2, contém a grade antiga (15.426 células).
var ASSET_GRADE = 'projects/ee-barroso2501/assets/hex_40k_gee_v2';

// 'teste' = 14 hexágonos; 'pais' = 21.884.
var MODO = 'pais';

// Para rodar o país em partes, use números de 1 a 8. Vazio = tudo.
var LOTES = [];

// 1985, 2000 e 2025 acompanham o perfil de uso; 2024 é o último ano do período oficial da versão 2.1.
var ANOS = [1985, 2000, 2024, 2025];

// Pasta do Google Drive onde o CSV será gravado.
var PASTA_DRIVE = 'degradacao_hexagonos';


// =====================================================================================================
// 2. DADOS DE ENTRADA (não precisa mexer)
// =====================================================================================================

var DEG = 'projects/mapbiomas-brazil/assets/DEGRADATION/COLLECTION-11/';
var LULC = 'projects/mapbiomas-public/assets/brazil/lulc/collection11/';

var cobertura  = ee.Image(LULC + 'mapbiomas_brazil_collection11_coverage_v3');
var secundaria = ee.Image(LULC + 'mapbiomas_brazil_collection11_deforestation_secondary_vegetation_v5');
var distBorda  = ee.Image(DEG + 'public/degradation_edge_area_col11_v1');       // metros até o uso antrópico
var idadeBorda = ee.Image(DEG + 'public/degradation_edge_age_col11_v1');        // usado só no teste da seção 6
var fogo       = ee.Image(DEG + 'public/degradation_fireFrequency_col11_v1');   // nº de queimas x 100 + classe

// Tamanho do fragmento: uma imagem por ano, valor em hectares.
function tamanhoFragmento(ano) {
  return ee.Image(DEG + 'area/degradation_patch_size_col11_' + ano + '_v1').select(0);
}

// Fisionomias da D11. R = afloramento (29) e apicum (32), separados para você poder somá-los ou não.
var GRUPOS = {
  F: [3, 5, 6, 49],
  S: [4, 7],
  C: [11, 12, 50, 77, 84],
  R: [29, 32]
};

// Os 14 hexágonos de teste, pelo nome. Assim o teste não depende da coluna "teste" do asset.
var HEX_TESTE = ['H-64_32', 'H-40_47', 'H-36_79', 'H-17_-34', 'H-17_-26', 'H-11_-19', 'H8_-102',
                 'H9_-88', 'H46_-30', 'H58_-48', 'H72_-59', 'H82_5', 'H85_-50', 'H103_-32'];

var AREA_HA = ee.Image.pixelArea().divide(10000);           // área de cada pixel, em hectares
var PROJECAO = cobertura.select(0).projection();            // pixel original do MapBiomas, sem reamostrar

// Aplica o modo e os lotes escolhidos.
var gradeInteira = ee.FeatureCollection(ASSET_GRADE);
var grade = gradeInteira;
if (MODO === 'teste') { grade = grade.filter(ee.Filter.inList('hex_id', HEX_TESTE)); }
if (LOTES.length > 0) { grade = grade.filter(ee.Filter.inList('lote', LOTES)); }


// =====================================================================================================
// 3. MÉTRICAS DE UM ANO. Cada banda guarda a área do pixel se ele cumpre a condição, e zero se não cumpre.
// =====================================================================================================

function bandasDoAno(ano) {
  var classe = cobertura.select('classification_' + ano).unmask(0, false);
  var frag = tamanhoFragmento(ano);
  var temFrag = frag.mask();
  frag = frag.unmask(0, false);

  // Sem valor na distância = mais de cerca de 7 km de uso antrópico. Vira 99999, isto é, "longe".
  var dist = distBorda.select('edge_' + ano).unmask(99999, false);

  // O raster junta duas informações num número; a divisão por 100 recupera só o nº de queimas.
  var fogoBruto = fogo.select('fire_frequency_' + ano);
  var temFogo = fogoBruto.mask();
  var queimas = fogoBruto.unmask(0, false).divide(100).floor();

  var bandas = [];
  function guardar(condicao, nome) {
    bandas.push(AREA_HA.multiply(condicao).unmask(0, false).toDouble().rename(nome));
  }

  Object.keys(GRUPOS).forEach(function (g) {
    // 1 onde o pixel pertence à fisionomia, 0 no resto
    var doGrupo = classe.remap(GRUPOS[g], GRUPOS[g].map(function () { return 1; }), 0);

    guardar(doGrupo, 'nat_' + g);                                          // área total da fisionomia
    guardar(doGrupo.and(temFrag).and(frag.lte(50)), 'frag50_' + g);        // em fragmento de até 50 ha
    guardar(doGrupo.and(temFrag).and(frag.lte(100)), 'frag100_' + g);      // de até 100 ha
    guardar(doGrupo.and(frag.gt(1000)), 'frag1000m_' + g);                 // de mais de 1.000 ha
    guardar(doGrupo.and(temFrag.not()), 'semfrag_' + g);                   // fragmentos < 0,5 ha (ver cabeçalho)

    // O módulo não dá borda, fogo nem vegetação secundária para afloramento e apicum.
    if (g === 'R') { return; }

    guardar(doGrupo.and(dist.lte(30)), 'borda30_' + g);
    guardar(doGrupo.and(dist.lte(150)), 'borda150_' + g);
    guardar(doGrupo.and(dist.lte(300)), 'borda300_' + g);
    guardar(doGrupo.and(queimas.gte(1)), 'fogo1_' + g);                    // queimou ao menos uma vez desde 1985
    guardar(doGrupo.multiply(queimas), 'fogosoma_' + g);                   // hectares x queimas, para a média
    guardar(doGrupo.and(temFogo.not()), 'semfogo_' + g);                   // CONTROLE: nativa sem dado de fogo

    // Vegetação secundária só existe a partir de 1987. Classes 3 = secundária e 5 = recuperação para secundária.
    if (ano >= 1987) {
      var sec = secundaria.select('classification_' + ano).unmask(0, false);
      guardar(doGrupo.and(sec.eq(3).or(sec.eq(5))), 'sec_' + g);
    }
  });
  return ee.Image.cat(bandas);
}


// =====================================================================================================
// 4. SOMA POR HEXÁGONO
// =====================================================================================================

function tabelaDoAno(ano) {
  return bandasDoAno(ano).reduceRegions({
    collection: grade.select(['hex_id', 'bioma', 'frac_br']),
    reducer: ee.Reducer.sum(),       // pixels cortados pela borda do hexágono entram na proporção
    scale: 30,
    crs: PROJECAO,
    tileScale: 8                     // aumente para 16 se faltar memória
  }).map(function (f) { return f.setGeometry(null).set('ano', ano); });
}

var tabela = ee.FeatureCollection(ANOS.map(tabelaDoAno)).flatten();


// =====================================================================================================
// 5. EXPORTAÇÃO
// =====================================================================================================

var COLUNAS = ['hex_id', 'bioma', 'frac_br', 'ano'];
var METRICAS = ['nat', 'frag50', 'frag100', 'frag1000m', 'semfrag',
                'borda30', 'borda150', 'borda300', 'fogo1', 'fogosoma', 'semfogo', 'sec'];
METRICAS.forEach(function (m, i) {
  Object.keys(GRUPOS).forEach(function (g) {
    if (g === 'R' && i > 4) { return; }        // R só tem as cinco primeiras métricas
    COLUNAS.push(m + '_' + g);
  });
});

var NOME = 'degradacao_hexagonos' + (MODO === 'teste' ? '_teste' : '') +
           (LOTES.length > 0 ? '_lotes_' + LOTES.join('_') : '');
Export.table.toDrive({
  collection: tabela, description: NOME, folder: PASTA_DRIVE,
  fileNamePrefix: NOME, fileFormat: 'CSV', selectors: COLUNAS
});


// =====================================================================================================
// 6. CONFERÊNCIA NO CONSOLE
// =====================================================================================================

print('Hexágonos no asset (deve ser 21884):', gradeInteira.size());
print('Hexágonos nesta rodada (21884 no país, 14 no teste). SE FOR 0, NÃO EXPORTE: o CSV sairá vazio.', grade.size());
print('Colunas do asset (deve haver hex_id, bioma, frac_br, lote e teste):', gradeInteira.first());

if (MODO === 'teste') {
  // Teste da idade da borda: até que distância de uso antrópico o raster atribui idade?
  // Janela no oeste da Bahia, com nativa perto e longe de lavoura.
  var janela = ee.Geometry.Rectangle([-46.0, -13.0, -45.0, -12.0]);
  distBorda.select('edge_2024').updateMask(idadeBorda.select('age_2024').gt(0)).rename('d')
    .reduceRegion({reducer: ee.Reducer.max(), geometry: janela, scale: 30, maxPixels: 1e10, tileScale: 4})
    .evaluate(function (r, erro) {
      print('Idade da borda: maior distância (m) com idade > 0. Perto de 7000 = o raster conta anos a até 7 km.',
            erro || r);
    });
}

/*
 * O QUE PODE QUEBRAR E COMO PERCEBER
 * - Hexágonos nesta rodada = 0: ASSET_GRADE aponta para outro arquivo ou a subida perdeu a coluna hex_id.
 * - semfogo_* acima de zero: há nativa que o módulo não cobre. Entender antes de usar. No teste foi zero.
 * - semfrag_* pequeno é esperado (fragmentos < 0,5 ha). No teste, até 0,4% da nativa do hexágono. Muito acima: investigar.
 * - "User memory limit exceeded": trocar tileScale para 16 ou rodar por LOTES.
 * - "asset not found" num item do módulo: a equipe mudou o caminho ou a versão.
 * - sec_* vazio em 1985 é o esperado: o produto começa em 1987.
 */
