# Make every gate go red once on purpose, and check that empty/NaN inputs fail.
import copy,numpy as np,gatelib
good=dict(P=6.2,depth=0.0015,snr=14.,odd=0.0015,odd_e=1e-4,even=0.0015,even_e=1e-4,sec05=0.,sec05_e=1e-4,
          oot_chi2=1.,rotP=3.3,rotPow=0.01,max_ev_frac=0.05,season_snr=[5.,6.],ntr=40,dur_h=1.8)
st=dict(rad=0.42,mass=0.42)
f,_=gatelib.evaluate(good,st,[],[]); assert f=='PASS',f
cases={'G0b not TOI/CTOI/known planet':('known',[12.4]),'G0b not SPOC TCE':('tce',[3.1]),
 'G1 depth>0':dict(depth=-1e-4),'G1 SNR>7':dict(snr=5.),'G1 odd-even<3sig':dict(odd=0.002),
 'G1 secondary<3sig':dict(sec05=5e-4),'G1 OOT chi2<3':dict(oot_chi2=5.),'G1 not rotation':dict(rotP=12.4,rotPow=0.2),
 'G1 no single event>30%':dict(max_ev_frac=0.5),'G1 >=2 seasons, each SNR>2':dict(season_snr=[8.,1.]),
 'G2 >=3 transits':dict(ntr=2),'G3 Rp<8 Re':dict(depth=0.05,odd=0.05,even=0.05),'G4 duration ratio 0.25-2':dict(dur_h=6.)}
for g,mod in cases.items():
    V=copy.deepcopy(good); kn=[];tc=[]
    if isinstance(mod,tuple): (kn if mod[0]=='known' else tc).extend(mod[1])
    else: V.update(mod)
    f,_=gatelib.evaluate(V,st,tc,kn); assert f==g,(g,f); print('red OK:',g)
# fail-closed checks
for k,v in [('season_snr',[]),('season_snr',[9.]),('oot_chi2',np.nan),('snr',None),('dur_h',np.nan)]:
    V=copy.deepcopy(good); V[k]=v; f,_=gatelib.evaluate(V,st,[],[]); assert f!='PASS',(k,v); print('fail-closed OK:',k,v,'->',f)
V=copy.deepcopy(good); f,_=gatelib.evaluate(V,dict(rad=np.nan,mass=np.nan),[],[]); assert f!='PASS'; print('fail-closed OK: missing stellar radius ->',f)
print('ALL GATE TESTS PASSED')
