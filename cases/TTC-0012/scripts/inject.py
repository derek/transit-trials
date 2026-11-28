# Injection-recovery: put one fake limb-darkening-free trapezoid transit into real light curves at a random
# good time, then run the same search + gates. Measures what the pipeline can find, end to end.
import sys,json,numpy as np,pandas as pd; sys.path.insert(0,'scripts'); import ses, gatelib as G
sys.argv=[sys.argv[0]]; import triage as T
from multiprocessing import Pool
tg=T.tg; rng=np.random.default_rng(7)
fs=list(tg.index); pick=rng.choice(fs,600,replace=False)
def one(args):
    tic,seed=args; r=np.random.default_rng(seed)
    L=ses.load(f'lc/{tic}.npz'); g=np.where(L['q']==0)[0]
    tc=L['t'][r.choice(g)]; dur=r.uniform(3,12); dep=10**r.uniform(np.log10(5e-4),np.log10(1e-2))
    x=np.abs(L['t']-tc)/(dur/48); ing=0.15
    prof=np.clip((1-x)/ing*1.0+0,0,1) if False else np.clip((1-x)/(2*ing),0,1)
    L['f']=(L['f']*(1-dep*prof)).astype(np.float32)
    ev=ses.search(L,1,thr=5.0)
    hit=[e for e in ev if abs(e[0]-tc)<dur/48+0.1]
    if not hit: return dict(tic=tic,tc=tc,dur=dur,dep=dep,found=False,ses=np.nan,fail='not found')
    e=hit[0]; st=tg.loc[tic]
    m=G.metrics(L,e[0],e[1],1); p=T.cm_p(str(tic),e,{int(k):v for k,v in [(s,c) for s,c in zip(*np.unique(np.c_[L['s'],L['cam']],axis=0).T)]}[e[4]])
    fail,_=G.evaluate(m,e,dict(rad=st.rad,mass=st.mass),p,dict(toi=False,tce_epoch=False))
    return dict(tic=tic,tc=tc,dur=dur,dep=dep,found=True,ses=e[3],fail=fail,edge=m.get('edge_d'))
if __name__=='__main__':
    with Pool(4) as p: R=pd.DataFrame(p.map(one,[(int(t),i) for i,t in enumerate(pick)]))
    R.to_csv('inject.csv',index=False)
    R['ok']=(R.fail=='PASS')&(R.ses>=28)
    R['db']=pd.cut(R.dep,[5e-4,1e-3,2e-3,4e-3,1e-2])
    print(R.groupby('db').agg(n=('ok','size'),found=('found','mean'),pass_gates=('fail',lambda s:(s=='PASS').mean()),recovered_ses28=('ok','mean')).to_string())
    print(R[R.found].fail.str[:3].value_counts().to_string())
