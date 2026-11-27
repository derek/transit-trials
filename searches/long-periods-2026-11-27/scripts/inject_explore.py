"""Injection-recovery at long periods. usage: inj.py out.json n seed [pmin pmax]"""
import sys, json, csv, time, os, numpy as np
sys.path.insert(0, '/home/user/transit-trial/tools')
from multiprocessing import Pool
NULL500='/home/user/transit-trial/searches/toolkit-validation-2026-11-26/data/null500.csv'

def job(a):
    tic, P, t0, dur_h, depth, rp = a
    from transit import data, periodic, inject, vet, pipeline
    import scorecard
    cal = scorecard.current_periodic_cal()
    try:
        L = data.load(tic); st = data.star(tic)
        if depth > 0:
            L = inject.periodic(L, P, t0, dur_h, depth)
        g = data.good(L); tt = L['t'][g]
        n = np.round((tt - t0) / P); ntr = len(np.unique(n[np.abs(tt - t0 - n * P) < dur_h / 48]))
        t1=time.time()
        prepped = periodic.prep(L, star=st)
        res = periodic.search(L, st, prepped=prepped)
        ts=time.time()-t1
        out=[]
        sig = [dict(vet=vet.measure(L, st, pk, prepped=prepped)) for pk in res['peaks']]
        for d, pk in zip(sig, res['peaks']):
            d['ok'], d['res'] = scorecard.quality_pass(d['vet'], st, cal)
            d['pk']=pk
        pipeline.mark_duplicates(sig, prepped[0])
        hits=[]
        for d in sig:
            if abs(d['vet']['P']/P-1) < 0.003:
                fails=[g_ for g_, o, _, _ in d['res'].outcomes if o != 'pass' and g_ not in scorecard.KNOWN_GATES]
                hits.append(dict(sde=d['pk']['sde'], mode=d['pk']['mode'], ok=bool(d['ok']), fails=fails))
        # best SDE near P in any mode, even if not in peaks: recompute spectra cheaply? skip
        return dict(tic=tic, P=P, rp=rp, depth=depth, dur_h=dur_h, ntr=int(ntr), base=float(tt[-1]-tt[0]),
                    pmax=res['pmax'], hits=hits, t_search=ts, top=[(round(p['P'],3), round(p['sde'],1), p['mode']) for p in res['peaks'][:4]])
    except Exception as e:
        return dict(tic=tic, P=P, error=repr(e)[:200])

if __name__ == '__main__':
    if sys.argv[1] == 'tois':
        R=list(csv.DictReader(open('/tmp/claude-0/lp/long_tois_all.csv')))
        jobs=[(int(r['tic']), float(r['period']), float(r['t0']), float(r['dur_h']), 0.0, 0.0) for r in R if int(r['ntr_spoc_ffi'])>=3]
        jobs.append((177308364, 82.7899763, 1396.537731, 5.8476, 0.0, 0.0))
        with Pool(4) as p:
            res=p.map(job, jobs, chunksize=1)
        json.dump(res, open(sys.argv[2],'w'), indent=1); sys.exit()
    out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    pmin, pmax = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (20., 200.)
    tics=[int(r['tic']) for r in csv.DictReader(open(NULL500))]
    rng=np.random.default_rng(seed)
    from transit import data
    jobs=[]
    i=0
    while len(jobs)<n:
        tic=tics[(seed*37+i)%len(tics)]; i+=1
        try:
            st=data.star(tic); L=data.load(tic)
        except Exception: continue
        P=float(np.exp(rng.uniform(np.log(pmin),np.log(pmax))))
        rp=float(rng.uniform(2.0,6.0))
        R=st['rad']; M=st.get('mass') or R
        rho=M/R**3
        b=rng.uniform(0,0.8)
        dur_h=13*(P/365.25)**(1/3)*rho**(-1/3)*np.sqrt(1-b*b)
        depth=(rp*6371e3/(R*6.957e8))**2
        g=data.good(L); tt=L['t'][g]
        t0=float(tt[0]+rng.uniform(0,P))
        jobs.append((tic,P,t0,float(dur_h),float(depth),rp))
    with Pool(4) as p:
        res=p.map(job, jobs, chunksize=1)
    json.dump(res, open(out,'w'), indent=1)
