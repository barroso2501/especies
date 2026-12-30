"""estabilidade_dominios.py - em quantos dos 9 pares de limites (10, 20, 50 eventos x 1985, 2000, 2010) cada domínio é vazio em 50% ou mais da área
e tem 50% ou mais da terra dos vazios convertida; e quais domínios concentram os vazios com menos de 20% de nativa.
Uso: python estabilidade_dominios.py <pasta_dados_vazios>   Requer: pandas. Rode antes vazios_por_ambiente.py."""
import sys, pandas as pd
D = sys.argv[1]; d = pd.read_csv(f'{D}/hexagonos_vazios.csv'); L = []
for k in (10, 20, 50):
    for a in (1985, 2000, 2010):
        v = d[(d.n < k) | (d[f'n{a}'] < k)]                                   # vazio com este par de limites
        ch = ['nm_dominio', 'bioma']; g = v.groupby(ch); T = d.groupby(ch).terrestre_ha.sum()
        x = pd.DataFrame({'vazio_pct': 100 * g.terrestre_ha.sum() / T, 'conv': 100 - 100 * g.nativa_ha.sum() / g.terrestre_ha.sum(),
                          'criticos_pct': 100 * v[v.nativa_pct < 20].groupby(ch).size() / (v.nativa_pct < 20).sum()}).reset_index()
        L.append(x.assign(eventos=k, ano=a, alvo=(x.vazio_pct >= 50) & (x.conv >= 50)))
x = pd.concat(L); r = x.groupby(['nm_dominio', 'bioma']).agg(vezes_em_9=('alvo', 'sum'), vazio_min=('vazio_pct', 'min'), vazio_max=('vazio_pct', 'max'), conv_min=('conv', 'min'), conv_max=('conv', 'max'), criticos_min=('criticos_pct', 'min'), criticos_max=('criticos_pct', 'max')).sort_values('vezes_em_9', ascending=False).round(1)
r.to_csv(f'{D}/estabilidade_dominios.csv', encoding='utf-8-sig'); print(r.head(14).to_string())
# O que pode quebrar: rodar com hexagonos_vazios.csv de outra versão; o par (20, 2000) tem de dar os mesmos 7 domínios do gráfico.
