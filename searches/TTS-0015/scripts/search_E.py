"""Run the exocomet search over a target list. Usage: search_E.py targets.csv out.jsonl sign [inject.csv]
sign=+1 real, -1 upside-down null. With inject.csv (tic,sector,t0,ti,te,depth) the comet profile is
multiplied into PDCSAP and SAP fluxes before anything else (injection-recovery)."""
import sys, json, time, os, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); sys.path.insert(0, '/home/user/work/exo')
import lccache as lc, exolib as X
from multiprocessing import Pool
SIGN = int(sys.argv[3]); THR = 5.0; KEEP = 6; MET_SES = 6.5
INJ = pd.read_csv(sys.argv[4]) if len(sys.argv) > 4 else None

def inject(L, rows):
    L = dict(L); f = L['pdcsap_flux'].astype(float).copy(); fs = L['sap_flux'].astype(float).copy()
    for r in rows.itertuples():
        dt = L['time'] - r.t0
        prof = np.where(dt < 0, 0, np.where(dt < r.ti, dt / r.ti, np.exp(-(dt - r.ti) / r.te)))
        f *= 1 - r.depth * prof; fs *= 1 - r.depth * prof
    L['pdcsap_flux'] = f; L['sap_flux'] = fs
    return L

def one(tic):
    try:
        LC = lc.lightcurve(int(tic), os.environ.get('LCSRC', 'tess-spoc'))
    except Exception as e:
        return {'tic': int(tic), 'err': repr(e)[:200]}
    if 'time' not in LC or len(LC['time']) == 0:
        return {'tic': int(tic), 'err': 'no TESS-SPOC data'}
    L = {k: np.asarray(LC[k]) for k in ('time', 'quality', 'pdcsap_flux', 'sap_flux', 'sap_bkg', 'mom_centr1', 'mom_centr2', 'sector')}
    if INJ is not None:
        L = inject(L, INJ[INJ.tic == tic])
    meta = LC.meta['per_sector']
    evs = []; secs = []
    for s, tb, y, sig, fr in X.prepare(L, SIGN):
        cam = meta.get(s, {}).get('CAMERA'); crowd = meta.get(s, {}).get('CROWDSAP') or 1.0
        secs.append({'s': s, 'sig': float(sig), 'npul': len(fr), 'cam': cam, 'ccd': meta.get(s, {}).get('CCD'), 'tspan': float(tb[-1] - tb[0])})
        for e in X.search_series(tb, y, THR)[:KEEP]:
            t0, ti, te, amp, ses = e
            d = {'tic': int(tic), 's': s, 'cam': cam, 't0': float(t0), 'ti': ti, 'te': te, 'amp': float(amp), 'ses': float(ses), 'sig': float(sig)}
            if ses >= MET_SES:
                d.update(X.event_metrics(L, s, tb, y, sig, t0, ti, te, amp, SIGN, crowd))
            evs.append(d)
    return {'tic': int(tic), 'err': None, 'secs': secs, 'ev': evs}

if __name__ == '__main__':
    tics = [int(x) for x in pd.read_csv(sys.argv[1]).ID]
    if INJ is not None:
        tics = sorted(set(INJ.tic))
    out = open(sys.argv[2], 'w'); t = time.time()
    with Pool(int(__import__('os').environ.get('NPROC', 3))) as p:
        for i, r in enumerate(p.imap_unordered(one, tics, chunksize=4)):
            out.write(json.dumps(r, default=float) + '\n')
            if i % 500 == 0: print(i, time.time() - t, flush=True)
    out.close()
