import numpy as np, warnings; warnings.filterwarnings('ignore')
import importlib.util,sys
from scipy.optimize import curve_fit
src=open('oos.py').read().split('for key in T:')[0]; exec(src)
P=6.620050; t0=2203.9768
for sec_group,secs in [('2019',[7]),('2021',[33,34]),('2025',[87,88]),('2026',[108,109,110])]:
    phs={0:[],1:[]}
    for sec in secs:
        try: t,f=lc('A',sec)
        except: continue
        for k in range(int((t.min()-t0)/P)-1,int((t.max()-t0)/P)+2):
            for j,off in ((0,0.0),(1,0.5246)):
                tc=t0+(k+off)*P; w=np.abs(t-tc)<0.25
                if w.sum()<20: continue
                try:
                    p,cv=curve_fit(g,t[w],f[w],p0=[0.02,tc,0.05,1,0])
                    if p[0]>0.003 and np.sqrt(cv[1,1])<0.005 and 0.01<p[2]<0.15: phs[j].append(((p[1]-t0)/P)%1 if j else ((p[1]-t0)/P+0.5)%1-0.5)
                except: pass
    if phs[1] and phs[0]:
        d=np.array(phs[1]).mean()-np.array(phs[0]).mean()
        print(sec_group,f"secondary-primary phase sep = {d:.5f} ± {np.std(phs[1])/np.sqrt(len(phs[1])):.5f}  (n={len(phs[0])},{len(phs[1])}) -> {d*P*1440:.1f} min")
