// extrair_textos.js - tira os textos PT/EN (T e MET) do index.html do Atlas atual. Uso: node extrair_textos.js index.html textos.json
const fs=require('fs'),h=fs.readFileSync(process.argv[2],'utf8');
// cada bloco vai de "const X = {" até a primeira linha que começa com chaves de fechamento e ponto e vírgula
const pega=n=>{const i=h.indexOf(`const ${n} = {`);if(i<0)throw Error('não achei '+n);const r=h.slice(i),m=/^\}+;/m.exec(r);return r.slice(`const ${n} = `.length,m.index+m[0].length-1)};
fs.writeFileSync(process.argv[3],JSON.stringify({T:eval(`(${pega('T')})`),MET:eval(`(${pega('MET')})`)}));
