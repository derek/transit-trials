import numpy as np, json, sys
from multiprocessing import Pool
from transit import periodic, data, inject
TIC=71670626
CUT=12.5   # highest upside-down peak on this star (the frozen cutoff is 12.0)
def one(i):
    rng=np.random.default_rng(1000+i)
    L=data.load(TIC); st=data.star(TIC, gaia=False)
    kw,info=inject.physical_draw(rng, 1.29, 0.63, pmin=1, pmax=50, rp_re=(1.0,8.0), bmax=0.9)
    t0=inject.random_good_time(L,rng)
    L2=inject.transit(L,t0=t0,**kw)
    r=periodic.search(L2, st)
    best=None
    for p in r['peaks']:
        for n,m in ((1,1),(2,1),(1,2)):
            if abs(p['P']*m/(kw['P']*n)-1)<0.01:
                if best is None or p['sde']>best['sde']: best=p
    return dict(i=i,P=kw['P'],rp_re=info['rp_re'],depth_ppm=info['depth']*1e6,dur_h=info['dur_h'],b=kw['b'],sde=None if best is None else best['sde'],found=bool(best and best['sde']>CUT))
if __name__=='__main__':
    with Pool(4) as p: res=p.map(one, range(24))
    json.dump(res, open('/mnt/project-files/blind-test/star-TYC-7188-1606-1/stage2/injections.json','w'))
    for r in res: print(r)
