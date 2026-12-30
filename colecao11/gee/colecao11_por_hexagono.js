/*
 * colecao11_por_hexagono.js    (Google Earth Engine, Code Editor)
 *
 * O QUE FAZ: para cada hexágono da grade de 40.000 ha, soma a área (em hectares) de cada classe de uso e cobertura da
 * Coleção 11 do MapBiomas. Tudo sai em classes originais, sem aplicar nenhum limiar: os cortes de 10% e 70% e os grupos
 * florestal, savânico e campestre são calculados depois, no script Python perfil_hexagonos.py. Mudar um corte ou um grupo
 * não exige rodar o GEE de novo.
 *
 * COMO USAR, em resumo (o passo a passo completo está no LEIA-ME.md):
 *   1. Suba hex_40k_gee.zip como asset com o nome hex_40k_gee_v2. O endereço já está em ASSET_GRADE.
 *   2. Rode com MODO = 'teste' e confira a tabela que aparece no Console.
 *   3. Troque para MODO = 'pais', rode e inicie as tarefas na aba Tasks.
 */


// ============================================================================================================
// 1. O QUE VOCÊ PODE MUDAR
// ============================================================================================================

// Endereço da grade na sua conta. O final _v2 é importante: hex_40k_gee, sem _v2, contém a grade antiga (15.426 células).
var ASSET_GRADE = 'projects/ee-barroso2501/assets/hex_40k_gee_v2';

// 'teste' usa só 14 hexágonos (dois do interior de cada bioma e dois de borda). 'pais' usa os 21.884.
var MODO = 'pais';

// Se o GEE recusar o país inteiro, rode em partes. Vazio = tudo. [1, 2] = só os lotes 1 e 2. Os lotes vão de 1 a 8.
var LOTES = [];

// Anos da tabela de áreas. 1985, 2000 e 2025 já foram rodados para o país em 29/12/2026.
// 2024 é o ano principal das análises: o último ano da série (2025) é mais afetado pelos filtros temporais do MapBiomas.
var ANOS_REFERENCIA = [2024];

// Quais tabelas exportar. As duas primeiras se sobrepõem: a série completa já contém os anos de referência.
var EXPORTAR = {
  areaAnosReferencia: true,    // área por classe nos anos de ANOS_REFERENCIA (1 tarefa): comece por esta
  areaSerieCompleta:  false,   // área por classe em todos os anos, 1985 a 2025 (6 tarefas)
  transicoes:         false,   // de qual classe para qual classe, nos três pares de anos (1 tarefa)
  trajetoria:         false    // por quais grupos cada pixel passou em 41 anos: estabilidade e trocas (1 tarefa)
};

// Pasta do seu Google Drive onde os CSV serão gravados.
var PASTA_DRIVE = 'colecao11_hexagonos';


// ============================================================================================================
// 2. DADOS DE ENTRADA (não precisa mexer)
// ============================================================================================================

// Coleção 11, versão 3 do asset: é a que o user-toolkit oficial do MapBiomas usava em 17/12/2026.
var ASSET_MAPBIOMAS = 'projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3';

var PARES = [[1985, 2000], [2000, 2024], [1985, 2024]];
var ANOS_SERIE = [];
for (var a = 1985; a <= 2025; a++) { ANOS_SERIE.push(a); }

// Os 33 códigos da legenda oficial da Coleção 11, mais o 0, que aqui significa "sem mapeamento" (mar ou país vizinho).
var CLASSES = [0, 3, 4, 5, 6, 7, 49,                       // florestas e savanas
               11, 12, 29, 32, 50, 77, 84,                 // vegetação herbácea e arbustiva
               15, 9, 21,                                  // pastagem, silvicultura, mosaico de usos
               39, 20, 40, 62, 41, 46, 47, 35, 48,         // culturas agrícolas
               23, 24, 25, 30, 75, 91,                     // áreas não vegetadas
               33, 31];                                    // água e aquicultura
