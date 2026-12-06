"""H-0172: do upside-down matches at Gaia's period line up in phase with the real dips?
Rule written before running (ledger H-0172): per star with both a real and an upside-down match, phase gap =
((t0_inv - t0_real)/P_real) mod 1, folded to -0.5..0.5; 'agree' = |gap| <= 0.05. Random phases agree with p = 0.10.
HELD UP if agreeing stars > chance with binomial counts stated (95% range quoted)."""
import pandas as pd, numpy as np, sys
from math import comb, sqrt
rows=[]
for s in ['TTS-0169','TTS-0170','TTS-0172']:
    m=pd.read_csv(f'searches/{s}/data/matches.csv'); m['slice']=s
    rows.append(m)
m=pd.concat(rows)
out=[]
for (s,tic),g in m.groupby(['slice','tic']):
    ri=g[g.invert==True]; rr=g[g.invert==False]
    if len(ri)==0: continue
    if len(rr)==0:
        out.append(dict(slice=s,tic=tic,status='upside-down match only (no real match; untestable)')); continue
    r=rr.sort_values('sde',ascending=False).iloc[0]; i=ri.sort_values('sde',ascending=False).iloc[0]
    P=r.P
    gap=((i.t0-r.t0)/P+0.5)%1-0.5
    # all-pairs version (any real row vs any inverted row) is reported in the log only
    out.append(dict(slice=s,tic=tic,status='testable',P_real=P,P_inv=i.P,which_real=r['which'],which_inv=i['which'],
                    sde_real=r.sde,sde_inv=i.sde,gap=gap,agree=abs(gap)<=0.05))
o=pd.DataFrame(out); o.to_csv('searches/TTS-0197/data/phase_gaps.csv',index=False)
t=o[o.status=='testable']
n=len(t); k=int(t.agree.astype(int).sum())
print(o.to_string())
print('inverted-match stars',len(o),'testable',n,'agree',k)
if n:
    pge=sum(comb(n,j)*0.1**j*0.9**(n-j) for j in range(k,n+1))
    ph=k/n; z=1.96; c=(ph+z*z/(2*n))/(1+z*z/n); h=z*sqrt(ph*(1-ph)/n+z*z/(4*n*n))/(1+z*z/n)
    print('binomial P(>=%d of %d | p=0.10) = %.4f; expected by chance %.2f'%(k,n,pge,0.1*n))
    print('Wilson 95%% range %.0f-%.0f%%'%(100*(c-h),100*(c+h)))

    # extra, reported not decisive: tighter windows and a shuffled-pairing control (inverted t0 of another star)
    for w in (0.02,0.05,0.10):
        print('window +-%.2f: %d of %d agree (chance %.1f)'%(w,int((t.gap.abs()<=w).sum()),n,2*w*n))
    m2=m.copy(); best=m2.sort_values('sde',ascending=False).groupby(['slice','tic','invert']).head(1)
    R=best[best.invert==False].set_index(['slice','tic']); I=best[best.invert==True].set_index(['slice','tic'])
    keys=[(a,b) for a,b in t[['slice','tic']].itertuples(index=False)]
    ag=tot=0
    for a in keys:
        for b in keys:
            if a==b: continue
            gp=((I.loc[b].t0-R.loc[a].t0)/R.loc[a].P+0.5)%1-0.5
            tot+=1; ag+= abs(gp)<=0.05
    print('shuffled pairings (inverted t0 of a different star): %d of %d agree (%.1f%%)'%(ag,tot,100*ag/tot))
    pd.set_option('display.width',200)
