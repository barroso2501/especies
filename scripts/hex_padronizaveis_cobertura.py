"""
hex_padronizaveis_cobertura.py

Quantos hexágonos permitem riqueza padronizada a um nível de cobertura (D10: primeiro corte 0,7), por janela temporal.
Um hexágono é padronizável se já tem cobertura >= NIVEL (rarefação) ou chega a NIVEL extrapolando até o dobro da amostra
(m = n), limite usual de confiabilidade da extrapolação (Chao et al. 2014). Mesmos limiares mínimos do mapa de completude
(n >= 20 eventos e S >= 10 espécies). Só nativas em análise (D9).

Uso: python hex_padronizaveis_cobertura.py   (roda na pasta do projeto; lê ocorrencias/ e saida_grade/)
Saídas: ocorrencias/hex_padronizaveis_cob07_todos.parquet, _resumo.json e mapa_hex_padronizaveis_cob07.png
Requer: duckdb, numpy, pandas, geopandas, matplotlib.
"""
import duckdb, numpy as np, pandas as pd, json
con=duckdb.connect(); con.execute("SET threads=2")
I="'ocorrencias/ocorrencias_flora_integrada.parquet'"
def tab(filtro):
    return con.execute(f"""WITH fs AS (SELECT hex_id, nome_aceito_ffb sp, count(*) f FROM {I}
      WHERE em_analise AND origem='nativa' AND nome_aceito_ffb IS NOT NULL {filtro} GROUP BY 1,2)
      SELECT hex_id, sum(f) n, count(*) S, sum((f=1)::int) f1, sum((f=2)::int) f2 FROM fs GROUP BY 1""").df()
def cob(n,f1,f2,m=0):
    # Chao et al. 2014: cobertura com n+m eventos (m=0: observada)
    with np.errstate(divide="ignore", invalid="ignore"):
        a=np.where(f2>0,(n-1)*f1/((n-1)*f1+2*f2),(n-1)*(f1-1)/((n-1)*(f1-1)+2))
        a=np.clip(np.nan_to_num(a,nan=0.0),0,1)
        return np.clip(1-(f1/n)*a**(m+1),0,1)
grade=pd.read_parquet('saida_grade/hex_40k_albers.parquet',columns=['hex_id','frac_brasil']); grade=grade[grade.frac_brasil>0]
res={}
for nome,filtro in [("todos os anos",""),("a partir de 1985","AND ano>=1985"),("a partir de 2000","AND ano>=2000")]:
    t=tab(filtro); n,f1,f2,S=(t[c].astype(float).values for c in ("n","f1","f2","S"))
    apto=(n>=20)&(S>=10)
    c0=cob(n,f1,f2); c2=cob(n,f1,f2,m=n)
    rare=apto&(c0>=0.7); extra=apto&(c0<0.7)&(c2>=0.7)
    res[nome]={"eventos_nativas":int(n.sum()),"hex_com_nativas":int(len(t)),"hex_cobertura_estimada":int(apto.sum()),
               "hex_ja_com_0_7":int(rare.sum()),"hex_chegam_a_0_7_extrapolando":int(extra.sum()),
               "hex_padronizaveis_a_0_7":int((rare|extra).sum()),
               "pct_do_pais":round(100*(rare|extra).sum()/len(grade),1)}
    if nome=="todos os anos":
        t["padronizavel_0_7"]=rare|extra; t["modo"]=np.where(rare,"rarefacao",np.where(extra,"extrapolacao",""))
        t.to_parquet('ocorrencias/hex_padronizaveis_cob07_todos.parquet')
print(json.dumps(res,ensure_ascii=False,indent=2))
json.dump(res,open('ocorrencias/hex_padronizaveis_cob07_resumo.json','w'),ensure_ascii=False,indent=2)

# Mapa (todos os anos)
import geopandas as gpd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Patch
g=gpd.read_parquet('saida_grade/hex_40k_albers.parquet'); g=g[g.frac_brasil>0]
t=pd.read_parquet('ocorrencias/hex_padronizaveis_cob07_todos.parquet')[['hex_id','modo']]
g=g.merge(t,on='hex_id',how='left'); g['modo']=g.modo.fillna('')
br=gpd.read_file('/mnt/user-data/uploads/data/BR_Pais_2025.shp').to_crs(g.crs)
T="#3d3d3d"; fig,ax=plt.subplots(figsize=(7.5,8),dpi=150)
g[g.modo==''].plot(ax=ax,color="#e6e6e6",linewidth=0)
g[g.modo=='rarefacao'].plot(ax=ax,color="#257de0",linewidth=0)
g[g.modo=='extrapolacao'].plot(ax=ax,color="#f47230",linewidth=0)
br.boundary.plot(ax=ax,color=T,linewidth=0.3); ax.set_axis_off()
ax.set_xlim(br.total_bounds[[0,2]]+[-50000,50000]); ax.set_ylim(br.total_bounds[[1,3]]+[-50000,50000])
f=lambda x: f"{int(x):,}".replace(",",".")
n1=(g.modo=='rarefacao').sum(); n2=(g.modo=='extrapolacao').sum()
ax.legend(handles=[Patch(facecolor="#257de0",label=f"já com cobertura ≥ 0,7 ({f(n1)})"),
                   Patch(facecolor="#f47230",label=f"chega a 0,7 extrapolando até 2× a amostra ({f(n2)})"),
                   Patch(facecolor="#e6e6e6",label="não padronizável")],
          loc="upper center",bbox_to_anchor=(0.5,0.02),frameon=False,fontsize=8)
