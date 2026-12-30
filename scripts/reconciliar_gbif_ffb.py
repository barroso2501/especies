"""
reconciliar_gbif_ffb.py

Casa as espécies do download do GBIF (campo `species`, backbone do GBIF) com a Flora e Funga do Brasil
(FFB), que é a referência taxonômica do projeto (regra 4 da KB): nome aceito da FFB como chave.

Ordem de casamento, por binômio (gênero + epíteto, sem autor), primeiro com o nome interpretado pelo GBIF
(`species`) e, se falhar, com o nome publicado pela fonte (`verbatimScientificName`), porque o backbone do
GBIF às vezes converte o nome para um sinônimo que a FFB não reconhece:
  1. nome aceito da FFB em nível de espécie              -> casamento = 'nome_aceito'  (ou 'verbatim_nome_aceito')
  2. sinônimo da FFB (binômio do sinônimo)                -> casamento = 'via_sinonimo' (ou 'verbatim_via_sinonimo')
     se o mesmo sinônimo aponta para mais de um aceito   -> casamento = 'sinonimo_ambiguo' (não resolvido)
  3. nada                                                 -> casamento = 'sem_casamento'

Também traz a ORIGEM no Brasil, derivada das UFs da FFB:
  nativa   = tem ao menos uma UF em ufs_nativa
  exotica  = sem UF nativa e com UF em ufs_exotica (naturalizada ou cultivada)
  sem_info = sem nenhuma das duas

Uso:
    python reconciliar_gbif_ffb.py <preparado.parquet> <gbif_bruto.parquet> <ffb_flora_nomes_aceitos.csv> <ffb_sinonimos.csv> <saida.parquet>
Saída: uma linha por par (`species`, binômio do `verbatimScientificName`), com nome aceito na FFB, origem,
ameaça e nº de eventos. Juntar aos registros pelos dois campos.
Requer: duckdb, pandas.
"""
import sys
import duckdb
import pandas as pd


def binomio(s):
    """Primeiras duas palavras, sem 'x' de híbrido e sem espaços extras."""
    p = str(s).replace(" × ", " ").replace(" x ", " ").split()
    return " ".join(p[:2]) if len(p) >= 2 else None


def main(caminho_prep, caminho_bruto, caminho_aceitos, caminho_sin, caminho_saida):
    con = duckdb.connect(); con.execute("SET threads=2; SET memory_limit='3GB'")
    # 1. Pares (species, binômio verbatim) com nº de eventos únicos no cenário padrão
    g = con.execute(f"""
        SELECT p.species,
               array_to_string(list_slice(string_split(regexp_replace(trim(b.verbatimScientificName), ' [x×] ', ' ', 'g'), ' '), 1, 2), ' ') AS verbatim_binomio,
               any_value(p.family) AS familia_gbif,
               count(*) FILTER (WHERE p.usar AND p.primeiro_do_evento) AS eventos_usados,
               count(*) AS registros
        FROM '{caminho_prep}' p JOIN (SELECT gbifID, verbatimScientificName FROM '{caminho_bruto}') b USING (gbifID)
        WHERE p.species IS NOT NULL GROUP BY 1, 2""").df()
    g["binomio"] = g.species.map(binomio)

    # 2. FFB: nomes aceitos em nível de espécie e atributos
    a = pd.read_csv(caminho_aceitos, dtype=str)
    esp = a[a["rank"] == "ESPECIE"].copy()
    esp["binomio"] = esp.nome_cientifico.map(binomio)
    esp["origem"] = "sem_info"
    esp.loc[esp.ufs_exotica.notna() & esp.ufs_nativa.isna(), "origem"] = "exotica"
    esp.loc[esp.ufs_nativa.notna(), "origem"] = "nativa"
    cols = ["taxonID", "familia", "grupo_ffb", "origem", "endemismo", "dominios_fitogeograficos", "ameacada", "categoria_ameaca"]
    attrs = esp[["binomio"] + cols].drop_duplicates("binomio").set_index("binomio")
    aceitos = set(attrs.index)

    # 3. Sinônimos -> binômio aceito (sinônimos que também são nome aceito ficam de fora)
    s = pd.read_csv(caminho_sin, dtype=str)
    s["bin_sin"] = s.sinonimo.map(binomio); s["bin_aceito"] = s.nome_aceito.map(binomio)
    s = s[s.bin_sin.notna() & s.bin_aceito.notna() & (s.bin_sin != s.bin_aceito) & ~s.bin_sin.isin(aceitos)]
    n_alvos = s.groupby("bin_sin").bin_aceito.nunique()
    sin_unico = s[s.bin_sin.isin(n_alvos[n_alvos == 1].index)].drop_duplicates("bin_sin").set_index("bin_sin").bin_aceito.to_dict()
    sin_ambiguo = set(n_alvos[n_alvos > 1].index)

    def casar(b):
        if b in aceitos: return b, "nome_aceito"
        if b in sin_unico and sin_unico[b] in aceitos: return sin_unico[b], "via_sinonimo"
        if b in sin_ambiguo: return None, "sinonimo_ambiguo"
        return None, "sem_casamento"

    # 4. Casamento: primeiro o nome interpretado; se falhar, o publicado
    res = []
    for b, v in zip(g.binomio, g.verbatim_binomio):
        nome, tipo = casar(b)
        if nome is None and v and v != b:
            nome_v, tipo_v = casar(v)
            if nome_v is not None:
                nome, tipo = nome_v, "verbatim_" + tipo_v
        res.append((nome, tipo))
    g["nome_aceito_ffb"] = [r[0] for r in res]; g["casamento"] = [r[1] for r in res]
    out = g.join(attrs, on="nome_aceito_ffb")
    out.loc[out.nome_aceito_ffb.isna(), "origem"] = "fora_da_ffb"
    out.to_parquet(caminho_saida, index=False)

    # 5. Resumo
    resumo = out.groupby("casamento").agg(pares=("species", "size"), eventos=("eventos_usados", "sum"))
    resumo["pct_eventos"] = (100 * resumo.eventos / resumo.eventos.sum()).round(2)
    print(resumo.to_string())
    o = out.groupby("origem").agg(pares=("species", "size"), eventos=("eventos_usados", "sum"))
    o["pct_eventos"] = (100 * o.eventos / o.eventos.sum()).round(2)
    print(o.to_string())
    print("espécies FFB distintas casadas:", out.nome_aceito_ffb.nunique())


if __name__ == "__main__":
    main(*sys.argv[1:6])

# O que pode quebrar / como perceber:
# - Casamento por binômio ignora autor: homônimos (mesmo binômio, autores diferentes) casam com o aceito errado.
#   Raro, mas possível; não é detectado.
# - O nome publicado (verbatim) só é usado quando o interpretado falha; se o GBIF converteu para um nome que a FFB
#   aceita mas como espécie DIFERENTE (sinonimização divergente), o casamento fica com o nome convertido.
# - 'fora_da_ffb' mistura exóticas não listadas, grafias diferentes e erros de identificação; não tratar como exótica.
