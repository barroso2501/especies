# Confere o CSV de degradação (argumento 1) contra a tabela de áreas da Coleção 11 (argumento 2).
# Testa contagens, vazios, negativos, área nativa por fisionomia, ordem entre métricas e o resíduo semfrag.
import sys
import pandas as pd
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',200)
d=pd.read_csv(sys.argv[1]);a=pd.read_csv(sys.argv[2])
print(d.groupby('ano').size(),a.groupby('ano').size(),d.hex_id.nunique(),d.duplicated(['hex_id','ano']).sum())
print(d.isna().sum()[lambda x:x>0], (d.select_dtypes('number')<0).sum().sum())
G={'F':[3,5,6,49],'S':[4,7],'C':[11,12,50,77,84],'R':[29,32]}
m=d.merge(a,on=['hex_id','ano'],suffixes=('','_a'));print('comuns',len(m),(m.bioma!=m.bioma_a).sum(),abs(m.frac_br-m.frac_br_a).max())
for g,c in G.items():
  x=m['nat_'+g]-m[['c%d'%i for i in c]].sum(axis=1);print(g,'dif max ha',x.abs().max(),'rel',(x.abs()/m['nat_'+g].where(m['nat_'+g]>0)).max())
e=1e-3
for g in 'FSCR':
  n=d['nat_'+g]
  ch={'50<=100':d['frag50_'+g]<=d['frag100_'+g]+e,'100+1000+sem<=nat':d['frag100_'+g]+d['frag1000m_'+g]+d['semfrag_'+g]<=n+e}
  if g!='R':
    ch.update({'b30<=150':d['borda30_'+g]<=d['borda150_'+g]+e,'150<=300':d['borda150_'+g]<=d['borda300_'+g]+e,'300<=n':d['borda300_'+g]<=n+e,'f<=n':d['fogo1_'+g]<=n+e,'f<=soma':d['fogo1_'+g]<=d['fogosoma_'+g]+e,'sec<=n':~(d['sec_'+g]>n+e)})
    w=d.pivot(index='hex_id',columns='ano',values='fogosoma_'+g); print(g,'semfogo',d['semfogo_'+g].max())
    print((d['sec_'+g].groupby(d.ano).agg(['count','sum'])).T.to_string())
  print(g,{k:int((~v).sum()) for k,v in ch.items()})
  print(g,'semfrag tot',d['semfrag_'+g].sum(),'nat',n.sum(),'max rel',(d['semfrag_'+g]/n.where(n>50)).max())
d['nat']=d[['nat_'+g for g in 'FSCR']].sum(axis=1);d['sf']=d[['semfrag_'+g for g in 'FSCR']].sum(axis=1)
d['b30']=d[['borda30_'+g for g in 'FSC']].sum(axis=1);d['f50']=d[['frag50_'+g for g in 'FSCR']].sum(axis=1)
d['sf%']=d.sf/d.nat*100;d['sf/b30%']=d.sf/d.b30*100
print(d[['hex_id','bioma','frac_br','ano','nat','sf','sf%','b30','sf/b30%','f50','semfrag_F','semfrag_S','semfrag_C','semfrag_R']].round(3).to_string())
print(d[['sf','b30','f50','nat']].corr(method='spearman'))
p=pd.DataFrame({'h':d.hex_id,'b':d.bioma,'ano':d.ano})
for g in 'FSC':
  n=d['nat_'+g].where(d['nat_'+g]>50)
  p['nat'+g]=d['nat_'+g]
  for k in ['frag100','borda150','fogo1','sec']:p[k+g]=(d[k+'_'+g]/n*100).round(1)
  p['fm'+g]=(d['fogosoma_'+g]/n).round(2)
print(p.round(0 if 0 else 1).to_string())
