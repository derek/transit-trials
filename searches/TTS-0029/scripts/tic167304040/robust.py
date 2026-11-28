import sys, json, numpy as np
from ltte import *
D,T,y,e=data()
xb=np.array(json.load(open('ltte_fit.json'))['best'])
mode=sys.argv[1]
if mode=='jack':
    isA=(D.src=='asas3').values; rows=[]
    k=~isA; x,c,o=fitbest(T[k],y[k],e[k]); rows.append(dict(drop='all_asas',P2_yr=x[0]/365.25,A=x[2],e=x[3],chi2=c,grid=[(a/365.25,b) for a,b,_ in o])); print(rows[-1],flush=True)
    for i in np.where(isA)[0]:
        k=np.ones(len(T),bool); k[i]=False; x,c,_=fitbest(T[k],y[k],e[k]); rows.append(dict(drop=float(T[i]),P2_yr=x[0]/365.25,A=x[2],e=x[3],chi2=c)); print(rows[-1],flush=True)
    json.dump(rows,open('jack.json','w'),indent=1)
if mode=='inj':
    rng=np.random.default_rng(int(sys.argv[2])); rows=[]; m=model(xb,T)
    for it in range(int(sys.argv[3])):
        yy=m+rng.normal(0,e); x,c,_=fitbest(T,yy,e); rows.append(dict(P2_yr=x[0]/365.25,A=x[2],e=x[3],chi2=c)); print(rows[-1],flush=True)
    json.dump(rows,open(f'inj_{sys.argv[2]}.json','w'),indent=1)
