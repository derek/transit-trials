import pandas as pd, numpy as np, json
rng=np.random.default_rng(5)
m=pd.read_csv('twobody_match.csv'); s=pd.read_csv('sample.csv')
inner=m.rel.str.startswith('inner')
lp=m[(~inner)&(m.period>100)]  # long-period non-inner Gaia orbit rows
fit=m[m.P2.notna()]
fitted=pd.read_csv('twobody_match.csv').P2.notna().sum()
import glob
P2={}
for f in glob.glob('/home/user/transit-trials/searches/TTS-00*/data/fits/*.json'):
    j=json.load(open(f))
    if j.get('P2_covered'): P2[int(j['tic'])]=j['P2']
print('fitted stars with covered P2:',len(P2))
# real: fitted stars with >=1 long-period non-inner Gaia row, and match
lpt=lp.groupby('tic').period.apply(list).to_dict()
real_has=sum(1 for t in P2 if t in lpt); real_match=sum(1 for t in P2 if t in lpt and any(abs(p/P2[t]-1)<0.05 for p in lpt[t]))
print('fitted with a long-period Gaia orbit:',real_has,' matching within 25%:',real_match)
# null: shuffle P2 among the fitted stars (shuffle the timing periods; upside-down analogue), 5000 draws
tics=[t for t in P2 if t in lpt]; vals=np.array([P2[t] for t in tics]); cnt=[]
for _ in range(5000):
    pv=rng.permutation(vals); cnt.append(sum(any(abs(p/v-1)<0.05 for p in lpt[t]) for t,v in zip(tics,pv)))
cnt=np.array(cnt); print('shuffled timing periods: mean matches',cnt.mean(),'95th pct',np.percentile(cnt,95),'max',cnt.max(),' P(>=real)=',(cnt>=real_match).mean())
# also all-timed rate of long-period Gaia orbit
n=len(s); print('timed pairs',n,'with matched DR4 id',s.shape[0]); print('stars with long-period Gaia orbit',lp.tic.nunique())
from scipy.stats import beta
def wil(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); a=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-a)/d,(c+a)/d
print('Wilson 95% for match/with-orbit',real_match,real_has,wil(real_match,real_has))
