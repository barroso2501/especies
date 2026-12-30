"""
panorama_familias_especies.py

Resume a base integrada de ocorrências de flora (GBIF + speciesLink, D8) por ESPÉCIE e por FAMÍLIA.
A base não traz família: ela vem da Flora e Funga do Brasil (FFB), pelo nome aceito.

Universo: espécies aceitas na FFB, plantas terrestres (sem algas, D9), que são nativas OU constam da lista
de ameaçadas (26 ameaçadas não têm UF nativa informada na FFB e ficam, marcadas em `nativa_ffb`).
Espécies do universo SEM nenhum evento na base também saem na tabela, com zero.

"Evento" = evento de coleta ou observação único, já filtrado (D4-D9). Mede esforço, NÃO abundância.

Uso:
  python panorama_familias_especies.py <ocorrencias_6.parquet> <ffb_nomes_aceitos.csv> <hex_bioma.parquet> <pasta_saida>
Requer: duckdb, pandas, openpyxl.
"""
import sys, json, hashlib, platform
import duckdb, pandas as pd

HASH_BASE_VALIDA = "1f6542863f47690101dea3b79dd0e9b96c123929ee48ed2dcfdec0c24106f4cf"  # versão _6 (regra estrita, 29/12/2026)
POUCOS = 5          # "poucos registros": de 1 a 5 eventos (limiar descritivo, arbitrário)
ANO_RECENTE = 2000  # começo da era GPS (D6)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(occ, ffb, hexb, saida):
    # 1. Confere se a base é a versão válida; as outras cinco do zip são obsoletas
    hashes = {"ocorrencias": sha(occ), "ffb": sha(ffb), "hex_bioma": sha(hexb), "script": sha(__file__)}
    if hashes["ocorrencias"] != HASH_BASE_VALIDA:
        sys.exit("A base de ocorrências não é a versão _6.")
    c = duckdb.connect()

    # 2. Universo de espécies: uma linha por nome aceito (2 homônimos são unidos; ambos na mesma família)
    c.execute(f"""CREATE TABLE u AS
        SELECT nome_cientifico AS especie, any_value(familia) familia, any_value(grupo_ffb) grupo,
               any_value(endemismo) endemismo, any_value(dominios_fitogeograficos) dominios_ffb,
               any_value(ufs_ocorrencia) ufs_ffb, any_value(forma_de_vida) forma_de_vida,
               bool_or(ufs_nativa IS NOT NULL) nativa_ffb, bool_or(ameacada = 'sim') ameacada,
               any_value(categoria_ameaca) categoria
        FROM read_csv('{ffb}', all_varchar=true, header=true)
        WHERE rank = 'ESPECIE' AND grupo_ffb <> 'Algas' AND (ufs_nativa IS NOT NULL OR ameacada = 'sim')
        GROUP BY 1""")

    # 3. Eventos em análise dessas espécies, com o bioma dominante do hexágono (IBGE 2025)
    c.execute(f"""CREATE TABLE e AS
        SELECT o.*, b.bioma FROM '{occ}' o LEFT JOIN '{hexb}' b USING (hex_id)
        WHERE em_analise AND nome_aceito_ffb IN (SELECT especie FROM u)""")

    # 4. Tabela por espécie, com zeros para as que não têm evento
    esp = c.execute(f"""
        SELECT u.*, coalesce(n, 0) eventos, coalesce(nh, 0) hexagonos, coalesce(nr, 0) eventos_desde_2000,
               coalesce(no, 0) eventos_observacao, primeiro_ano, ultimo_ano, biomas_com_registro
        FROM u LEFT JOIN (
            SELECT nome_aceito_ffb especie, count(*) n, count(DISTINCT hex_id) nh,
                   count(*) FILTER (WHERE ano >= {ANO_RECENTE}) nr,
                   count(*) FILTER (WHERE tipo_evidencia = 'observacao') no,
                   min(ano) primeiro_ano, max(ano) ultimo_ano,
                   string_agg(DISTINCT bioma, ' | ' ORDER BY bioma) biomas_com_registro
            FROM e GROUP BY 1) USING (especie)
        ORDER BY familia, especie""").df()
    c.register("esp", esp)

    # 5. Tabela por família
    fam = c.execute(f"""
        SELECT familia, any_value(grupo) grupo, count(*) especies_ffb,
               count(*) FILTER (WHERE eventos > 0) especies_registradas,
               round(100.0 * count(*) FILTER (WHERE eventos > 0) / count(*), 1) pct_registradas,
               count(*) FILTER (WHERE eventos = 0) sem_registro,
               count(*) FILTER (WHERE eventos BETWEEN 1 AND {POUCOS}) com_1_a_5_eventos,
               sum(eventos)::BIGINT eventos, median(eventos) mediana_eventos_por_especie,
               count(*) FILTER (WHERE ameacada) ameacadas,
               round(100.0 * count(*) FILTER (WHERE ameacada) / count(*), 1) pct_ameacadas,
               count(*) FILTER (WHERE ameacada AND eventos = 0) ameacadas_sem_registro,
               count(*) FILTER (WHERE ameacada AND eventos BETWEEN 1 AND {POUCOS}) ameacadas_1_a_5_eventos,
               count(*) FILTER (WHERE ameacada AND eventos > 0 AND eventos_desde_2000 = 0) ameacadas_so_antes_de_2000
        FROM esp GROUP BY 1 ORDER BY especies_ffb DESC""").df()

    # 6. Resumo por status de ameaça
    st = c.execute(f"""
        SELECT CASE WHEN ameacada THEN categoria ELSE 'fora da lista' END AS status, count(*) especies,
               count(*) FILTER (WHERE eventos = 0) sem_registro,
               count(*) FILTER (WHERE eventos BETWEEN 1 AND {POUCOS}) com_1_a_5,
               count(*) FILTER (WHERE eventos >= 20) com_20_ou_mais,
               count(*) FILTER (WHERE hexagonos = 1) em_um_hexagono,
               count(*) FILTER (WHERE eventos > 0 AND eventos_desde_2000 = 0) so_antes_de_2000,
               median(eventos) mediana_eventos, median(hexagonos) mediana_hexagonos
        FROM esp GROUP BY 1 ORDER BY 2""").df()

    # 7. Ameaçadas por bioma ONDE HÁ REGISTRO (uma espécie pode contar em mais de um bioma)
    bio = c.execute("""
        SELECT e.bioma, count(DISTINCT especie) especies, count(DISTINCT especie) FILTER (WHERE ameacada) ameacadas,
               count(*) eventos, count(*) FILTER (WHERE ameacada) eventos_ameacadas
        FROM e JOIN esp ON especie = nome_aceito_ffb GROUP BY 1 ORDER BY 2 DESC""").df()

    # 8. Grava CSVs, planilha com filtros e proveniência
    esp.to_csv(f"{saida}/especies.csv", index=False, encoding="utf-8-sig")
    fam.to_csv(f"{saida}/familias.csv", index=False, encoding="utf-8-sig")
    st.to_csv(f"{saida}/resumo_status.csv", index=False, encoding="utf-8-sig")
    bio.to_csv(f"{saida}/resumo_biomas.csv", index=False, encoding="utf-8-sig")
    leia = pd.DataFrame({"Leia antes": [
        "Fonte: base integrada GBIF + speciesLink, versão _6 de 29/12/2026 (sem cópias da mesma coleta). O IFN não entra (D7).",
        "Evento = coleta ou observação única, depois dos filtros de coordenada e da deduplicação. Mede esforço, não abundância.",
        "Zero eventos = nenhum registro que passou nos filtros. Não quer dizer que a espécie nunca foi coletada nem que esteja ausente.",
        "Família, endemismo e domínios: Flora e Funga do Brasil 393.434. Ameaça: Portaria GM/MMA 1.783/2026.",
        "'ameacada = FALSE' quer dizer fora da lista oficial, e não avaliada como não ameaçada.",
        "23 táxons ameaçados são subespécies ou variedades. A base só vai até espécie, então eles não aparecem aqui.",
        "Registros identificados só até gênero ou família não entram, porque a base não guarda a família deles."]})
    with pd.ExcelWriter(f"{saida}/panorama_familias_especies.xlsx", engine="openpyxl") as x:
        for nome, d in [("Leia antes", leia), ("Famílias", fam), ("Espécies", esp), ("Status", st), ("Biomas", bio)]:
            d.to_excel(x, sheet_name=nome, index=False)
            w = x.sheets[nome]; w.freeze_panes = "B2" if nome != "Leia antes" else None
            if nome != "Leia antes":
                w.auto_filter.ref = w.dimensions
            for col in w.columns:  # largura pela 1ª centena de linhas, com teto
                w.column_dimensions[col[0].column_letter].width = min(120 if nome == "Leia antes" else 38,
                    max(len(str(k.value or "")) for k in col[:100]) + 3)
    json.dump({"sha256": hashes, "python": platform.python_version(), "duckdb": duckdb.__version__,
               "pandas": pd.__version__, "limiares": {"poucos": POUCOS, "ano_recente": ANO_RECENTE}},
              open(f"{saida}/proveniencia.json", "w"), indent=2)
    print(st.to_string()); print(bio.to_string()); print(fam.head(20).to_string())
    print("espécies", len(esp), "registradas", (esp.eventos > 0).sum(), "eventos", esp.eventos.sum(), "famílias", len(fam))


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])

# O que pode quebrar / como perceber:
# - Base errada: o script para, porque confere o hash da versão _6.
# - FFB de outra versão: nomes aceitos mudam e espécies com registro viram zero. Compare "eventos" do final com 2.472.372
#   (só nativas); a soma aqui é um pouco maior por incluir as ameaçadas sem UF nativa.
