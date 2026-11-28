import json,pandas as pd,numpy as np
R=[json.loads(l) for l in open('res_M10_inv.jsonl')]
toi=pd.read_csv('toi.csv'); ct=pd.read_csv('ctoi.csv'); ps=pd.read_csv('ps.csv')
ps['tic']=ps.tic_id.str.replace('TIC ','').astype(float)
known={}
for tic,P,src in list(zip(toi['TIC ID'],toi['Period (days)'],'TOI '+toi.TOI.astype(str)))+list(zip(ct['TIC ID'],ct['Period (days)'],'CTOI '+ct.CTOI.astype(str)))+list(zip(ps.tic,ps.pl_orbper,ps.pl_name)):
    known.setdefault(int(tic) if tic==tic else -1,[]).append((P,src))
rows=[]
for r in R:
    if 'peaks' not in r: continue
    for k,p in enumerate(r['peaks']):
        ss=np.array([s[0] for s in p['seasons']])
        frac=ss.max()/ss.sum() if ss.sum()>0 else 1
        nstrong=(ss>0.15*ss.sum()).sum()
        kn=''
        for P,src in known.get(r['tic'],[]):
            if P==P and P>0 and min(abs(p['P']/P*m-1) for m in [1,2,.5,3,1/3])<0.003: kn=src
        rows.append(dict(tic=r['tic'],rank=k,P=p['P'],sde=p['sde'],dchi=p['dchi'],nseas=len(ss),maxfrac=frac,nstrong=nstrong,
                         dep=np.median([s[3] for s in p['seasons']]),sd=r['sd'],known=kn,host_known=r['tic'] in known))
d=pd.DataFrame(rows); d.to_csv('peaks_all10_inv.csv',index=False)
c=d[(d.sde>9)&(d.nstrong>=2)&(d.maxfrac<0.8)]
print(len(d.tic.unique()),len(c),c.tic.nunique(),(c.known!='').sum())
g=d.groupby('tic')
ref=g.dchi.apply(lambda x: np.median(np.sort(x.values)[:3]))
d['contrast']=d.dchi/d.tic.map(ref)
c=d[(d.sde>9)&(d.nstrong>=2)&(d.maxfrac<0.8)&(d['rank']==0)]
for th in [1.5,2,3]: print(th,(c.contrast>th).sum(),((c.contrast>th)&(c.known=='')).sum())
cc=c[(c.contrast>1.5)&(c.known=='')].sort_values('contrast',ascending=False)
cc.to_csv('shortlist10_inv.csv',index=False)
print(cc[['tic','P','sde','dchi','contrast','nstrong','maxfrac','dep','sd']].head(40).to_string())
k=d[(d.known!='')&(d['rank']==0)]; print(k[['tic','P','sde','contrast','known']].to_string())
