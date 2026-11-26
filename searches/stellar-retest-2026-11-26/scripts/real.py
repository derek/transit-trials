import sys, numpy as np, pandas as pd, pickle
sys.path.insert(0,'scripts'); from etv2 import *; from config import CFG
tic=int(sys.argv[1]); c=CFG[tic]
t,f,e,s,CR=load(tic)
dfs=[]; tpls=[]; ephs=[]
for off,half in c['ecl']:
    r=measure_rc(t,f,e,s,c['P'],c['t0']+off*c['P'],half)
    df,cc,tp=r; dfs.append(df.assign(off=off)); tpls.append(tp); ephs.append(cc)
    print(f"ecl off={off}: N={df.good.sum()}/{len(df)} P={cc[1]:.7f} rms={df.oc[df.good].std()*1440:.2f} min  med err={df.eT.median()*1440:.2f} min  depth range {df.dep.quantile(.05):.2f}-{df.dep.quantile(.95):.2f}")
st,B=stats(dfs)
print({k:(round(v,3) if isinstance(v,float) else v) for k,v in st.items()})
a12=st['A']/1440*C_AU_DAY; print('a12 sin i = %.3f AU, f(m3)= %.4f Msun'%(a12, a12**3/(st['P2']/365.25)**2))
pickle.dump(dict(dfs=dfs,tpls=tpls,ephs=ephs,stats=st,B=B,CR=CR,nsec=len(np.unique(s)),span=np.ptp(t)),open(f'out/real_{tic}.pkl','wb'))
