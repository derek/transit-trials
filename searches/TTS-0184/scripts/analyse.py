import pandas as pd, numpy as np, re, json
from math import sqrt
m=set(pd.read_csv('sample286.csv').query('measured').tic); U=pd.read_csv('stars.csv'); U=U[(U.grp=='control')|U.tic.isin(m)]; V=pd.read_csv('vsx_all.csv'); G=pd.read_csv('gaia_all.csv')
S=pd.concat([pd.read_csv('sample286.csv').set_index('tic').Tmag, pd.read_csv('control.csv').set_index('ctl_tic').Tmag])
PUL=('DSCT','GDOR','SXPHE','BCEP','SPB','CEP','RRAB','RRC','RRD','ACV','ROT','BY','RS','SR','LPV','ZZ','DCEP','PULS')
ECL=('EA','EB','EW','E')
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((ra1-ra2)*np.cos(np.radians(dec1)),dec1-dec2)
def vtype(t):
    t=str(t); toks=[x for x in re.split(r'[|/+:()\s]+',t) if x]
    return toks
rows=[]
for r in U.itertuples():
    v=V[sep(V.ra,V.dec,r.ra,r.dec)<=10]
    types=[x for t in v.variability_type for x in vtype(t)]
    vsx_pr=any(x in PUL or x.startswith(('DSCT','GDOR','ROT','RS','BY')) for x in types)
    vsx_ecl=any(x in ECL for x in types)
    vsx_any=len(v)>0
    g=G[sep(G.ra,G.dec,r.ra,r.dec)<=6].copy()
    gcls=''; gflag=''
    if len(g):

        k=g.sort_values('g').iloc[0]; gcls=str(k.cls) if pd.notna(k.cls) else ''; gflag=str(k.vflag)
    gp=any(x in ('DSCT','GDOR','SXPHE','ROT','SOLAR_LIKE','RS','BCEP','SPB','CEP','RR','LPV','MSOSC') or x.startswith('SOLAR') for x in re.split(r'[|]',gcls) if x)
    gecl=('ECL' in gcls)
    rows.append(dict(tic=r.tic,grp=r.grp,vsx=';'.join(sorted(set(str(x) for x in v.variability_type))),vsx_pr=vsx_pr,vsx_ecl=vsx_ecl,vsx_any=vsx_any,gaia_cls=gcls,gaia_flag=gflag,gaia_pr=gp,gaia_ecl=gecl,gaia_found=len(g)>0))
R=pd.DataFrame(rows); R['listed_pr']=R.vsx_pr|R.gaia_pr; R['listed_ecl']=R.vsx_ecl|R.gaia_ecl
R['listed_any']=R.vsx_any|(R.gaia_cls!='')
R.to_csv('classes.csv',index=False)
def wil(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/2/n)/d; h=z*sqrt(p*(1-p)/n+z*z/4/n/n)/d; return 100*p,100*(c-h),100*(c+h)
out={}
for g,d in R.groupby('grp'):
    n=len(d); out[g]={'n':n,'gaia_found':int(d.gaia_found.sum())}
    for c in ['listed_pr','vsx_pr','gaia_pr','listed_ecl','listed_any']:
        k=int(d[c].sum()); out[g][c]=[k,n]+[round(x,1) for x in wil(k,n)]
print(json.dumps(out,indent=1)); json.dump(out,open('numbers.json','w'),indent=1)
print(R[R.grp=='sample'].gaia_cls.value_counts().head(12)); print(R[R.grp=='control'].gaia_cls.value_counts().head(12))
