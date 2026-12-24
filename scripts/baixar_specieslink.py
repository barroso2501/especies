"""
baixar_specieslink.py

Baixa registros de plantas (kingdom = Plantae) do Brasil da API do speciesLink (https://specieslink.net/ws/1.0/),
por UF e por classe de qualidade da coordenada, e grava um CSV compactado por UF. Roda no SEU computador:
o ambiente do Claude não alcança o speciesLink.

Dois modos:
  1) contar (recomendado primeiro): só conta os registros, sem baixar. Rápido; mostra o tamanho da tarefa.
  2) baixar: baixa tudo, UF por UF. Pode ser interrompido e retomado: páginas já baixadas são puladas.

COMO RODAR NO SPYDER (botão Run / F5): edite as linhas MODO e UFS_PARA_BAIXAR logo abaixo de "Parâmetros"
e rode o arquivo. Comece com MODO = "contar"; depois troque para "baixar".
No terminal também funciona, e o argumento tem prioridade sobre MODO:
       python baixar_specieslink.py contar
       python baixar_specieslink.py baixar DF GO

A chave da API NÃO vai no script nem no chat. Crie um arquivo de texto chamado
specieslink_apikey.txt, na mesma pasta do script, contendo só a chave.

Saída (pasta SAIDA abaixo):
  contagens.csv                         contagem por UF e classe de coordenada
  specieslink_plantae_<UF>.csv.gz       registros, uma linha por registro, com a coluna coord_classe
  log.txt                               o que foi feito, com data e hora (proveniência)

Requer: Python 3.9+ e o pacote requests (pip install requests).
"""
import csv
import gzip
import json
import os
import sys
import time
from datetime import datetime

import requests

# ----------------------------------------------------------------------------
# Parâmetros
# ----------------------------------------------------------------------------
# >>> EDITE AQUI PARA RODAR PELO SPYDER <<<
MODO = "contar"                          # "contar" primeiro; depois "baixar"
UFS_PARA_BAIXAR = []                     # vazio = todas as UFs; ou, por exemplo, ["DF"] para testar

URL = "https://specieslink.net/ws/1.0/search"
SAIDA = r"C:\TEMP\specieslink"           # pasta de saída (criada se não existir)
UFS = ["AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA",
       "PB", "PE", "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO"]
# Classes de coordenada do speciesLink. 'automatic' = coordenada atribuída pelo município (inútil para a
# grade, mas útil para medir sobreposição com o GBIF). 'absent' e 'blocked' não têm coordenada.
CLASSES = ["consistent", "suspect", "automatic"]
FILTROS = {"kingdom": "Plantae", "country": "Brazil"}
LIMIT = 5000                             # máximo da API por página
PAUSA = 1.0                              # segundos entre chamadas (para não sobrecarregar o servidor)
# Campos guardados de cada registro (os demais são descartados para economizar espaço)
CAMPOS = ["institutionCode", "collectionCode", "catalogNumber", "barcode", "basisOfRecord",
          "kingdom", "family", "genus", "specificEpithet", "infraspecificEpithet", "scientificName",
          "scientificNameAuthorship", "identifiedBy", "yearIdentified", "typeStatus",
          "recordedBy", "recordNumber", "yearCollected", "monthCollected", "dayCollected",
          "country", "stateProvince", "county", "locality",
          "decimalLatitude", "decimalLongitude", "coordinatePrecision", "modified"]
# Além dos CAMPOS acima, o script grava lon_geom e lat_geom, tiradas da geometria do GeoJSON (onde a API
# põe as coordenadas), e a coluna props_extras com as propriedades que não estão em CAMPOS (em JSON).


def pasta_do_script():
    """Pasta onde está o script. No Spyder/IPython, __file__ às vezes não existe: usa a pasta de trabalho atual."""
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except NameError:
        return os.getcwd()


def chave():
    caminho = os.path.join(pasta_do_script(), "specieslink_apikey.txt")
    if not os.path.exists(caminho):
        sys.exit(f"Crie o arquivo {caminho} com a sua chave da API do speciesLink.")
    global APIKEY_PARA_OCULTAR
    APIKEY_PARA_OCULTAR = open(caminho, encoding="utf-8").read().strip()
    return APIKEY_PARA_OCULTAR


APIKEY_PARA_OCULTAR = None              # preenchida em chave(); usada para esconder a chave nos logs


