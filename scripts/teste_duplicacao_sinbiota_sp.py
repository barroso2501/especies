"""
teste_duplicacao_sinbiota_sp.py

Teste da D9 (item 1 do teste crítico): os eventos do SinBiota (FAPESP), que não têm número de coleta,
duplicam eventos do GBIF nos hexágonos do SP?
Compara o SinBiota com os outros eventos novos do speciesLink no SP em três medidas:
  1. evento do GBIF com a mesma espécie (nome aceito FFB) e o mesmo ano a menos de 100 m, 1 km e 5 km;
  2. pares hexágono x espécie novos (ausentes do GBIF no hexágono) por evento acrescentado;
  3. espécies por evento por rarefação a 50 e 100 eventos, nos mesmos hexágonos com e sem o SinBiota.
Só nativas em análise (D9). Roda a partir da pasta do projeto, com os arquivos em ocorrencias/.
Uso: python teste_duplicacao_sinbiota_sp.py   (requer duckdb, pandas, numpy; semente fixa 42)
"""
import duckdb, pandas as pd, numpy as np
pd.set_option('display.width',250)
con=duckdb.connect(); con.execute("SET threads=2; SET memory_limit='4GB'")
I="'ocorrencias/ocorrencias_flora_integrada.parquet'"; SL="'ocorrencias/specieslink_plantae_preparado.parquet'"; GP="'ocorrencias/gbif_plantae_br_preparado.parquet'"
# hexes do SP: hexágonos com registros do speciesLink do SP (consistent)
con.execute(f"CREATE TABLE hsp AS SELECT DISTINCT hex_id FROM {SL} WHERE uf_arquivo='SP' AND coord_classe='consistent' AND hex_id IS NOT NULL")
# eventos em análise, nativas, com coordenada
con.execute(f"""CREATE TABLE ev AS
 SELECT i.fonte, i.id_fonte, i.hex_id, i.ano, i.nome_aceito_ffb esp, i.tipo_evidencia,
   CASE WHEN i.fonte='GBIF' THEN 'GBIF' WHEN s.collectionCode='SinBiota' THEN 'SinBiota'
        WHEN i.tipo_evidencia='especime' THEN 'SL_especime' ELSE 'SL_outros' END grupo,
   coalesce(g.lat, s.lat) lat, coalesce(g.lon, s.lon) lon
 FROM {I} i
 LEFT JOIN (SELECT CAST(gbifID AS VARCHAR) gid, lat, lon FROM {GP}) g ON i.fonte='GBIF' AND g.gid=i.id_fonte
 LEFT JOIN (SELECT CAST(id_sl AS VARCHAR)||'|'||uf_arquivo sid, lat, lon, collectionCode FROM {SL}) s ON i.fonte='speciesLink' AND s.sid=i.id_fonte
 WHERE i.em_analise AND i.origem='nativa' AND i.hex_id IN (SELECT hex_id FROM hsp)""")
print(con.execute("SELECT grupo, count(*) eventos, count(DISTINCT hex_id) hex, count(DISTINCT esp) esp FROM ev GROUP BY 1 ORDER BY 2 DESC").df().to_string())

# Teste 1 (corrigido em 24/12/2026: eventos sem vizinho contam como 0 no denominador): vizinho no GBIF, mesma espécie e mesmo ano, a <1 km e <5 km (distância aproximada em km)
t1=con.execute("""
 WITH a AS (SELECT * FROM ev WHERE grupo<>'GBIF'), g AS (SELECT * FROM ev WHERE grupo='GBIF'),
 m AS (SELECT a.grupo, a.id_fonte,
        min(111.32*sqrt(power(a.lat-g.lat,2)+power((a.lon-g.lon)*cos(radians(a.lat)),2))) d
       FROM a JOIN g ON g.esp=a.esp AND g.ano=a.ano AND abs(g.lat-a.lat)<0.05 AND abs(g.lon-a.lon)<0.05
       GROUP BY 1,2)
 SELECT a.grupo, count(*) eventos,
   round(100*avg(coalesce(m.d<1, FALSE)::int),1) pct_gbif_mesma_esp_ano_1km,
   round(100*avg(coalesce(m.d<5, FALSE)::int),1) pct_gbif_mesma_esp_ano_5km,
   round(100*avg(coalesce(m.d<0.1, FALSE)::int),1) pct_gbif_mesma_esp_ano_100m
 FROM a LEFT JOIN m USING (grupo, id_fonte) GROUP BY 1 ORDER BY 2 DESC""").df()
