"""preparar_dados.py - junta, para o protótipo do Atlas, os dados já publicados das 41 chapadas e a ficha completa do piloto. 
O único número novo é o cruzamento: % da área em cada combinação de trajetória da nativa e história da coleta, já classificadas na D13 e D14.
Uso: python preparar_dados.py <clone de chapadas-jalapao> <pasta da ficha piloto> <textos.json> <hexagonos_coleta_perda.csv> <pasta da página>
  textos.json: textos do Atlas atual (T e MET, português e inglês), extraídos de docs/index.html por extrair_textos.js
Requer só o Python."""
import csv, hashlib, json, shutil, subprocess, sys
from pathlib import Path
A, F, X, H, S = map(Path, sys.argv[1:6]); S.mkdir(parents=True, exist_ok=True)
at, tx, fi = (json.loads(p.read_text(encoding='utf-8')) for p in (A/'docs/dados_atlas.json', X, F/'ficha.json'))
com = [u for u in at['unidades'] if u['nome'] == fi['feicao']]; assert len(com) == 1, 'a feição da ficha não está entre as chapadas do Atlas'
for u in at['unidades']:                       # nomes de espécies ameaçadas ficam fora do protótipo; vai só a contagem
    if u.get('flora'): u['flora'].pop('lista', None)
# cruzamento: linhas = plantas (0 nenhum evento, 1 alguma coleta, 2 bem amostrado desde 2000); colunas = vegetação (0 sem perda grande, 1 perda grande e ainda acima de 30%, 2 resta 30% ou menos)
VEG = {'sem perda grande': 0, 'perda grande, ainda acima de 30%': 1, 'perdido desde 1985': 2, 'já convertido em 1985': 2}; PLA = {'nenhum registro': 0, 'bem amostrado 2000-2025': 2}
lin = list(csv.DictReader(open(H, encoding='utf-8-sig'))); cod = {r['hex_id']: (PLA.get(r['historia'], 1), VEG[r['trajetoria']]) for r in lin}
do = {h[0]: h[3] for h in fi['mapa']['hex']}; grupo = {'feicao': lambda i: do.get(i) == 1, 'resto': lambda i: do.get(i) == 0, 'brasil': lambda i: True}; fi['cruz'] = {}
for k, dentro in grupo.items():
    m = [[0.]*3 for _ in range(3)]
    for r in lin:
        if dentro(r['hex_id']): p, v = cod[r['hex_id']]; m[p][v] += float(r['ter2024'])
    t = sum(map(sum, m)); fi['cruz'][k] = [[round(100*c/t, 3) for c in l] for l in m]
    assert abs(sum(fi['cruz'][k][2])-fi['r'][k]['flora.suf3_area']) < .01 and abs(sum(fi['cruz'][k][0])-fi['r'][k]['flora.suf0_area']) < .01, 'cruzamento não bate com a ficha'
for h in fi['mapa']['hex']: h.append(cod[h[0]])
pe = [r for r in lin if grupo['feicao'](r['hex_id']) and r['trajetoria'] == 'perdido desde 1985']
fi['perdidos'] = {'hex': len(pe), 'registro_antes': sum(r['c7'] == 'True' for r in pe), 'bem_amostrado': sum(r['historia'] == 'bem amostrado 2000-2025' for r in pe)}
uso = {l: {k: tx['T'][l][k] for k in ('s1_t', 's1_p', 's2_t', 's2_p', 's3_t', 's3_p', 's4_t', 's4_p', 'h_oc', 'p_oc', 'h_ap', 'h_inv', 'p_inv')} for l in ('pt', 'en')}
g = lambda n, d: (S/n).write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
g('atlas.json', {'resumo': at['resumo'], 'unidades': at['unidades'], 'flora_ref': at['flora_ref'], 'h2a_mod': at['h2a_mod'], 'gradiente': at['gradiente'], 'historias': uso, 'metodo': tx['MET']})
g(f"ficha_{com[0]['uid']}.json", fi)
shutil.copy(A/'docs/relevo_nacional.json', S/'relevo_nacional.json'); shutil.copy(A/f"docs/detalhe/u{com[0]['uid']}.json", S/f"relevo_{com[0]['uid']}.json")
json.dump({'chapadas_jalapao_commit': subprocess.check_output(['git', '-C', A, 'rev-parse', 'HEAD'], text=True).strip(), 'sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(S.glob('*.json'))}},
          open(S.parent/'proveniencia.json', 'w'), indent=1)
print(len(at['unidades']), 'chapadas; ficha completa:', com[0]['nome'], com[0]['uid'])
