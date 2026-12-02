"""Information-only: DIPLO 0.2.0 deep tests + TRICERATOPS at NASA's published TOI-1434.01 ephemeris.
The project tier comes from the automatic run (results.json); this run cannot change it."""
import json, sys, datetime, numpy as np, yaml
import transit.data as data, transit.periodic as periodic, transit.vet as vet, transit.pipeline as pipeline
from transit.paths import cal_path
tic=138588540
P=29.871852972519793; T0=2458703.408327-2457000; D=4.696053457029553/24
L=data.load(tic); st=data.star(tic)
t,f,sd,_=periodic.prep(L, star=st)
S=vet.stats(t,f,sd,P,T0,D)
base=json.load(open('searches/TTS-0138/diplo/results.json'))['signals'][0]['vet']
V=dict(base); V.update({k:(float(v) if isinstance(v,(int,float,np.floating,np.integer)) else v) for k,v in S.items()} if isinstance(S,dict) else {})
V.update(P=P,t0=T0,dur_h=D*24)
print('stats', json.dumps({k:V[k] for k in V if not isinstance(V[k],(list,dict))}, default=float)[:2000], flush=True)
dcal=yaml.safe_load(open(cal_path('deep_tests_v8.yaml')))
deep,det=pipeline.deep_periodic(tic,V,dcal,run_triceratops=True,L=L,st=st,progress=lambda n,c: print('done',n,flush=True))
def clean(o):
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(x) for x in o]
    if isinstance(o,(np.floating,)): return float(o)
    if isinstance(o,(np.integer,)): return int(o)
    if isinstance(o,np.ndarray): return clean(o.tolist())
    if isinstance(o,(str,int,float,bool)) or o is None: return o
    return str(o)
out=dict(note=__doc__, ephemeris=dict(P=P,t0_btjd=T0,dur_h=D*24,source='ExoFOP TOI list, TOI-1434.01'), V=clean(V),
         checks=[clean(c.__dict__ if hasattr(c,'__dict__') else c._asdict() if hasattr(c,'_asdict') else c) for c in deep],
         details=clean(det), finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
json.dump(out,open('searches/TTS-0138/data/deep_at_toi_ephemeris.json','w'),indent=1)
print('WROTE', flush=True)
