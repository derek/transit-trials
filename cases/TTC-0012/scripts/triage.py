# Apply gates to every event with SES>=7 in the real (dip) and inverted (null) runs.
import json,sys,numpy as np,pandas as pd; sys.path.insert(0,'scripts'); import gatelib as G, ses
from collections import defaultdict
from scipy.stats import poisson
from multiprocessing import Pool
SES0=7.0
D=[json.loads(l) for l in open('events.jsonl')]
tg=pd.read_csv('targets.csv').set_index('ID')
toi=pd.read_csv('cat/toi.csv'); ctoi=pd.read_csv('cat/ctoi.csv')
hosts=set(toi['TIC ID'].astype(int))|set(ctoi['TIC ID'].astype(int))
import glob
tce=pd.concat([pd.read_csv(f,comment='#',usecols=lambda c:c in('ticid','tce_period','tce_time0bt','tce_duration')) for f in glob.glob('cat/tce/*.csv')])
tce=tce[tce.ticid.isin(tg.index)]; TCE=defaultdict(list)
for r in tce.itertuples(): TCE[int(r.ticid)].append((r.tce_period,r.tce_time0bt))
def tce_hit(tic,t):
    for P,t0 in TCE.get(tic,[]):
        if not P>0: continue
        n=np.round((t-t0)/P)
        if abs(t-(t0+n*P))<0.3: return True
    return False
# common mode: event times (either sign, SES>7) per sector-camera
T=defaultdict(list); nst=defaultdict(int)
for d in D:
    for s,c in d['cam'].items(): nst[(int(s),c)]+=1
    for k in ('dip','inv'):
        for e in d[k]:
            if e[3]>7: T[(e[4],d['cam'][str(e[4])])].append((e[0],d['tic']))
TA={k:(np.array([x[0] for x in v]),np.array([x[1] for x in v])) for k,v in T.items()}
def cm_p(tic,e,cam):
    k=(e[4],cam); 
    if k not in TA: return np.nan
    tt,ids=TA[k]; n=len(set(ids[(np.abs(tt-e[0])<0.2)&(ids!=tic)]))
    lam=len(tt)/27.*0.4
    return float(poisson.sf(n-1,lam)) if n>0 else 1.0
def one(d):
    tic=int(d['tic']); out=[]
    cand=[(k,e) for k in ('dip','inv') for e in d[k] if e[3]>=SES0]
    if not cand: return out
    L=ses.load(f'lc/{tic}.npz'); st=tg.loc[tic]
    for k,e in cand:
        sg=1 if k=='dip' else -1
        try: r=G.metrics(L,e[0],e[1],sg)
        except Exception as ex: r={'ok':False}
        p=cm_p(d['tic'],e,d['cam'].get(str(e[4])))
        known=dict(toi=tic in hosts,tce_epoch=tce_hit(tic,e[0]) if k=='dip' else False)
        fail,x=G.evaluate(r,e,dict(rad=st.rad,mass=st.mass),p,known)
        out.append(dict(tic=tic,run=k,t=e[0],dur_h=e[1],depth_ses=e[2],ses=e[3],sector=e[4],cm_p=p,fail=fail,
            **{a:r.get(a) for a in ['cov_in','cov_L','cov_R','edge_d','n_badflag','bkg_z','cen_z','asym_z','flare_n','dep_z','depth','var_ratio','tc','bump_max']},**x,
            toi=tic in hosts, ntce=len(TCE.get(tic,[]))))
    return out
if __name__=='__main__':
    with Pool(4) as p: R=[r for o in p.imap_unordered(one,D,chunksize=20) for r in o]
    R=pd.DataFrame(R); R.to_csv('triage_all.csv',index=False)
    for k in ('dip','inv'):
        x=R[R.run==k]; print(k,len(x)); print(x.fail.str[:3].value_counts().to_string())
