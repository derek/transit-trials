"""B23 step 3: is the dip at Gaia's DR4 orbit period real or chance? For each lead: box search on the cleaned TESS light
curve at Gaia's period (+-3 sigma of Gaia's error; and at half the period for 'two alike eclipses'), compared with
the same search at 300 decoy periods (10-30 d, not near simple ratios of Gaia's period), on the right-way-up and
the upside-down light curve alike. Also depth at phase 0.5 and odd/even at the best fixed-period fit."""
import json, numpy as np, pandas as pd
from multiprocessing import Pool
from astropy.timeseries import BoxLeastSquares
from transit import data, periodic
import numpy as np
def to_spoc(d):
    class B(dict): meta = {}
    # QLP renamed its corrected flux (KSPSAP_FLUX -> DET_FLUX) in later sectors; take whichever is finite per cadence
    nan = np.full(len(d['time']), np.nan)
    ks, kse = d.get('kspsap_flux', nan), d.get('kspsap_flux_err', nan)
    dt, dte = d.get('det_flux', nan), d.get('det_flux_err', nan)
    use = np.isfinite(ks)
    b = B(time=d['time'], sector=d['sector'], pdcsap_flux=np.where(use, ks, dt), pdcsap_flux_err=np.where(use, kse, dte),
          quality=d['quality'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y'])
    b.meta = getattr(d, 'meta', {}); return b

def load_qlp(tic, source='qlp', sectors=None):
    try:
        d = data.lc.lightcurve(int(tic), 'qlp', sectors=sectors)
    except data.lc.FetchError as e:
        raise data.Unavailable(f'archive error: {e}') from e
    if d is None or len(d.get('time', [])) == 0:
        raise data.Unavailable('no QLP light curve in the archive')
    return data.from_bundle(to_spoc(d))
_spoc_load = data.load
import json as _j
_SRC = {int(k): v for k, v in _j.load(open('source.json')).items()}
def _load(tic, *a, **k):
    return load_qlp(tic) if _SRC.get(int(tic)) == 'qlp' else _spoc_load(tic, *a, **k)
data.load = _load
S = pd.read_csv('stars.csv'); S = S[S.cls.str.startswith('uncat')]
DUR = np.array([0.04, 0.08, 0.15, 0.25, 0.4, 0.6])
def best(t, f, sd, P, dP, nP=9):
    Ps = np.linspace(P - dP, P + dP, nP); res = None
    bls = BoxLeastSquares(t, f, dy=np.full(len(t), sd))
    out = bls.power(Ps, DUR[DUR < P / 4], objective='snr')
    i = int(np.argmax(out.depth_snr)); return float(out.depth_snr[i]), float(Ps[i]), float(out.transit_time[i]), float(out.duration[i]), float(out.depth[i])
def job(tic):
    r = S[S.tic == tic].iloc[0]; rng = np.random.default_rng(int(tic) % 2**31)
    o = dict(tic=int(tic))
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        res = {}
        for inv in (False, True):
            t, f, sd, _ = periodic.prep(L, invert=inv, star=st)
            P = r.gaia_P / (2 if r.which == 'P/2' else 1); dP = max(3 * r.gaia_P_err, 0.002 * P) / (2 if r.which == 'P/2' else 1)
            snr, Pb, t0, d, dep = best(t, f, sd, P, dP)
            dec = []
            while len(dec) < 150:
                q = rng.uniform(10, 30) / (2 if r.which == 'P/2' else 1)
                ratio = q / P
                if min(abs(ratio * k - round(ratio * k)) for k in (1, 2, 3)) < 0.03 or any(abs(ratio - a / b) < 0.03 for a in (1, 2, 3) for b in (1, 2, 3)): continue
                dec.append(best(t, f, sd, q, dP * q / P)[0])
            dec = np.array(dec)
            res[inv] = dict(snr=snr, P=Pb, t0=t0, dur=d, depth=dep, p=float((np.sum(dec >= snr) + 1) / (len(dec) + 1)), dec_med=float(np.median(dec)), dec_p95=float(np.percentile(dec, 95)))
            if not inv:
                tt, ff = t, f
                ph = ((tt - t0) / Pb) % 1
                def dd(m): return (float(1 - ff[m].mean()), float(sd / np.sqrt(m.sum()))) if m.sum() > 3 else (None, None)
                intr = np.abs(((tt - t0) / Pb + 0.5) % 1 - 0.5) * Pb < d / 2
                ep = np.round((tt - t0) / Pb).astype(int)
                o['depth'], o['depth_e'] = dd(intr); o['sec05'], o['sec05_e'] = dd(np.abs(ph - 0.5) * Pb < d / 2)
                o['odd'], o['odd_e'] = dd(intr & (ep % 2 == 1)); o['even'], o['even_e'] = dd(intr & (ep % 2 == 0))
                ev = []
                for e in np.unique(ep[intr]):
                    m = intr & (ep == e)
                    if m.sum() >= 3: ev.append((int(e), round(float(1 - ff[m].mean()), 5), int(m.sum())))
                o['events'] = ev; o['sd'] = sd
        o['real'] = res[False]; o['null'] = res[True]
    except Exception as ex:
        o['error'] = f'{type(ex).__name__}: {ex}'[:200]
    return o
if __name__ == '__main__':
    with Pool(3) as p, open('out/step3.jsonl', 'w') as fh:
        for o in p.imap_unordered(job, S.tic.astype(int).tolist()):
            fh.write(json.dumps(o, default=float) + '\n'); fh.flush(); print(o['tic'], o.get('error', 'ok'), flush=True)
