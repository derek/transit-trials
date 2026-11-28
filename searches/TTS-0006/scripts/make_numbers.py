"""Recompute every headline number in REPORT.md from data files; writes numbers.md."""
import pandas as pd, numpy as np, json, glob, os
from detect import detect
L=[]; T=json.load(open('threshold.json'))
M=pd.read_csv('meta_real.csv'); G=pd.read_csv('gated2_real.csv')
L.append(f"- Stars: {len(M)}; unmeasured {M.error.notna().sum()} ({', '.join(map(str,M[M.error.notna()].tic))}) — meta_real.csv")
L.append(f"- Star-sectors searched: {int(M.n_sec.sum())}; median sectors {M.n_sec.median():.0f}; median eclipse-mask fraction {M.mask_frac.median():.1%} — meta_real.csv")
L.append(f"- Real dips examined: {len(G)}; pass E1-E6 {int((G.pre_ses=='pass').sum())}; pass E1-E9b {int(G.gated.sum())} — gated2_real.csv")
R=detect('real'); L.append(f"- Stars above cutoff: {', '.join(map(str,R[R.detected].tic))} — stars_real.csv + threshold.json")
N=detect('inverted'); L.append(f"- Null stars above cutoff: {int(N.detected.sum())} — stars_inverted.csv")
L.append(f"- Null max single SES {T['null_max']:.1f}; Gumbel 0.1% {T['gumbel_0p1pct_survey']:.1f}; multi cuts {T['multi_cut']}; heavy stars {T['heavy_null_stars']} — threshold.json")
t=R[R.tic==260128333].iloc[0]; L.append(f"- TOI-1338 b: s1 {t.s1:.1f}, S5 {t.s5:.1f} vs cut {t.cut5:.1f}, detected {bool(t.detected)} — stars_real.csv")
X=pd.read_csv('recovery_final.csv'); X['b']=pd.cut(X.dep*1e6,[300,1000,2000,3500,5000]); g=X.groupby('b',observed=True)
L.append(f"- Injections: {len(X)}; detected by depth bin {dict((str(k),round(v,3)) for k,v in g.rec.mean().items())}; gated {dict((str(k),round(v,3)) for k,v in g.gated.mean().items())} — recovery_final.csv")
vals=[]
for f in glob.glob('bins/real/*.parquet'):
    B=pd.read_parquet(f); w=(B.t>3062.5)&(B.t<3062.85); ref=(abs(B.t-3064)<1)
    if w.sum()<10 or ref.sum()<20: continue
    s=1.4826*np.median(abs(B.r[ref]-B.r[ref].median())); vals.append(-B.r[w].mean()/(s/np.sqrt(w.sum())))
v=np.array(vals); L.append(f"- BTJD 3062.5-3062.85: {int((v>3).sum())} of {len(v)} stars dip > 3 sigma ({int((v<-3).sum())} rise) — bins/real (local; regenerate with search.py real)")
open('numbers.md','w').write('# Numbers in REPORT.md, recomputed from raw output\n\n'+'\n'.join(L)+'\n'); print('\n'.join(L))