var COLUNAS_CLASSE = CLASSES.map(function (c) { return 'c' + c; });

var mapbiomas = ee.Image(ASSET_MAPBIOMAS);

// O cálculo é feito no pixel original do MapBiomas (30 m), sem reamostrar.
var PROJECAO = mapbiomas.select(0).projection();
var ESCALA = 30;

// Área de cada pixel, em hectares. Ela varia com a latitude, por isso não se usa um valor fixo.
var AREA_HA = ee.Image.pixelArea().divide(10000);

// Grade: aplica o modo e os lotes escolhidos.
var gradeInteira = ee.FeatureCollection(ASSET_GRADE);
var grade = gradeInteira;
// Os 14 hexágonos de teste são escolhidos pelo nome, para o teste não depender de outras colunas do asset.
var HEX_TESTE = ['H-64_32', 'H-40_47', 'H-36_79', 'H-17_-34', 'H-17_-26', 'H-11_-19', 'H8_-102',
                 'H9_-88', 'H46_-30', 'H58_-48', 'H72_-59', 'H82_5', 'H85_-50', 'H103_-32'];
if (MODO === 'teste') { grade = grade.filter(ee.Filter.inList('hex_id', HEX_TESTE)); }
if (LOTES.length > 0) { grade = grade.filter(ee.Filter.inList('lote', LOTES)); }
grade = grade.select(['hex_id', 'frac_br', 'bioma']);


// ============================================================================================================
// 3. FUNÇÕES DE APOIO
// ============================================================================================================

// Devolve o mapa de um ano. Onde não há mapeamento, coloca 0 em vez de deixar vazio, para a soma das classes
// fechar com a área inteira do hexágono, inclusive nos que passam da fronteira ou da costa.
function mapaDoAno(ano) {
  return mapbiomas.select('classification_' + ano).unmask(0, false).toInt().rename('classe');
}

// Arredonda para duas casas (0,01 ha = 100 m2), só para o CSV não ficar enorme.
function arredondar(n) {
  return ee.Number(n).multiply(100).round().divide(100);
}

// Soma a área de cada valor de um mapa dentro de cada hexágono. Pixels cortados pela borda do hexágono entram na
// proporção que está dentro. O resultado é uma lista "groups" por hexágono, com um item para cada valor encontrado.
function somarAreaPorValor(mapa, hexagonos) {
  return AREA_HA.addBands(mapa).reduceRegions({
    collection: hexagonos,
    reducer: ee.Reducer.sum().group({groupField: 1, groupName: 'valor'}),
    scale: ESCALA,
    crs: PROJECAO,
    tileScale: 4            // divide o trabalho em blocos menores; aumente para 8 ou 16 se faltar memória
  });
}

// Transforma a lista "groups" num texto curto, do tipo "315:120.55;1515:88.10" (valor:hectares).
function gruposParaTexto(grupos) {
  return ee.List(grupos).map(function (g) {
    g = ee.Dictionary(g);
    return ee.Number(g.get('valor')).toInt().format('%d').cat(':').cat(ee.Number(g.get('sum')).format('%.2f'));
  }).join(';');
}


// ============================================================================================================
// 4. MÉTRICAS. Cada função devolve uma tabela com uma linha por hexágono (e por ano ou par de anos).
// ============================================================================================================

