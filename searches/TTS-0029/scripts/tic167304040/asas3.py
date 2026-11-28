exec(open('asas2.py').read().split('# seasons')[0])
o=np.argsort(T); T=T[o]; F=F[o]; rows=[]
edges=[-5200,-4500,-4000,-3600,-3200,-2800,-2500,-2200,-1800]
for lo,hi in zip(edges[:-1],edges[1:]):
    k=(T>=lo)&(T<hi)
    if k.sum()<40: print(lo,hi,'few',k.sum()); continue
    Tm,Fm=T[k],F[k]; dt,c,a=fit(Tm,Fm); e=boot(Tm,Fm,150)
    rows.append(dict(src='asas3',T=float(Tm.mean()),n=int(k.sum()),oc_min=dt*1440,e_min=e*1440,depth_scale=a)); print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv('asas_bins.csv',index=False)
