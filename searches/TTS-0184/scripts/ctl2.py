import pandas as pd, numpy as np
from astroquery.mast import Catalogs
R='/home/user/transit-trials/searches/TTS-0166/data/'
s=pd.read_csv('sample286.csv'); s=s[s.measured]
excl=set(pd.to_numeric(pd.read_csv(R+'tic_by_gaia_id_parts.csv.gz',dtype=str).ID,errors='coerce').dropna().astype(int))
pool=[]
edges=np.round(np.arange(4.9,9.75,0.35),2)
for a,b in zip(edges[:-1],edges[1:]):
    r=Catalogs.query_criteria(catalog='TIC',Tmag=[a,b],Teff=[3900,11800],logg=[3.8,4.7],objType='STAR').to_pandas()
    print(a,b,len(r),flush=True); pool.append(r[['ID','GAIA','Tmag','Teff','rad','mass','logg','contratio','ra','dec']])
P=pd.concat(pool).drop_duplicates('ID'); P=P[~P.ID.astype(int).isin(excl)&P.Teff.notna()&P.GAIA.notna()]
P.to_csv('pool.csv',index=False); print(len(P))
rng=np.random.default_rng(166); used=set(); out=[]
for r in s.sample(frac=1,random_state=1).itertuples():
    c=P[(abs(P.Tmag-r.Tmag)<0.25)&(abs(P.Teff-r.Teff)<400)&~P.ID.isin(used)]
    if len(c)==0: c=P[(abs(P.Tmag-r.Tmag)<0.5)&(abs(P.Teff-r.Teff)<800)&~P.ID.isin(used)]
    if len(c)==0: print('no match',r.tic); continue
    k=c.iloc[rng.integers(len(c))]; used.add(k.ID); out.append(dict(ctl_tic=int(k.ID),matched_to=r.tic,Tmag=k.Tmag,Teff=k.Teff,logg=k.logg,ra=k.ra,dec=k.dec))
C=pd.DataFrame(out); C.to_csv('control.csv',index=False); print(len(C), C.Tmag.mean(), s.Tmag.mean(), C.Teff.mean(), s.Teff.mean())