// 4.1 Área por classe num ano. Uma coluna por classe (c3 = Formação Florestal, c15 = Pastagem, c0 = sem mapeamento...).
function areaPorClasse(ano) {
  var zeros = ee.Dictionary.fromLists(COLUNAS_CLASSE, ee.List.repeat(0, COLUNAS_CLASSE.length));
  return somarAreaPorValor(mapaDoAno(ano), grade).map(function (hex) {
    var grupos = ee.List(hex.get('groups'));
    var nomes = grupos.map(function (g) {
      return ee.String('c').cat(ee.Number(ee.Dictionary(g).get('valor')).toInt().format('%d'));
    });
    var areas = grupos.map(function (g) { return arredondar(ee.Dictionary(g).get('sum')); });
    // Começa com zero em todas as classes e preenche as que existem no hexágono
    var todas = zeros.combine(ee.Dictionary.fromLists(nomes, areas));
    var total = ee.Number(areas.reduce(ee.Reducer.sum()));
    var conhecidas = ee.Number(todas.select(COLUNAS_CLASSE).values().reduce(ee.Reducer.sum()));
    return ee.Feature(null, todas.select(COLUNAS_CLASSE)).set({
      hex_id: hex.get('hex_id'),
      bioma: hex.get('bioma'),
      frac_br: hex.get('frac_br'),
      ano: ano,
      total_ha: arredondar(total),                          // tem de dar perto de 40.000
      fora_da_legenda_ha: arredondar(total.subtract(conhecidas))   // tem de dar 0
    });
  });
}

function areaDeVariosAnos(anos) {
  return ee.FeatureCollection(anos.map(areaPorClasse)).flatten();
}

// 4.2 Transições: área de cada combinação "classe no início, classe no fim". O código é início x 100 + fim.
//     Exemplo: 315 = era 3 (Formação Florestal) e virou 15 (Pastagem). 1515 = era e continuou Pastagem.
function transicoes(par) {
  var codigo = mapaDoAno(par[0]).multiply(100).add(mapaDoAno(par[1])).toInt();
  return somarAreaPorValor(codigo, grade).map(function (hex) {
    return ee.Feature(null, {
      hex_id: hex.get('hex_id'), ano_ini: par[0], ano_fim: par[1], transicoes: gruposParaTexto(hex.get('groups'))
    });
  });
}

// 4.3 Trajetória: por quais grupos cada pixel passou em 41 anos. Cada grupo vale um número (1, 2, 4, 8...), e a soma
//     dos grupos visitados identifica a trajetória sem ambiguidade. Exemplos: 1 = sempre florestal (estável);
//     3 = 1 + 2 = alternou entre florestal e savânico, sem nunca ter sido uso; 129 = foi florestal e foi uso.
//     Os grupos são finos de propósito: campo seco, campo úmido, afloramento e apicum podem ser unidos depois.
var GRUPO_DA_CLASSE = {
  1:   [3, 5, 6, 49],                                               // florestal
  2:   [4, 7],                                                      // savânico
  4:   [12, 77, 50],                                                // campestre e arbustivo seco
  8:   [11, 84],                                                    // campestre úmido
  16:  [29],                                                        // afloramento rochoso
  32:  [32],                                                        // apicum
  64:  [21],                                                        // mosaico de usos (não resolvido)
  128: [15, 9, 39, 20, 40, 62, 41, 46, 47, 35, 48, 24, 25, 30, 75, 91, 31],   // uso
  256: [23, 33],                                                    // praia, duna, areal e água
  512: [0]                                                          // sem mapeamento
};
var CODIGO_DESCONHECIDO = 1024;                                      // classe fora da legenda; não deve aparecer

