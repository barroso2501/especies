import duckdb,pandas as pd
B=["Amazônia","Caatinga","Cerrado","Mata Atlântica","Pampa","Pantanal"]
hb=pd.read_parquet("r/biomas2025_flora_hex_bioma.parquet")
f=pd.read_csv("repo/dados/ffb_393.434_flora_nomes_aceitos.csv",dtype=str)
f=f[(f["rank"]=="ESPECIE")&f.grupo_ffb.isin(["Angiospermas","Gimnospermas","Samambaias e Licófitas","Briófitas"])].copy()
f["sp"]=f.nome_cientifico.str.split().str[:2].str.join(" ");f=f.drop_duplicates("sp")
sem=set(f[f.dominios_fitogeograficos.isna()].sp); d=f.set_index("sp").dominios_fitogeograficos.fillna("").to_dict()
c=duckdb.connect();c.register("hb",hb)
o=c.execute("""select hb.bioma,nome_aceito_ffb sp,count(*) n,count(*) filter(where frac_bioma_dominante>0.9999) nint from 'occ/ocorrencias_flora_integrada_5.parquet' i join hb using(hex_id) where em_analise and origem='nativa' and nome_aceito_ffb is not null group by 1,2""").df()
o["fora"]=[b not in d.get(s,"").split("|") for b,s in zip(o.bioma,o.sp)]
o["semdom"]=o.sp.isin(sem)|~o.sp.isin(d)
x=o[o.fora]
print(x.groupby("bioma").agg(fora=("sp","size"),sem_dominio_ffb=("semdom","sum"),so_borda=("nint",lambda s:(s==0).sum()),um_evento=("n",lambda s:(s==1).sum())))
y=x[~x.semdom&(x.nint>0)];print("listadas p/ outro domínio e presentes no interior",y.groupby("bioma").size().to_dict(),"c/ >=3 eventos interior",y[y.nint>=3].groupby("bioma").size().to_dict())
