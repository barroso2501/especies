"""
gbif_csv_para_parquet.py - converte o download simples do GBIF (DOI 10.15468/dl.4qrtve) para Parquet, só com as colunas usadas.
Antes: cat 0010018-261214114630708.zip.00[1-6] > g.zip ; unzip g.zip   (o unzip confere a integridade)
Uso: python gbif_csv_para_parquet.py <download.csv> <gbif.parquet>
"""
import sys, duckdb
ent, sai = sys.argv[1:3]
c = duckdb.connect()
# Lê tudo como texto (sem interpretar aspas) para preservar as casas decimais publicadas
c.execute(f"""COPY (SELECT gbifID,datasetKey,occurrenceID,basisOfRecord,institutionCode,collectionCode,catalogNumber,species,speciesKey,taxonKey,taxonRank,
 verbatimScientificName,decimalLatitude lat_txt,decimalLongitude lon_txt,coordinateUncertaintyInMeters unc,year,eventDate,month,day,recordedBy,recordNumber,stateProvince,locality,issue
 FROM read_csv('{ent}',delim='\t',header=true,all_varchar=true,quote='',escape='',max_line_size=10000000)) TO '{sai}' (FORMAT parquet,COMPRESSION zstd)""")
n = c.execute(f"SELECT count(*) FROM '{sai}'").fetchone()[0]
print(n, "registros; esperado 5.885.625")
# O que pode quebrar: parte faltando no cat (o unzip acusa erro) ou download de outra data (a contagem muda).
