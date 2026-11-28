"""Injection recovery and TOI-1338 b check under the two candidate cutoff rules."""
import pandas as pd, numpy as np, json
import search as S
T=json.load(open(f'{S.ROOT}/threshold.json'))
N=pd.read_csv(f'{S.ROOT}/gated_inverted.csv'); okn=N[N.pre_ses=='pass']
own=okn.groupby('tic').ses.max()
def star_cut(tic): return max(T['gumbel_0p1pct_survey'], own.get(tic, 0.0))
I=pd.read_csv(f'{S.ROOT}/inj_table.csv'); G=pd.read_csv(f'{S.ROOT}/gated_injected.csv')
rows=[]
for i in I.itertuples():
    e=G[(G.tic==i.tic)&(abs(G.tc-i.tc)<max(i.dur,0.25))]
    found=len(e)>0
    ok=e[e.pre_ses=='pass']
    best=ok.ses.max() if len(ok) else np.nan
    rows.append(dict(tic=i.tic,tc=i.tc,dep=i.dep,dur=i.dur,found=found,gated=len(ok)>0,ses=best,
        rec_global=bool(best>T['cut']) if len(ok) else False, rec_star=bool(best>star_cut(i.tic)) if len(ok) else False))
R=pd.DataFrame(rows); R.to_csv(f'{S.ROOT}/recovery.csv',index=False)
R['dbin']=pd.cut(R.dep*1e6,[300,600,1000,2000,3500,5000])
print(R.groupby('dbin')[['found','gated','rec_star','rec_global']].mean().round(2).assign(n=R.groupby('dbin').size()))
print('first-failed gates of found-but-not-gated fakes:')
F=G.merge(R[R.found&~R.gated][['tic','tc']],on='tic')
