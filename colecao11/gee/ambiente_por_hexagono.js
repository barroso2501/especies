/*
 * ambiente_por_hexagono.js    (Google Earth Engine, Code Editor)
 *
 * O QUE FAZ: para cada hexágono da grade de 40.000 ha, calcula a média do relevo, do clima e da textura do solo.
 * As médias usam só a parte terrestre mapeada pelo MapBiomas em 2024 (sem mar, sem água e sem país vizinho), a mesma
 * parte usada para calcular a % de vegetação nativa.
 *
 * PARA QUÊ: testar se a associação entre vegetação nativa e riqueza resiste quando relevo e clima entram no modelo.
 * O plano, com as variáveis e o critério fixados antes dos resultados, está em plano_relevo_clima.md.
 *
 * COMO USAR:
 *   1. Rode com MODO = 'teste' (já vem assim) e confira a tabela que aparece no Console.
 *   2. Troque para MODO = 'pais', clique em Run e inicie a tarefa ambiente_hexagonos na aba Tasks.
 */


// ============================================================================================================
// 1. O QUE VOCÊ PODE MUDAR
// ============================================================================================================

// Endereço da grade na sua conta. O final _v2 é importante: hex_40k_gee, sem _v2, contém a grade antiga (15.426 células).
var ASSET_GRADE = 'projects/ee-barroso2501/assets/hex_40k_gee_v2';

// 'teste' usa só 14 hexágonos. 'pais' usa os 21.884.
var MODO = 'teste';

// Se o GEE recusar o país inteiro, rode em partes. Vazio = tudo. [1, 2] = só os lotes 1 e 2. Os lotes vão de 1 a 8.
var LOTES = [];

// Solo é só sensibilidade. Se o asset do solo falhar, troque para false: relevo e clima não dependem dele.
var INCLUIR_SOLO = true;

// Pasta do seu Google Drive onde o CSV será gravado.
var PASTA_DRIVE = 'colecao11_hexagonos';


// ============================================================================================================
// 2. DADOS DE ENTRADA (não precisa mexer)
// ============================================================================================================

// Relevo: MERIT DEM, cerca de 90 m. Foi escolhido porque corrige a altura das árvores. Num modelo que ainda contém a
// copa, a própria floresta alteraria a declividade, e o relevo deixaria de ser um controle independente da nativa.
var relevoBruto = ee.Image('MERIT/DEM/v1_0_3').select('dem');

// Clima: TerraClimate, mensal, cerca de 4,6 km. Período: 1991 a 2020 (30 anos completos, 360 meses).
var ANO_INI = 1991, ANO_FIM = 2020;
var climaMensal = ee.ImageCollection('IDAHO_EPSCOR/TERRACLIMATE')
  .filterDate(ANO_INI + '-01-01', (ANO_FIM + 1) + '-01-01');       // a data final não entra

// Parte terrestre mapeada: Coleção 11 em 2024, sem a classe 33 (água) e sem áreas não mapeadas.
var uso2024 = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
  .select('classification_2024').unmask(0, false);
var terra = uso2024.neq(0).and(uso2024.neq(33));

// O cálculo é feito no pixel original do relevo. O clima e o solo, mais grossos, são lidos nesse mesmo pixel, o que
// equivale a uma média ponderada pela área de cada célula dentro do hexágono.
var PROJECAO = relevoBruto.projection();
var ESCALA = 92.77;

var gradeInteira = ee.FeatureCollection(ASSET_GRADE);
var grade = gradeInteira;
var HEX_TESTE = ['H-64_32', 'H-40_47', 'H-36_79', 'H-17_-34', 'H-17_-26', 'H-11_-19', 'H8_-102',
                 'H9_-88', 'H46_-30', 'H58_-48', 'H72_-59', 'H82_5', 'H85_-50', 'H103_-32'];
if (MODO === 'teste') { grade = grade.filter(ee.Filter.inList('hex_id', HEX_TESTE)); }
if (LOTES.length > 0) { grade = grade.filter(ee.Filter.inList('lote', LOTES)); }
grade = grade.select(['hex_id', 'frac_br', 'bioma']);


