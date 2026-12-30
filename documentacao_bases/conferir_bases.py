"""conferir_bases.py - confere se as duas bases se ligam por hex_id e refaz os resumos por bioma citados na documentação.
Uso: python conferir_bases.py <pasta_do_projeto> <pasta_saida>     Requer: pandas, pyarrow."""
import sys, json, hashlib, platform, pandas as pd
P, S = sys.argv[1:3]
F = {'grade_biomas': 'biomas_2025/dados/hex_biomas_2019_2025.parquet',
     'plantas': 'd10_base6/mapas/mapa_flora_integrada_base6_por_hex.parquet',
     'cobertura_amostral': 'd10_base6/niveis/hex_cobertura_base5_base6.parquet',
     'uso': 'colecao11/dados/perfil_hexagonos.csv', 'relevo_clima': 'colecao11/dados/ambiente_hexagonos_limpo.csv',
     'degradacao': 'degradacao/dados/metricas_degradacao_d11_2024.csv'}
T = {k: (pd.read_parquet if f.endswith('parquet') else pd.read_csv)(f'{P}/{f}') for k, f in F.items()}
T['uso'] = T['uso'][T['uso'].ano == 2024]
# 1. Mesmos 21.884 hexágonos em todas as tabelas, sem repetição
ids = set(T['grade_biomas'].hex_id)
for k, t in T.items():
    assert len(t) == 21884 and t.hex_id.is_unique and set(t.hex_id) == ids, k
# 2. Junta só as colunas usadas; o bioma vem de uma tabela só
m = T['grade_biomas'][['hex_id', 'bioma_2025', 'cd_regiao', 'nm_regiao', 'frac_regiao']]
for k, cols in {'plantas': ['n', 'S_obs', 'cobertura'], 'cobertura_amostral': ['cob_2n_base_6'],
                'uso': ['nativa_ha', 'terrestre_ha', 'n1_agropecuaria_ha'], 'degradacao': ['nativa_FSC_ha', 'sec_pct'],
                'relevo_clima': ['altitude_media', 'declividade_media', 'prec_anual', 'deficit_anual', 'temp_media']}.items():
    m = m.merge(T[k][['hex_id'] + cols], on='hex_id', validate='1:1')
m['pad'] = m.cob_2n_base_6 >= .7
# 3. Resumos: plantas em contagens; uso em soma de áreas; relevo e clima em medianas entre hexágonos
def resumo(x):
    s = x.sec_pct.notna()
    return pd.Series({'hexagonos': len(x), 'zero_eventos': (x.n == 0).sum(), 'eventos_nativas': x.n.sum(), 'mediana_eventos': x.n.median(),
        'com_20_eventos': (x.n >= 20).sum(), 'padronizaveis_07': x.pad.sum(),
        'nativa_pct_area': 100*x.nativa_ha.sum()/x.terrestre_ha.sum(), 'agropecuaria_pct_area': 100*x.n1_agropecuaria_ha.sum()/x.terrestre_ha.sum(),
        'secundaria_pct_nativa': 100*(x.sec_pct/100*x.nativa_FSC_ha)[s].sum()/x.nativa_FSC_ha[s].sum(),
        'altitude_mediana': x.altitude_media.median(), 'declividade_mediana': x.declividade_media.median(),
        'precipitacao_mediana': x.prec_anual.median(), 'deficit_mediano': x.deficit_anual.median(), 'temperatura_mediana': x.temp_media.median()})
b = m[m.bioma_2025.notna() & (m.bioma_2025 != 'Ilhas Oceânicas')]
t = b.groupby('bioma_2025').apply(resumo, include_groups=False); t.loc['Brasil (21.884)'] = resumo(m)
t.round(2).to_csv(f'{S}/resumo_por_bioma.csv', encoding='utf-8-sig')
# 4. Regiões naturais do IBGE com "Chapada" ou "Chapadões" no nome (rótulo de região, não forma de relevo)
c = m[m.nm_regiao.fillna('').str.contains('Chapad')]
r = c.groupby(['bioma_2025', 'cd_regiao', 'nm_regiao']).agg(hexagonos=('n', 'size'), hex_75_na_regiao=('frac_regiao', lambda s: (s >= .75).sum()),
    zero_eventos=('n', lambda s: (s == 0).sum()), eventos_nativas=('n', 'sum'), padronizaveis_07=('pad', 'sum'))
r.to_csv(f'{S}/regioes_ibge_com_chapada_no_nome.csv', encoding='utf-8-sig')
json.dump({'sha256': {k: hashlib.sha256(open(f'{P}/{f}', 'rb').read()).hexdigest() for k, f in F.items()},
           'python': platform.python_version(), 'pandas': pd.__version__}, open(f'{S}/proveniencia.json', 'w'), indent=1)
print(t.round(1).T.to_string()); print(len(r), r.sum().to_dict())
# O que pode quebrar: tabela trocada por versão com outra grade ou outro ano: o assert para e diz qual tabela.
