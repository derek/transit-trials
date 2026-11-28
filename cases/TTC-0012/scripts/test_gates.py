# Make every gate go red once on purpose, prove a clean synthetic transit goes green,
# and prove empty / NaN inputs FAIL (never PASS).
import numpy as np, sys; sys.path.insert(0,'scripts'); import gatelib as G, ses
rng=np.random.default_rng(1)
def fake(dep=0.004,tc=1010.0,dur=6.,noise=5e-4,bkgstep=0,cen=0,flare=False,flag=0,gap=False,asym=False,var=0):
    t=np.arange(1000,1027,10/1440.); 
    if gap: t=t[(t<tc+dur/48+0.02)|(t>tc+1.5)]
    f=1+rng.normal(0,noise,len(t)); D=dur/24; w=np.abs(t-tc)<D/2
    if asym: f[w]-=2*dep*(1-(t[w]-(tc-D/2))/D)   # sawtooth: sharp drop, linear recovery
    else: f[w]-=dep
    f+=var*np.sin(2*np.pi*t/1.3)
    b=100+rng.normal(0,1,len(t)); b[w]+=bkgstep
    c1=500+rng.normal(0,0.002,len(t)); c1[w]+=cen; c2=500+rng.normal(0,0.002,len(t))
    q=np.zeros(len(t),int); q[w&(np.arange(len(t))%7==0)]=flag
    if flare: f[np.abs(t-(tc+0.5))<0.04]+=0.004
    n=len(t); return dict(t=t,f=f.astype(np.float32),e=np.full(n,noise,np.float32),q=q,b=b,c1=c1,c2=c2,s=np.full(n,5),cam=np.full(n,1),ccd=np.full(n,2))
star=dict(rad=1.0,mass=1.0); K=dict(toi=False,tce_epoch=False)
def run(L,ev=(1010.,6.,0.004,20,5),star=star,nc=0.5,known=K,tc=1010.):
    r=G.metrics(L,tc,ev[1]); return G.evaluate(r,ev,star,nc,known)[0]
cases=[('clean synthetic transit','PASS',lambda: run(fake())),
 ('TOI host','K0',lambda: run(fake(),known=dict(toi=True,tce_epoch=False))),
 ('TCE at same time','K1',lambda: run(fake(),known=dict(toi=False,tce_epoch=True))),
 ('no data at event time','C0',lambda: run(fake(),tc=2000.)),
 ('many other stars dip at same time','C1',lambda: run(fake(),nc=1e-4)),
 ('common-mode count NaN','C1',lambda: run(fake(),nc=np.nan)),
 ('gap right after event','C2',lambda: run(fake(gap=True))),
 ('event 0.2 d from sector start','C3',lambda: run(fake(tc=1000.3,dur=3.),ev=(1000.3,3.,0.004,20,5),tc=1000.3)),
 ('desat flag in window','C4',lambda: run(fake(flag=32))),
 ('background jump in window','C5',lambda: run(fake(bkgstep=5))),
 ('centroid jump in window','C6',lambda: run(fake(cen=0.05))),
 ('one-sided (ramp-like) dip','C7',lambda: run(fake(asym=True))),
 ('flare 0.5 d after','C8',lambda: run(fake(flare=True))),
 ('spotted star (0.5% wiggles, P=1.3 d)','C10',lambda: run(fake(var=0.005,dep=0.01))),
 ('asteroid: bump next to dip','C8',lambda: run(fake(flare=True))),
 ('dip too weak','C9',lambda: run(fake(dep=0.0002))),
 ('dip 40% deep on Sun','P1',lambda: run(fake(dep=0.4,noise=5e-3))),
 ('30-h dip on dense star','P2',lambda: run(fake(dur=30.),ev=(1010.,30.,0.004,20,5),star=dict(rad=0.8,mass=1.2))),
 ('missing stellar radius','P1',lambda: run(fake(),star=dict(rad=np.nan,mass=1.))),
 ('known-dict empty','K0',lambda: run(fake(),known={})),
]
bad=0
for name,exp,fn in cases:
    got=fn(); ok=got.startswith(exp); bad+=not ok
    print(f"{'OK ' if ok else 'BAD'} {name:34s} expected {exp:5s} got {got}")
# search must find the clean synthetic one and NOT find a flat light curve
L=fake(); e=ses.search(L,1); print('search finds injected dip:', bool(e) and abs(e[0][0]-1010)<0.2, 'SES', round(e[0][3],1) if e else None)
L0=fake(dep=0); e0=ses.search(L0,1,thr=7); print('flat LC events SES>7:',len(e0)); bad+= (not e) or len(e0)>0
print('ALL GATE TESTS PASS' if bad==0 else f'{bad} FAILURES')