function trajetoria() {
  var de = [], para = [];
  Object.keys(GRUPO_DA_CLASSE).forEach(function (grupo) {
    GRUPO_DA_CLASSE[grupo].forEach(function (classe) { de.push(classe); para.push(Number(grupo)); });
  });
  // As culturas agrícolas são unidas antes de contar mudanças: soja que vira milho não conta como transição
  var temporarias = [39, 20, 40, 62, 41], perenes = [46, 47, 35, 48];
  var origem = temporarias.concat(perenes);
  var destino = temporarias.map(function () { return 19; }).concat(perenes.map(function () { return 36; }));

  function unirCulturas(mapa) { return mapa.remap(origem, destino).unmask(mapa, false); }

  var grupos = [], mudancas = [];
  ANOS_SERIE.forEach(function (ano, i) {
    grupos.push(mapaDoAno(ano).remap(de, para, CODIGO_DESCONHECIDO).toInt().rename('g'));
    if (i > 0) {
      mudancas.push(unirCulturas(mapaDoAno(ANOS_SERIE[i - 1])).neq(unirCulturas(mapaDoAno(ano))).rename('m'));
    }
  });
  var visitados = ee.ImageCollection(grupos).reduce(ee.Reducer.bitwiseOr()).toInt();
  var nMudancas = ee.ImageCollection(mudancas).reduce(ee.Reducer.sum());

  // Para cada trajetória, soma a área e a área multiplicada pelo número de mudanças (dá a média de mudanças por pixel)
  return AREA_HA.addBands(AREA_HA.multiply(nMudancas)).addBands(visitados).reduceRegions({
    collection: grade,
    reducer: ee.Reducer.sum().repeat(2).group({groupField: 2, groupName: 'valor'}),
    scale: ESCALA, crs: PROJECAO, tileScale: 8
  }).map(function (hex) {
    // Texto do tipo "1:12000.50:300.10" (trajetória : hectares : hectares x mudanças)
    var texto = ee.List(hex.get('groups')).map(function (g) {
      g = ee.Dictionary(g);
      var somas = ee.List(g.get('sum'));
      return ee.Number(g.get('valor')).toInt().format('%d')
        .cat(':').cat(ee.Number(somas.get(0)).format('%.2f'))
        .cat(':').cat(ee.Number(somas.get(1)).format('%.2f'));
    }).join(';');
    return ee.Feature(null, {hex_id: hex.get('hex_id'), trajetorias: texto});
  });
}


// ============================================================================================================
// 5. LISTA DE TABELAS A EXPORTAR
//    PARA INCLUIR UMA MÉTRICA NOVA (borda, fogo, vegetação secundária...): escreva uma função como as da seção 4, que
//    devolva uma linha por hexágono com o hex_id, e acrescente um item aqui. O resto do script não muda.
// ============================================================================================================

var COLUNAS_AREA = ['hex_id', 'bioma', 'frac_br', 'ano', 'total_ha', 'fora_da_legenda_ha'].concat(COLUNAS_CLASSE);
var tabelas = [];

if (EXPORTAR.areaAnosReferencia) {
  tabelas.push({nome: 'area_classes_' + ANOS_REFERENCIA.join('_'), tabela: areaDeVariosAnos(ANOS_REFERENCIA), colunas: COLUNAS_AREA});
}
if (EXPORTAR.areaSerieCompleta) {
  // Blocos de 7 anos: se um falhar, só ele precisa ser refeito
  for (var i = 0; i < ANOS_SERIE.length; i += 7) {
    var bloco = ANOS_SERIE.slice(i, i + 7);
    tabelas.push({nome: 'area_classes_' + bloco[0] + '_' + bloco[bloco.length - 1],
                  tabela: areaDeVariosAnos(bloco), colunas: COLUNAS_AREA});
  }
}
if (EXPORTAR.transicoes) {
  tabelas.push({nome: 'transicoes', tabela: ee.FeatureCollection(PARES.map(transicoes)).flatten(),
                colunas: ['hex_id', 'ano_ini', 'ano_fim', 'transicoes']});
}
if (EXPORTAR.trajetoria) {
  tabelas.push({nome: 'trajetoria_1985_2025', tabela: trajetoria(), colunas: ['hex_id', 'trajetorias']});
}

var sufixo = (MODO === 'teste' ? '_teste' : '') + (LOTES.length > 0 ? '_lotes_' + LOTES.join('_') : '');
tabelas.forEach(function (t) {
  Export.table.toDrive({
    collection: t.tabela, description: t.nome + sufixo, folder: PASTA_DRIVE,
    fileNamePrefix: t.nome + sufixo, fileFormat: 'CSV', selectors: t.colunas
  });
});


// ============================================================================================================
// 6. CONFERÊNCIA NO CONSOLE
// ============================================================================================================

