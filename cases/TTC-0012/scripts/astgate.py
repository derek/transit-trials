# Gate A1 (both runs, SES>=12 events that passed the C/K/P gates): no known asteroid V<=19 near the star at
# event mid-time. SkyBoT VOTable QUERY_STATUS must be OK (C57 3', or geocentric 20' fallback); else UNMEASURED.
import sys,time,pandas as pd; sys.path.insert(0,'scripts'); from skybot import asteroids
t=pd.read_csv('targets.csv').set_index('ID'); R=pd.read_csv('triage_all.csv'); P=R[(R.fail=='PASS')&(R.ses>=12)].copy()
A1=[];MODE=[];AST=[]
for r in P.itertuples():
    s=t.loc[r.tic]
    for k in range(3):
        mode,a=asteroids(s.ra,s.dec,r.tc)
        if mode!='UNMEASURED': break
        time.sleep(5)
    MODE.append(mode); A1.append('UNMEASURED' if a is None else ('FAIL' if a else 'PASS'))
    AST.append(';'.join(f'{x[0]} V{x[1]} {x[2]:.0f}"' for x in (a or [])))
P['A1']=A1; P['ast_mode']=MODE; P['ast']=AST; P.to_csv('triage_A1.csv',index=False)
for k in ('dip','inv'):
    x=P[P.run==k]; print(k, x.A1.value_counts().to_dict(), x.ast_mode.value_counts().to_dict(), 'max SES not FAIL:', x[x.A1!='FAIL'].ses.max())
print(P[P.A1!='FAIL'].sort_values('ses',ascending=False)[['run','tic','tc','ses','A1','ast_mode']].head(12).to_string())
