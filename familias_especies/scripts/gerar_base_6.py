"""
gerar_base_6.py - base integrada _6 (regra estrita, adotada pelo Mario em 29/12/2026, D12): retira da _5 as cópias da mesma coleta no GBIF.
Cópia = mesmo nome aceito, número, ano e sobrenome de coletor (medir_duplicacao_coletas.py), com mesma data, mesmo hexágono e até 1 km.
As demais suspeitas ficam na base e saem numa lista para revisão. A _5 não é alterada.
Uso: python gerar_base_6.py <ocorrencias_5.parquet> <duplicatas_gbif.parquet> <pasta_saida>     Requer: duckdb.
"""
import sys, json, hashlib, duckdb
O, P, S = sys.argv[1:4]; c = duckdb.connect()
w = "left(dt,10)=left(dt_mantido,10) AND length(dt)>=10 AND length(dt_mantido)>=10 AND km<=1 AND hex_id=hex_mantido"
c.execute(f"COPY (SELECT * FROM '{O}' WHERE NOT (fonte='GBIF' AND id_fonte IN (SELECT id FROM '{P}' WHERE {w}))) TO '{S}/ocorrencias_flora_integrada_6.parquet' (FORMAT parquet, COMPRESSION zstd)")
c.execute(f"COPY (SELECT * FROM '{P}' WHERE NOT coalesce({w}, false)) TO '{S}/copias_a_revisar.parquet' (FORMAT parquet, COMPRESSION zstd)")
n = lambda f, k="true": c.execute(f"SELECT count(*) FROM '{f}' WHERE {k}").fetchone()[0]
B = f"{S}/ocorrencias_flora_integrada_6.parquet"; nat = "em_analise AND origem='nativa'"
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
sp = lambda f: c.execute(f"SELECT count(DISTINCT nome_aceito_ffb), count(DISTINCT hex_id) FROM '{f}'").fetchone()
R = {"eventos_5": n(O), "eventos_6": n(B), "nativas_5": n(O, nat), "nativas_6": n(B, nat), "retirados": n(P, w), "a_revisar": n(f"{S}/copias_a_revisar.parquet"),
     "especies_e_hexagonos_5": sp(O), "especies_e_hexagonos_6": sp(B), "sha256": {"base_5": sha(O), "duplicatas": sha(P), "base_6": sha(B)}, "duckdb": duckdb.__version__}
assert R["eventos_5"] - R["eventos_6"] == R["retirados"] and R["especies_e_hexagonos_5"] == R["especies_e_hexagonos_6"], R
json.dump(R, open(f"{S}/proveniencia.json", "w"), indent=2); print(json.dumps(R, indent=1))
# O que pode quebrar: se a regra retirar uma espécie ou um hexágono inteiro, o script para com erro (não deveria acontecer).