t1=t1.fillna(0); print(t1.to_string())

# Teste 2: espécies novas para o hexágono (ausentes do GBIF nesse hexágono) por evento acrescentado
t2=con.execute("""
 WITH gp AS (SELECT DISTINCT hex_id, esp FROM ev WHERE grupo='GBIF')
 SELECT a.grupo, count(*) eventos,
   count(DISTINCT CASE WHEN gp.esp IS NULL THEN a.hex_id||'|'||a.esp END) pares_novos,
   round(count(DISTINCT CASE WHEN gp.esp IS NULL THEN a.hex_id||'|'||a.esp END)::DOUBLE/count(*),3) pares_novos_por_evento,
   round(100*avg((gp.esp IS NOT NULL)::int),1) pct_esp_ja_no_hex
 FROM ev a LEFT JOIN gp ON gp.hex_id=a.hex_id AND gp.esp=a.esp WHERE a.grupo<>'GBIF' GROUP BY 1 ORDER BY 2 DESC""").df()
print(t2.to_string())

# Teste 3: espécies por evento, com e sem SinBiota, controlando n por rarefação a n fixo
ev=con.execute("SELECT hex_id, grupo, esp FROM ev").df()
rng=np.random.default_rng(42)
def rare(sp, n, reps=20):
    sp=np.asarray(sp); return np.mean([len(set(rng.choice(sp,n,replace=False))) for _ in range(reps)])
hex_sb=set(ev.loc[ev.grupo=='SinBiota','hex_id'])
rows=[]
for N in (50,100):
    for h,d in ev.groupby('hex_id'):
        tem=h in hex_sb
        todos=d.esp.values; sem=d.loc[d.grupo!='SinBiota','esp'].values
        if tem and len(sem)>=N and len(todos)>=N:
            rows.append(dict(N=N,hex=h,tipo='com SinBiota: todos os eventos',S=rare(todos,N)))
            rows.append(dict(N=N,hex=h,tipo='com SinBiota: sem os eventos do SinBiota',S=rare(sem,N)))
            sbn=d.loc[d.grupo=='SinBiota','esp'].values
            if len(sbn)>=N: rows.append(dict(N=N,hex=h,tipo='com SinBiota: só eventos do SinBiota',S=rare(sbn,N)))
        elif not tem and len(todos)>=N:
            rows.append(dict(N=N,hex=h,tipo='sem SinBiota',S=rare(todos,N)))
r=pd.DataFrame(rows)
t3=r.groupby(['N','tipo']).S.agg(['count','median','mean']).round(1); print(t3.to_string())
# pareado: mesmo hexágono, com e sem os eventos do SinBiota
for N in (50,100):
    p=r[(r.N==N)&r.tipo.str.startswith('com SinBiota: ')].pivot(index='hex',columns='tipo',values='S').dropna(subset=['com SinBiota: todos os eventos','com SinBiota: sem os eventos do SinBiota'])
    dif=p['com SinBiota: todos os eventos']-p['com SinBiota: sem os eventos do SinBiota']
    print(N, 'hex pareados', len(p), 'diferença mediana (todos - sem SinBiota)', round(dif.median(),2), 'média', round(dif.mean(),2), '% hex com diferença>0', round(100*(dif>0).mean(),1))
t1.to_csv('ocorrencias/teste_sinbiota_sp_vizinhos.csv',index=False); t2.to_csv('ocorrencias/teste_sinbiota_sp_pares_novos.csv',index=False); t3.to_csv('ocorrencias/teste_sinbiota_sp_rarefacao.csv')
# fração do esforço do SinBiota por hexágono
print(con.execute("""SELECT count(*) hex_com_sb, median(sb::DOUBLE/tot) mediana_frac_sb, sum((sb::DOUBLE/tot>0.5)::int) hex_sb_maioria
 FROM (SELECT hex_id, count(*) FILTER (WHERE grupo='SinBiota') sb, count(*) tot FROM ev GROUP BY 1) WHERE sb>0""").df().to_string())

# O que pode quebrar / como perceber:
# - A distância é aproximada (plano local); serve para limiares de 100 m a 5 km, não para precisão métrica.
# - "SP" = hexágonos com coordenada consistente do speciesLink do SP; inclui hexágonos de borda com UFs vizinhas.
# - A rarefação usa 20 repetições por hexágono; os valores variam na primeira casa decimal se a semente mudar.
