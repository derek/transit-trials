"""Per star: TESS light curve (TESS-SPOC full-frame through the shared cache; QLP when there is none) -> DIPLO single-dip
search (transit.single, unchanged: 2-15 h boxes, SES > 5), right way up (dips) and upside down (bumps = the null), identical
steps. Also records which days have good data, so the next step can ask whether a predicted crossing was observed.
   NUMBA_NUM_THREADS=1 python s03_search.py K N   -> run/search_K.jsonl   (run in the work folder)"""
import sys, os, json
import numpy as np, pandas as pd
from transit import data, single
from transit.outcome import jsonable


def to_spoc(d):          # QLP reader, from TTS-0174 scripts/srch_qlp.py
    class B(dict): meta = {}
    nan = np.full(len(d['time']), np.nan)
    ks, kse = d.get('kspsap_flux', nan), d.get('kspsap_flux_err', nan)
    dt, dte = d.get('det_flux', nan), d.get('det_flux_err', nan)
    use = np.isfinite(ks)
    b = B(time=d['time'], sector=d['sector'], pdcsap_flux=np.where(use, ks, dt), pdcsap_flux_err=np.where(use, kse, dte),
          quality=d['quality'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y'])
    b.meta = getattr(d, 'meta', {}); return b


def load_any(tic):
    try:
        return data.load(tic), 'tess-spoc'
    except data.Unavailable:
        pass
    try:
        d = data.lc.lightcurve(int(tic), 'qlp')
    except data.lc.FetchError as e:
        raise data.Unavailable(f'archive error: {e}') from e
    if d is None or len(d.get('time', [])) == 0:
        raise data.Unavailable('no TESS-SPOC or QLP light curve in the archive')
    return data.from_bundle(to_spoc(d)), 'qlp'


def days(L):
    g = data.good(L); return sorted(set(np.floor(L['t'][g] * 2).astype(int).tolist()))   # half-day bins with good data


if __name__ == '__main__':
    k, n = int(sys.argv[1]), int(sys.argv[2])
    S = pd.read_parquet('sample_tic.parquet').iloc[k::n]
    import glob
    os.makedirs('run', exist_ok=True); out = f'run/search_{n}_{k}.jsonl'
    done = set()
    for f in glob.glob('run/search_*.jsonl'):
        for l in open(f):
            try: done.add(json.loads(l)['tic'])
            except Exception: pass                      # a line cut off when a run was stopped
    with open(out, 'a') as fh:
        for tic in S.tic.astype(int):
            if tic in done: continue
            rec = dict(tic=tic)
            try:
                L, src = load_any(tic); g = data.good(L)
                rec.update(source=src, sectors=sorted(int(s) for s in np.unique(L['s'][g])), n_good=int(g.sum()), halfdays=days(L),
                           cams={int(s): int(L['cam'][L['s'] == s][0]) for s in np.unique(L['s'][g])},
                           dip=single.search(L, 1, thr=5.0), inv=single.search(L, -1, thr=5.0))
            except data.Unavailable as e:
                rec['unmeasured'] = str(e)
            except Exception as e:
                rec['error'] = f'{type(e).__name__}: {e}'[:300]
            fh.write(json.dumps(jsonable(rec)) + '\n'); fh.flush()
    print('done', k, flush=True)
