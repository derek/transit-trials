"""TOI-7766.01: per-season detection in our own photometry, with errors from transit-free phases."""
import sys, os, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'/mnt/project-files/shared-data')
import apdepth as A, apcal
tic,eph,nb=apcal.targets('7766'); A.BIN_S=1800.0
seas={'2019':[9,10],'2021':[35,37],'2023':[62,63],'2025':[89,90]}
def per_season(e,r='1.0'):
    o=A.run(tic,e,[]); out={}
    for k,ss in seas.items():
        v=np.array([o['sectors'][s]['target'][r][:2] for s in ss if s in o['sectors'] and r in o['sectors'][s]['target']])
        w=1/v[:,1]**2; out[k]=float((v[:,0]*w).sum()/w.sum())
    return out
real=per_season(eph); nul=[per_season(apcal.shifted(eph,k)) for k in (0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9)]
res={k:dict(missing_light_r1=real[k],null_std=float(np.std([n[k] for n in nul])),snr=real[k]/float(np.std([n[k] for n in nul]))) for k in seas}
json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','seasons_384482338.json'),'w'),indent=1)
for k,v in res.items(): print(k,'%.2f +- %.2f e/s  S/N %.1f'%(v['missing_light_r1'],v['null_std'],v['snr']))
