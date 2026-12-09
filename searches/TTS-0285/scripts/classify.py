import sys, json, numpy as np
sys.path.insert(0,'../../tools')
import hunt_kit as hk
from astropy.timeseries import LombScargle
import pandas as pd
s=pd.read_csv('data/sample.csv'); out=[]
for tic,P0 in zip(s.tic,s.period):
    try:
        L,src=hk.load(int(tic),tesscut_dir='data/tesscut_lc')
    except Exception as e:
        out.append(dict(tic=int(tic),status='unmeasured',why=str(e)[:80])); continue
    t=np.asarray(L['t'],float); f=np.asarray(L['f'],float); sec=np.asarray(L['s']); q=np.asarray(L['q'])
    m=np.isfinite(t)&np.isfinite(f)&(q==0); t,f,sec=t[m],f[m],sec[m]
    for u in np.unique(sec): f[sec==u]/=np.nanmedian(f[sec==u])
    f=f-1+1
    def run(f):
        fr=np.linspace(1/2.0,1/0.03,60000); p=LombScargle(t,f).power(fr); i=p.argmax(); return 1/fr[i],p[i],fr,p
    P,pw,fr,p=run(f)
    # null: time-reversed
    Pn,pwn,_,_=run(f[::-1])
    ph=(t%P)/P
    # fit harmonics at P and 2P
    def amp(PP,k=1):
        A=np.c_[np.ones_like(t),np.sin(2*np.pi*k*t/PP),np.cos(2*np.pi*k*t/PP)]
        c=np.linalg.lstsq(A,f,rcond=None)[0]; return np.hypot(c[1],c[2])
    a1,a2,ah=amp(P),amp(2*P),amp(P,2)
    # sector split
    secamps=[round(1000*np.hypot(*np.linalg.lstsq(np.c_[np.ones((sec==u).sum()),np.sin(2*np.pi*t[sec==u]/P),np.cos(2*np.pi*t[sec==u]/P)],f[sec==u],rcond=None)[0][1:]),2) for u in np.unique(sec)]
    out.append(dict(tic=int(tic),status='measured',src=src,n=len(t),P_input=P0,P_found=round(P,5),power=round(float(pw),3),null_power=round(float(pwn),3),amp_ppt=round(1000*a1,2),amp_2P_ppt=round(1000*a2,2),amp_harm2_ppt=round(1000*ah,2),rms_ppt=round(1000*np.std(f),2),sector_amps_ppt=str(secamps),span_d=round(t.max()-t.min(),1)))
    print(out[-1],flush=True)
pd.DataFrame(out).to_csv('data/classify.csv',index=False)
