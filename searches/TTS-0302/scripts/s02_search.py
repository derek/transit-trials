"""TTS-0302 (Q-0118): fresh DIPLO periodic search of 4 stars, real, upside-down and planted fakes (1-4 Earth radii, several periods).
Light curve SPOC, else QLP (second archive). Search 0.2-15 d. mask_above = cuts of periodic_gates_v12 (newest shipped).
  cd searches/TTS-0302 && python scripts/s02_search.py"""
import json, sys, numpy as np, pandas as pd
from multiprocessing import Pool
import gates
from transit import data, periodic, inject
from transit.outcome import jsonable
CAL = gates.load('periodic_gates', 12); MASK = dict(CAL['gates'][0]['cut_by']['cuts'])
def to_spoc(d):
    class B(dict): meta = {}
    nan = np.full(len(d['time']), np.nan)
    ks, kse = d.get('kspsap_flux', nan), d.get('kspsap_flux_err', nan); dt, dte = d.get('det_flux', nan), d.get('det_flux_err', nan)
    use = np.isfinite(ks)
    b = B(time=d['time'], sector=d['sector'], pdcsap_flux=np.where(use, ks, dt), pdcsap_flux_err=np.where(use, kse, dte),
          quality=d['quality'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y']); b.meta = getattr(d, 'meta', {}); return b
def load(tic):
    try: return data.load(tic), 'spoc'
    except data.Unavailable: pass
    d = data.lc.lightcurve(int(tic), 'qlp')
    if d is None or len(d.get('time', [])) == 0: raise data.Unavailable('no SPOC or QLP light curve')
    return data.from_bundle(to_spoc(d)), 'qlp'
FAKES = [(0.5, 1.0), (0.9, 1.5), (1.4, 2.0), (2.3, 3.0), (3.7, 4.0), (6.1, 2.5)]   # (period d, planet radius Earth) pairs; 1-4 Rearth
def job(tic):
    out = []
    try:
        L, src = load(tic); st = data.star(tic, gaia=False)
        good = data.good(L); tt = L['t'][good]; t0 = float(np.median(tt)); rs = float(st.get('radius') or st.get('rad') or 0.5)
        jobs = [('real', L, False, None), ('inverted', L, True, None)]
        for i, (P, rp) in enumerate(FAKES):
            depth = (rp * 0.009158 / rs) ** 2   # Rearth/Rsun
            dur = 13.0 * (P / 365.25) ** (1 / 3) * (rs) ** (1 / 3) * 1.0  # rough hours for central transit, solar density scaling
            jobs.append((f'fake{i}', inject.periodic(L, P, t0 + 0.37 * P, max(dur, 0.5), depth), False, dict(P=P, rp=rp, depth=depth)))
        for mode, LL, inv, meta in jobs:
            r = periodic.search(LL, st, invert=inv, pmin=0.2, pmax=15.0, mask_above=MASK)
            r.update(tic=int(tic), mode=mode, source=src, n_good=int(good.sum()), span=float(tt.max() - tt.min()), rstar=rs, fake=meta); out.append(r)
    except Exception as e:
        out = [dict(tic=int(tic), mode='error', error=f'{type(e).__name__}: {e}'[:300])]
    return out
if __name__ == '__main__':
    tics = pd.read_csv('data/sample.csv').tic.astype(int).tolist()
    with open('data/search.jsonl', 'w') as fh, Pool(4) as p:
        for rs in p.imap_unordered(job, tics):
            for r in rs: fh.write(json.dumps(jsonable(r)) + '\n')
            fh.flush(); print(rs[0]['tic'], [r.get('mode') for r in rs], rs[0].get('error', ''), flush=True)
