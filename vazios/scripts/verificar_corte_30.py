"""Testa duas explicações do Mario (30/12/2026) para hexágonos com 30% ou menos de nativa em 2024:
conversão antiga (já estavam assim em 1985) e área urbana (classe 24 do MapBiomas).
Entrada: hexagonos_coleta_perda.csv e area_classes_2024.csv. Saída: dados/verificacao_corte_30.csv.
O que pode quebrar: mudança de nome de coluna ou hexágono sem par; o assert abaixo para o script."""
import pandas as pd
B = '/mnt/project-files/'
# junta a área urbana de 2024 a cada hexágono
d = pd.read_csv(B + 'vazios/dados/hexagonos_coleta_perda.csv')
u = pd.read_csv(B + 'colecao11/brutos/area_classes_2024.csv')
# um hexágono pode ter mais de uma linha no bruto: soma antes de juntar
u = u.groupby('hex_id', as_index=False)['c24'].sum()
d = d.merge(u, on='hex_id', how='left', validate='one_to_one')
assert len(d) == 21851 and d.c24.notna().all()
# % de nativa sem a área urbana no denominador
d['pct_sem_urbana'] = 100 * d.nat2024 / (d.ter2024 - d.c24)
# fica só com quem tem 30% ou menos em 2024
x = d[d.pct2024 <= 30].copy()
x['ja_em_1985'] = x.pct1985 <= 30
x['sai_sem_urbana'] = x.pct_sem_urbana > 30
x['classe3'] = x.c3.astype(bool)
x['classe3_sai'] = x.classe3 & x.sai_sem_urbana
cols = ['ja_em_1985', 'sai_sem_urbana', 'classe3', 'classe3_sai']
t = x.groupby('bioma')[cols].sum()
t.insert(0, 'ate_30pct_2024', x.groupby('bioma').size())
t.loc['Brasil'] = t.sum()
t.to_csv(B + 'vazios/dados/verificacao_corte_30.csv')
print(t)