def log(msg):
    msg = str(msg)
    if APIKEY_PARA_OCULTAR:
        msg = msg.replace(APIKEY_PARA_OCULTAR, "***")   # nunca gravar a chave no log nem na tela
    linha = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(linha)
    with open(os.path.join(SAIDA, "log.txt"), "a", encoding="utf-8") as f:
        f.write(linha + "\n")


def chamar(params, tentativas=5):
    """GET com novas tentativas e espera crescente em caso de erro de rede ou do servidor."""
    for t in range(tentativas):
        try:
            r = requests.get(URL, params=params, timeout=(30, 300))  # 30 s para conectar, 300 s sem resposta
            if r.status_code == 200:
                return r.json()
            log(f"  HTTP {r.status_code} (tentativa {t+1}): {r.text[:200]}")
        except (requests.RequestException, json.JSONDecodeError) as e:
            log(f"  erro (tentativa {t+1}): {e}")
        time.sleep(10 * (t + 1))
    seguro = {k: ("***" if k == "apikey" else v) for k, v in params.items()}
    raise RuntimeError(f"falhou após {tentativas} tentativas: {seguro}")


def contar(apikey, uf, classe):
    p = {**FILTROS, "stateProvince": uf, "coordinates": classe, "limit": 0, "apikey": apikey}
    return int(chamar(p).get("numberMatched", 0))


def modo_contar(apikey):
    """Conta por UF e grava cada linha assim que termina (o arquivo não fica vazio se cair no meio).
    Pode ser retomado: UFs já presentes em contagens.csv são puladas. Uma UF que falhar é registrada no
    log e o script segue para a próxima."""
    saida = os.path.join(SAIDA, "contagens.csv")
    feitas = set()
    if os.path.exists(saida) and os.path.getsize(saida) > 0:
        with open(saida, encoding="utf-8") as f:
            feitas = {lin["uf"] for lin in csv.DictReader(f)}
    novo = not feitas
    with open(saida, "a" if not novo else "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if novo:
            w.writerow(["uf"] + CLASSES + ["total", "coordinates_yes"]); f.flush()
        for uf in UFS:
            if uf in feitas:
                continue
            try:
                n = [contar(apikey, uf, c) for c in CLASSES]; time.sleep(PAUSA)
                sim = contar(apikey, uf, "yes")        # conferência: soma das classes x "yes"
            except RuntimeError as e:
                log(f"{uf}: contagem falhou, pulando ({e}). Rode de novo depois para tentar só as que faltam.")
                continue
            w.writerow([uf] + n + [sum(n), sim]); f.flush()   # grava já
            log(f"{uf}: " + ", ".join(f"{c}={x:,}" for c, x in zip(CLASSES, n)) + f" | yes={sim:,}")
    log(f"contagens em {saida}")


def linha_do_registro(classe, ft):
    """Uma linha do CSV a partir de um registro GeoJSON. Os nomes das propriedades são casados sem diferenciar
    maiúsculas/minúsculas (a API pode devolver 'catalognumber' em vez de 'catalogNumber'). As coordenadas vêm
    da geometria (Point: [longitude, latitude])."""
    pr = ft.get("properties", {}) or {}
    pr_min = {k.lower(): v for k, v in pr.items()}
    valores = [pr_min.get(c.lower()) for c in CAMPOS]
    geom = ft.get("geometry") or {}
    coords = geom.get("coordinates") if geom.get("type") == "Point" else None
    lon, lat = (coords[0], coords[1]) if coords and len(coords) >= 2 else (None, None)
    conhecidos = {c.lower() for c in CAMPOS}
    extras = {k: v for k, v in pr.items() if k.lower() not in conhecidos}
    return [classe] + valores + [lon, lat, json.dumps(extras, ensure_ascii=False) if extras else None]


def modo_baixar(apikey, ufs):
    """Baixa página a página SEM contar antes (as contagens de UFs grandes podem levar horas ou cair).
    Uma classe termina quando a página vem com menos de LIMIT registros. Progresso salvo a cada página;
    rodar de novo retoma de onde parou. Uma página que falhar 5 vezes é registrada e a classe é deixada
    para a próxima execução."""
    for uf in ufs:
        arq = os.path.join(SAIDA, f"specieslink_plantae_{uf}.csv.gz")
        feito = os.path.join(SAIDA, f".feito_{uf}.json")          # controle para retomar
        prog = json.load(open(feito)) if os.path.exists(feito) else {}
        novo = not os.path.exists(arq)
        with gzip.open(arq, "at", newline="", encoding="utf-8") as gz:
            w = csv.writer(gz)
            if novo:
                w.writerow(["coord_classe"] + CAMPOS + ["lon_geom", "lat_geom", "props_extras"])
            nomes_registrados = False
            for classe in CLASSES:
                if prog.get(classe + "_completo"):
                    continue
                offset = prog.get(classe, 0)
                log(f"{uf} {classe}: baixando a partir de {offset:,}")
                while True:
                    p = {**FILTROS, "stateProvince": uf, "coordinates": classe,
                         "offset": offset, "limit": LIMIT, "apikey": apikey}
                    try:
                        feats = chamar(p).get("features", [])
                    except RuntimeError as e:
                        log(f"  {uf} {classe}: página em {offset:,} falhou; fica para a próxima execução ({e})")
                        break
                    if feats and not nomes_registrados:     # proveniência: nomes reais dos campos da API
                        log(f"  campos devolvidos pela API: {sorted((feats[0].get('properties') or {}).keys())}")
                        log(f"  geometria do 1º registro: {feats[0].get('geometry')}")
                        nomes_registrados = True
                    for ft in feats:
                        w.writerow(linha_do_registro(classe, ft))
                    gz.flush()
                    offset += len(feats)
                    prog[classe] = offset
                    if len(feats) < LIMIT:                     # última página desta classe
                        prog[classe + "_completo"] = True
                    json.dump(prog, open(feito, "w"))          # salva o progresso a cada página
                    print(f"  {uf} {classe}: {offset:,} registros", end="\r")  # progresso (sem chave)
                    if prog.get(classe + "_completo"):
                        log(f"{uf} {classe}: completo, {offset:,} registros")
                        break
                    time.sleep(PAUSA)


if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True)
    # Argumento do terminal tem prioridade; sem argumento (Spyder), vale o MODO definido no topo.
    # O Spyder às vezes passa argumentos próprios: só "contar" e "baixar" são reconhecidos.
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if args and args[0] in ("contar", "baixar"):
        modo, ufs = args[0], [u.upper() for u in args[1:]]
    else:
        modo, ufs = MODO, [u.upper() for u in UFS_PARA_BAIXAR]
    if modo not in ("contar", "baixar"):
        raise ValueError(f'MODO deve ser "contar" ou "baixar", não {modo!r}')
    apikey = chave()
    log(f"início: modo={modo} filtros={FILTROS} classes={CLASSES}")
    if modo == "contar":
        modo_contar(apikey)
    else:
        modo_baixar(apikey, ufs or UFS)
    log("fim")