fig.suptitle("Hexágonos com riqueza padronizável a cobertura 0,7\nflora nativa terrestre, GBIF + speciesLink, todos os anos",x=0.02,ha="left",fontsize=11,color=T)
fig.text(0.02,0.01,"Cobertura: Chao & Jost (2012); extrapolação: Chao et al. (2014). Grade de 40.000 ha; limite IBGE 2025.",fontsize=6.5,color=T)
plt.subplots_adjust(left=0.01,right=0.99,top=0.9,bottom=0.12)
fig.savefig('ocorrencias/mapa_hex_padronizaveis_cob07.png')

# O que pode quebrar / como perceber:
# - Hexágonos com f1 = 0 têm cobertura 1 e entram por rarefação; com f2 = 0 a fórmula usa a correção de Chao.
# - A extrapolação até 2n é um limite convencional, não um teste: hexágonos perto do limite têm riqueza padronizada instável.
# - O caminho do limite do Brasil está fixo (/mnt/user-data/uploads/data/BR_Pais_2025.shp); ajuste ao rodar em outra máquina.


# ---------------------------------------------------------------------------------------------------------------
# Mapa de níveis alcançáveis (24/12/2026): o nível mais alto em que cada hexágono pode ser padronizado.
# Como a cobertura extrapolada a 2n é sempre >= a observada, "padronizável a C" equivale a cobertura(2n) >= C;
# as classes são encaixadas (quem chega a 0,8 também chega a 0,7, 0,6 e 0,5).
NIVEIS = [0.5, 0.6, 0.7, 0.8, 0.9]
t = tab("")
n, f1, f2, S = (t[c].astype(float).values for c in ("n", "f1", "f2", "S"))
apto = (n >= 20) & (S >= 10)
t["cob_obs"] = np.where(apto, cob(n, f1, f2), np.nan)
t["cob_2n"] = np.where(apto, cob(n, f1, f2, m=n), np.nan)
t["nivel_max"] = np.nan
for nv in NIVEIS:
    t.loc[t.cob_2n >= nv, "nivel_max"] = nv
t.to_parquet('ocorrencias/hex_niveis_padronizacao_todos.parquet')
acum = {f"{nv:.1f}".replace(".", ","): int((t.cob_2n >= nv).sum()) for nv in NIVEIS}
print("hexágonos padronizáveis por nível (acumulado):", acum)
json.dump({"janela": "todos os anos", "hexagonos_com_area_no_brasil": int(len(grade)), "acumulado_por_nivel": acum},
          open('ocorrencias/hex_niveis_padronizacao_resumo.json', 'w'), ensure_ascii=False, indent=2)

g = gpd.read_parquet('saida_grade/hex_40k_albers.parquet'); g = g[g.frac_brasil > 0]
g = g.merge(t[["hex_id", "n", "nivel_max"]], on="hex_id", how="left")
AZ = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]      # rampa sequencial (passos 250 a 700)
rot = ["0,5–0,6", "0,6–0,7", "0,7–0,8", "0,8–0,9", "≥ 0,9"]
fig, ax = plt.subplots(figsize=(7.5, 8.4), dpi=150)
g[g.n.isna()].plot(ax=ax, color="#e6e6e6", linewidth=0)
g[g.n.notna() & g.nivel_max.isna()].plot(ax=ax, color="#c9c9c9", linewidth=0)
for nv, cor in zip(NIVEIS, AZ):
    sel = g.nivel_max == nv
    if sel.any():
        g[sel].plot(ax=ax, color=cor, linewidth=0)
br.boundary.plot(ax=ax, color=T, linewidth=0.3); ax.set_axis_off()
ax.set_xlim(br.total_bounds[[0, 2]] + [-50000, 50000]); ax.set_ylim(br.total_bounds[[1, 3]] + [-50000, 50000])
cont = {nv: int((g.nivel_max == nv).sum()) for nv in NIVEIS}
leg = ([Patch(facecolor=c, label=f"{r} ({f(cont[nv])})") for nv, c, r in zip(NIVEIS, AZ, rot)]
       + [Patch(facecolor="#c9c9c9", label=f"cobertura < 0,5 ou < 20 eventos ou < 10 espécies ({f((g.n.notna() & g.nivel_max.isna()).sum())})"),
          Patch(facecolor="#e6e6e6", label=f"sem eventos de nativas ({f(g.n.isna().sum())})")])
ax.legend(handles=leg, title="Cobertura alcançável (padronizável em qualquer nível até ela)", loc="upper center",
          bbox_to_anchor=(0.5, 0.02), ncol=2, frameon=False, fontsize=7.5, title_fontsize=8)
fig.suptitle("Até que nível de cobertura cada hexágono pode ser padronizado\nflora nativa terrestre, GBIF + speciesLink, todos os anos",
             x=0.02, ha="left", fontsize=11, color=T)
fig.text(0.02, 0.01, "Cobertura extrapolada até o dobro da amostra (Chao et al. 2014); mínimos de 20 eventos e 10 espécies. "
         "Grade de 40.000 ha; limite IBGE 2025.", fontsize=6.5, color=T)
plt.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.16)
fig.savefig('ocorrencias/mapa_hex_niveis_padronizacao.png')