// ============================================================================================================
// 3. VARIÁVEIS
// ============================================================================================================

// 3.1 Relevo. altitude2_media (média do quadrado) serve só para calcular o desvio-padrão da altitude no Python.
var altitude = relevoBruto.toDouble();
var relevo = altitude.rename('altitude_media')
  .addBands(altitude.multiply(altitude).rename('altitude2_media'))
  .addBands(ee.Terrain.slope(relevoBruto).toDouble().rename('declividade_media'));      // em graus

// 3.2 Clima. Precipitação e déficit hídrico são somados nos 360 meses e divididos por 30 anos (mm por ano).
//     No TerraClimate, déficit e temperatura vêm multiplicados por 10; por isso o fator 0,1.
var N_ANOS = ANO_FIM - ANO_INI + 1;
var precAnual = climaMensal.select('pr').sum().divide(N_ANOS).rename('prec_anual');
var deficitAnual = climaMensal.select('def').sum().multiply(0.1).divide(N_ANOS).rename('deficit_anual');
var temperatura = climaMensal.select('tmmx').mean().add(climaMensal.select('tmmn').mean()).multiply(0.05).rename('temp_media');

//     Sazonalidade: quanto a chuva varia entre os 12 meses médios do ano, em % da média (coeficiente de variação).
var meses = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
var chuvaPorMes = ee.ImageCollection(meses.map(function (m) {
  return climaMensal.select('pr').filter(ee.Filter.calendarRange(m, m, 'month')).mean().toDouble();
}));
var sazonalidade = chuvaPorMes.reduce(ee.Reducer.stdDev()).divide(chuvaPorMes.reduce(ee.Reducer.mean()))
  .multiply(100).rename('prec_sazonalidade');

var clima = precAnual.addBands(deficitAnual).addBands(temperatura).addBands(sazonalidade).toDouble();

// 3.3 Solo: areia e argila de 0 a 30 cm, SoilGrids 2.0, 250 m. Cada camada pesa pela espessura (5, 10 e 15 cm).
//     Os valores vêm em g/kg; dividir por 10 dá %.
function camadaDeSolo(nome) {
  var img = ee.Image('projects/soilgrids-isric/' + nome + '_mean');
  return img.select(nome + '_0-5cm_mean').multiply(5)
    .add(img.select(nome + '_5-15cm_mean').multiply(10))
    .add(img.select(nome + '_15-30cm_mean').multiply(15))
    .divide(30).divide(10);
}

// 3.4 Junta tudo. As colunas cob_ dizem que parte da terra do hexágono tinha dado (1 = toda).
var variaveis = relevo.addBands(clima);
var cobertura = altitude.mask().rename('cob_relevo').addBands(precAnual.mask().rename('cob_clima'));
if (INCLUIR_SOLO) {
  var areia = camadaDeSolo('sand').toDouble().rename('areia_pct');
  variaveis = variaveis.addBands(areia).addBands(camadaDeSolo('clay').toDouble().rename('argila_pct'));
  cobertura = cobertura.addBands(areia.mask().rename('cob_solo'));
}
var imagem = variaveis.addBands(cobertura.unmask(0, false).toDouble()).updateMask(terra)
  .addBands(terra.toDouble().rename('frac_terra'));               // esta coluna usa o hexágono inteiro

var COLUNAS = ['hex_id', 'bioma', 'frac_br', 'frac_terra', 'cob_relevo', 'cob_clima',
               'altitude_media', 'altitude2_media', 'declividade_media',
               'prec_anual', 'deficit_anual', 'temp_media', 'prec_sazonalidade'];
if (INCLUIR_SOLO) { COLUNAS = COLUNAS.concat(['cob_solo', 'areia_pct', 'argila_pct']); }


// ============================================================================================================
// 4. MÉDIA POR HEXÁGONO E EXPORTAÇÃO
// ============================================================================================================

