# Predicted transit times (UTC and BJD_TDB) for ground-based follow-up, with 1-sigma timing uncertainty.
import numpy as np, json
from astropy.time import Time
ch=np.load('../data/tfit_chain.npy'); t0=ch[:,0]+2457000; P=ch[:,1]
out=[]
for n in range(1,400):
    tc=t0+n*P; m=np.median(tc)
    if m< Time('2026-12-01').jd: continue
    if m> Time('2027-03-31').jd: break
    out.append(dict(n=n,bjd=float(m),sigma_min=float(np.std(tc)*1440),utc=Time(m,format='jd').iso[:16]))
for o in out: print(o)
json.dump(out,open('../data/next_transits.json','w'),indent=1)