# O que pode quebrar / como perceber:
# - "Crie o arquivo ... specieslink_apikey.txt": no Spyder, a pasta de trabalho precisa ser a do script
#   (no console: %cd C:\caminho\da\pasta) ou o arquivo da chave precisa estar ao lado do script.
# - Chave inválida ou ausente: HTTP 401/403 no log, ou a mensagem pedindo o arquivo specieslink_apikey.txt.
# - country=Brazil com grafia que a API não reconhece: contagens zeradas em todas as UFs. Teste no navegador:
#   https://specieslink.net/ws/1.0/search?kingdom=Plantae&country=Brazil&limit=0&apikey=SUA_CHAVE
# - Soma das classes diferente de "coordinates_yes" no contagens.csv: alguma classe de coordenada fora da lista.
# - Contagem de UFs grandes (BA, MG, SP...) pode levar mais de uma hora ou cair: o modo "contar" pula a UF que
#   falhar e segue; o modo "baixar" não depende das contagens.
# - Offset máximo: a documentação não informa. Se uma UF grande terminar com número redondo de registros e as
#   páginas seguintes falharem sempre no mesmo offset, é sinal de teto; me avise para dividir aquela UF.
# - Para conferir se uma classe veio completa, compare o total baixado (no log) com contagens.csv, quando houver.
# - Versão de 22/12/2026: a anterior não lia a geometria (coordenadas vazias) e casava os nomes dos campos
#   diferenciando maiúsculas. Arquivos baixados com ela precisam ser baixados de novo: apague
#   specieslink_plantae_<UF>.csv.gz e .feito_<UF>.json antes de rodar.
# - Se uma coluna de CAMPOS vier sempre vazia, veja no log a linha "campos devolvidos pela API" e a coluna
#   props_extras: o dado pode estar lá com outro nome.
