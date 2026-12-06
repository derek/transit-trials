"""B28a: for each of 5 Gaia transit-candidate stars: light curve (SPOC 2-min, else QLP), DIPLO periodic.search real and
upside-down, plus one planted fake (2000 ppm, 2.5 h, P=3.3 d, t0 mid-data) as a does-the-test-see-it check.
Search 0.4-15 d (Gaia's periods 0.95-4.4 d and their x2 / x3 / halves). mask_above = frozen periodic_gates_v8 cuts."""
import json, sys, numpy as np, pandas as pd
from multiprocessing import Pool
import gates
from transit import data, periodic, inject
from transit.outcome import jsonable
sys.path.insert(0, '.'); sys.path.insert(0, 'scripts')
import tic_vizier; tic_vizier.patch()   # MAST catalogue service down 6 Dec: TIC 8.2 from VizieR
CAL = gates.load('periodic_gates', 8); MASK = dict(CAL['gates'][0]['cut_by']['cuts'])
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
    if d is not None and len(d.get('time', [])) > 0: return data.from_bundle(to_spoc(d)), 'qlp'
    # TTS-0207: no SPOC or QLP file (QLP 404s: star beyond its brightness limit) -> own TESScut photometry (s01b_tesscut.py)
    import os
    p = f'data/tesscut_lc/{int(tic)}.npz'
    if not os.path.exists(p): raise data.Unavailable('no SPOC, QLP or TESScut light curve')
    z = np.load(p); f = z['flux']; med = np.nanmedian(f)
    class B(dict): meta = {}
    nan = np.full(len(f), np.nan); err = np.full(len(f), np.nanstd(np.diff(f[np.isfinite(f)])) / np.sqrt(2))
    b = B(time=z['time'], sector=z['sector'], pdcsap_flux=f, pdcsap_flux_err=err, quality=z['quality'], sap_bkg=z['bkg'],
          mom_centr1=z['cx'], mom_centr2=z['cy'])
    return data.from_bundle(b), 'tesscut'
def job(tic):
    out = []
    try:
        L, src = load(tic); st = data.star(tic, gaia=False)
        good = data.good(L); tt = L['t'][good]; t0 = float(np.median(tt))
        Lf = inject.periodic(L, 3.3, t0, 2.5, 0.002)
        for mode, LL, inv in (('real', L, False), ('inverted', L, True), ('fake', Lf, False)):
            r = periodic.search(LL, st, invert=inv, pmin=0.4, pmax=15.0, mask_above=MASK)
            r.update(tic=int(tic), mode=mode, source=src, n_good=int(good.sum()), span=float(tt.max()-tt.min())); out.append(r)
    except Exception as e:
        out = [dict(tic=int(tic), mode='error', error=f'{type(e).__name__}: {e}'[:300])]
    return out
if __name__ == '__main__':
    tics = pd.read_csv('data/sample.csv').tic.astype(int).tolist()
    if len(sys.argv) > 1: tics = [int(x) for x in sys.argv[1:]]   # TTS-0207: re-run only the TESScut stars, appending
    with open('data/search.jsonl', 'a' if len(sys.argv) > 1 else 'w') as fh, Pool(4) as p:
        for rs in p.imap_unordered(job, tics):
            for r in rs: fh.write(json.dumps(jsonable(r)) + '\n')
            fh.flush(); print(rs[0]['tic'], [r.get('mode') for r in rs], rs[0].get('error',''), flush=True)
