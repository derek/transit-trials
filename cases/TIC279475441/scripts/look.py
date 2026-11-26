# Quick look: binned fold, box depth vs trial duration, odd/even, secondary, per-season depth.
import numpy as np, sys
P=2.6812207710; T0=2460931.895775-2457000
for src in ['qlp','tess-spoc']:
    z=np.load(f'lc_{src}.npz'); t,f,s,c=z['t'],z['f'],z['sector'],z['cad']
    # bin everything to 30 min so cadences are comparable
    x=(((t-T0)/P+0.5)%1-0.5)*P; n=np.round((t-T0)/P).astype(int)
    print('==',src)
    sd30=[]
    for dur_h in [0.75,1.0,1.5,2.0,3.0,4.0]:
        d=dur_h/24; ins=np.abs(x)<d/2; out=(np.abs(x)>0.2)&(np.abs(x)<0.6)
        dep=np.median(f[out])-np.mean(f[ins]); e=np.std(f[out])/np.sqrt(ins.sum())
        print(' box %.2fh depth %5.0f +- %3.0f ppm  snr %.1f'%(dur_h,dep*1e6,e*1e6,dep/e))
    ins=np.abs(x)<0.5/24; out=(np.abs(x)>0.2)&(np.abs(x)<0.6)
    base=np.median(f[out]); e1=np.std(f[out])
    for name,m in [('odd',n%2==1),('even',n%2==0)]:
        k=ins&m; print(' %s depth %.0f +- %.0f'%(name,(base-f[k].mean())*1e6,e1/np.sqrt(k.sum())*1e6))
    xs=(((t-T0)/P)%1-0.5)*P  # phase 0.5 centred
    for dur_h in [1,2,3]:
        k=np.abs(xs)<dur_h/48; print(' secondary(phase .5) %dh depth %.0f +- %.0f'%(dur_h,(base-f[k].mean())*1e6,e1/np.sqrt(k.sum())*1e6))
    # by year group
    for lo,hi in [(1,13),(27,39),(61,69),(87,99)]:
        k=(s>=lo)&(s<=hi)
        if k.sum()==0: continue
        kk=k&ins; oo=k&out
        print(' sectors %d-%d depth(1h box) %.0f +- %.0f'%(lo,hi,(np.median(f[oo])-f[kk].mean())*1e6,np.std(f[oo])/np.sqrt(kk.sum())*1e6))
    # binned profile 10 min
    b=np.round(x/(10/1440)).astype(int); 
    print(' profile (min, ppm):',' '.join('%d:%.0f'%(bb*10,(base-f[b==bb].mean())*1e6) for bb in range(-12,13)))
