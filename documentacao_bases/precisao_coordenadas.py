"""precisao_coordenadas.py - recupera do bruto do GBIF as coordenadas e a incerteza dos eventos da base _6 e mede a precisão.
Antes: cat 0010018-261214114630708.zip.00[1-6] > g.zip ; unzip g.zip
Uso: python precisao_coordenadas.py <download.csv> <pasta_do_projeto> <saida.csv>     Requer: duckdb, numpy, pandas, pyproj, shapely, geopandas."""
import sys, importlib.util, duckdb, numpy as np, pandas as pd
B, P, S = sys.argv[1:4]; c = duckdb.connect()
# 1. Lê só o necessário do bruto, como texto, para manter as casas decimais publicadas
c.execute(f"""CREATE TABLE g AS SELECT gbifID id, decimalLongitude lon, decimalLatitude lat, try_cast(coordinateUncertaintyInMeters AS DOUBLE) u
 FROM read_csv('{B}',delim='\t',header=true,all_varchar=true,quote='',escape='',max_line_size=10000000)""")
c.execute(f"""CREATE TABLE j AS SELECT o.*, lon, lat, u, lon::DOUBLE x, lat::DOUBLE y,
 greatest(length(split_part(lon,'.',2)), length(split_part(lat,'.',2))) casas
 FROM '{P}/familias_especies/base_6/ocorrencias_flora_integrada_6.parquet' o LEFT JOIN g ON g.id=o.id_fonte WHERE fonte='GBIF'""")
# 2. Refaz o hexágono pela fórmula da grade e compara com o da base
d = c.sql("SELECT hex_id, x, y FROM j WHERE x IS NOT NULL").df()
s = importlib.util.spec_from_file_location('gr', f'{P}/knowledge/scripts/gerar_grade_hex_40k_albers.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
q, r = m.ponto_para_hex(d.x.values, d.y.values)
h = pd.Series(q.astype(int)).astype(str).radd('H') + '_' + pd.Series(r.astype(int)).astype(str)
print('eventos do GBIF:', c.sql('SELECT count(*) n FROM j').df().n[0], '| com coordenada no bruto:', len(d), '| mesmo hexágono:', int((h.values == d.hex_id.values).sum()))
# 3. Precisão dos eventos de nativas em análise, por período e por tipo de evidência
med = """count(*) eventos, round(100.0*count(u)/count(*),1) pct_com_incerteza, median(u) incerteza_mediana_m,
 round(100.0*avg((casas<=2)::INT),1) pct_ate_2_casas,
 round(100.0*avg((abs(x*60-round(x*60))<0.002 AND abs(y*60-round(y*60))<0.002)::INT),1) pct_minuto_inteiro"""
w = "FROM j WHERE em_analise AND origem='nativa'"
t = c.sql(f"SELECT 'todos' grupo,{med} {w} UNION ALL SELECT periodo,{med} {w} GROUP BY periodo UNION ALL SELECT tipo_evidencia,{med} {w} GROUP BY tipo_evidencia").df()
t.to_csv(S, index=False, encoding='utf-8-sig'); print(t.to_string())
# O que pode quebrar: bruto de outra data deixa eventos sem coordenada; a primeira linha impressa mostra a diferença.