// Pixels cortados pela borda do hexágono entram na proporção que está dentro. Onde não há dado, a célula sai vazia.
var tabela = imagem.reduceRegions({
  collection: grade,
  reducer: ee.Reducer.mean(),
  scale: ESCALA,
  crs: PROJECAO,
  tileScale: 4              // aumente para 8 ou 16 se faltar memória
});

var sufixo = (MODO === 'teste' ? '_teste' : '') + (LOTES.length > 0 ? '_lotes_' + LOTES.join('_') : '');
Export.table.toDrive({
  collection: tabela, description: 'ambiente_hexagonos' + sufixo, folder: PASTA_DRIVE,
  fileNamePrefix: 'ambiente_hexagonos' + sufixo, fileFormat: 'CSV', selectors: COLUNAS
});


// ============================================================================================================
// 5. CONFERÊNCIA NO CONSOLE
// ============================================================================================================

print('Hexágonos no asset (devem ser 21.884):', gradeInteira.size());
print('Hexágonos nesta rodada (14 no teste, 21.884 no país):', grade.size());
print('Meses de clima (devem ser 360):', climaMensal.size());
// O GEE não acusa erro quando um filtro não encontra nada. Estes avisos cobrem esse caso.
gradeInteira.size().evaluate(function (n) {
  if (n && n !== 21884) {
    print('PARE: o asset tem ' + n + ' hexágonos, e não 21.884. É outra grade: NÃO inicie a tarefa.');
  }
});
grade.size().evaluate(function (n, erro) {
  if (erro) {
    print('PARE: não consegui ler a grade. Confira ASSET_GRADE. Mensagem do GEE: ' + erro);
  } else if (n === 0) {
    print('PARE: nenhum hexágono encontrado. NÃO inicie a tarefa, o CSV sairá vazio.');
  }
});
climaMensal.size().evaluate(function (n) {
  if (n !== N_ANOS * 12) { print('PARE: vieram ' + n + ' meses de clima, e não ' + (N_ANOS * 12) + '. NÃO inicie a tarefa.'); }
});

if (MODO === 'teste') {
  print('CONFERÊNCIA. No Brasil, espere: declividade_media de 0 a 30 graus; prec_anual de 300 a 4.500 mm;' +
        ' deficit_anual de 0 a 1.800 mm; temp_media de 10 a 29 graus; areia + argila abaixo de 100%;' +
        ' cob_relevo e cob_clima perto de 1:', tabela.select(COLUNAS, null, false));
  Map.centerObject(grade, 4);
}
Map.addLayer(ee.Terrain.slope(relevoBruto), {min: 0, max: 25, palette: ['ffffff', 'fdae61', 'a50026']}, 'Declividade (graus)');
Map.addLayer(precAnual, {min: 400, max: 3000, palette: ['fee391', '41b6c4', '081d58']}, 'Precipitação anual (mm)', false);
Map.addLayer(grade.style({color: 'ff0000', fillColor: '00000000', width: 1}), {}, 'Hexágonos desta rodada');


/*
 * O QUE PODE QUEBRAR E COMO PERCEBER
 * - "Image.load: asset ... not found" com soilgrids: o endereço do solo mudou. Troque INCLUIR_SOLO para false e siga.
 * - "Image.select: Pattern ... did not match any bands": o nome de uma banda mudou. Me mande a mensagem inteira.
 * - prec_anual ou deficit_anual 10 vezes maior ou menor que o esperado: o fator de escala da base mudou.
 * - cob_relevo ou cob_clima bem abaixo de 1 em hexágono do interior: falta dado; o valor não representa o hexágono.
 * - CSV só com o cabeçalho: nenhum hexágono foi encontrado. ASSET_GRADE aponta para outro arquivo.
 * - "User memory limit exceeded" numa tarefa: troque tileScale de 4 para 8 ou 16, ou use LOTES.
 * - "Computation timed out" só no Console: a tarefa exportada continua valendo.
 */