print('Hexágonos no asset (devem ser 21.884):', gradeInteira.size());
print('Hexágonos nesta rodada (14 no teste, 21.884 no país):', grade.size());
print('Primeiro hexágono do asset (deve ter hex_id, bioma, frac_br e lote):', gradeInteira.first());
// O GEE não acusa erro quando um filtro não encontra nada: ele só exporta um CSV vazio. Este aviso cobre esse caso.
gradeInteira.size().evaluate(function (n) {
  if (n && n !== 21884) {
    print('PARE: o asset tem ' + n + ' hexágonos, e não 21.884. É outra grade: NÃO inicie as tarefas.');
  }
});
grade.size().evaluate(function (n, erro) {
  if (erro) {
    print('PARE: não consegui ler a grade. Confira ASSET_GRADE. Mensagem do GEE: ' + erro);
  } else if (n === 0) {
    print('PARE: nenhum hexágono encontrado. NÃO inicie as tarefas, o CSV sairá vazio.' +
          ' Confira se ASSET_GRADE aponta para o asset criado com hex_40k_gee.zip.');
  }
});
print('Bandas do MapBiomas (devem ser 41, de classification_1985 a classification_2025):', mapbiomas.bandNames());

if (MODO === 'teste') {
  // Compara a soma das classes com a área do próprio hexágono, calculada pela geometria
  var areaDoHex = grade.map(function (h) { return h.set('area_hex_ha', h.geometry().area(1).divide(10000)); });
  var juntar = ee.Join.saveFirst('hex');
  var conferencia = ee.FeatureCollection(juntar.apply(areaPorClasse(2025), areaDoHex,
    ee.Filter.equals({leftField: 'hex_id', rightField: 'hex_id'}))).map(function (f) {
      var areaHex = ee.Number(ee.Feature(f.get('hex')).get('area_hex_ha'));
      var total = ee.Number(f.get('total_ha'));
      return ee.Feature(null, {
        hex_id: f.get('hex_id'), bioma: f.get('bioma'), frac_br: f.get('frac_br'),
        area_hex_ha: arredondar(areaHex), soma_classes_ha: total,
        diferenca_pct: arredondar(total.subtract(areaHex).divide(areaHex).multiply(100)),
        frac_mapeada: arredondar(ee.Number(1).subtract(ee.Number(f.get('c0')).divide(total))),
        fora_da_legenda_ha: f.get('fora_da_legenda_ha')
      });
    });
  print('CONFERÊNCIA 2025. diferenca_pct deve ficar entre -0,1 e 0,1; fora_da_legenda_ha deve ser 0;' +
        ' frac_mapeada deve ficar perto de frac_br (no mar pode ser maior):', conferencia);

  Map.centerObject(grade, 4);
}
Map.addLayer(mapbiomas.select('classification_2025').eq([3, 4, 5, 6, 7, 49, 11, 12, 29, 32, 50, 77, 84])
  .reduce(ee.Reducer.max()).selfMask(), {palette: ['1f8d49']}, 'Vegetação nativa em 2025');
Map.addLayer(grade.style({color: 'ff0000', fillColor: '00000000', width: 1}), {}, 'Hexágonos desta rodada');


/*
 * O QUE PODE QUEBRAR E COMO PERCEBER
 * - "Collection.loadTable: asset not found": ASSET_GRADE está com o endereço errado, ou a subida ainda não terminou.
 * - "Image.load: asset not found": o MapBiomas trocou a versão do asset. Procure o endereço novo no user-toolkit deles.
 * - CSV só com o cabeçalho: nenhum hexágono foi encontrado. ASSET_GRADE aponta para outro arquivo.
 * - fora_da_legenda_ha maior que 0: apareceu um código que não está na lista CLASSES. Acrescente-o antes de usar os dados.
 * - diferenca_pct grande: a grade subiu com a projeção errada ou foi editada.
 * - "User memory limit exceeded" ou "Computation timed out" numa tarefa: troque tileScale de 4 para 8 ou 16, ou use LOTES.
 * - "Computation timed out" só no Console: a conferência passou de 5 minutos. As tarefas exportadas continuam valendo.
 */
