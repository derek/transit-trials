"""Step 3: periodic (FFA, P 0.05-5 d) + single-event search of every hot subdwarf, real and upside-down (null).
Adapted from the white-dwarf run (searches/white-dwarfs-2026-11-26/scripts/s03_search.py): same per-sector prep
(PDCSAP, QUALITY==0, 6-h running median, upward-only 4-sigma clip, 8-sigma cap), semi-coherent S/N^2 sum,
SDE = (Q - running median)/running MAD, top 5 peaks, dip/bump power of the other orientation, single events
with boxes 4-128 min. Usage: SAMPLE=sample.csv python3 s03_search.py TAG tics.txt
Full-frame version (TESScut slice 2): light curves from s02_tesscut.py (3x3-pixel photometry on TESScut cutouts, sectors 27+ only); each sector is searched at its own cadence
(10 min or 200 s); single-dip boxes 20-160 min; fake transits are exposure-averaged per cadence."""
import sys, json, os, time, numpy as np, pandas as pd
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc, wdsearch as ws, ffa_sd as ffa
from multiprocessing import Pool
LCDIR = os.environ.get('LCDIR', 'results/lc')
SECS = {int(r.tic): [int(x) for x in r.sectors.split(',')] for r in pd.read_csv(os.environ.get('SAMPLE', './sample.csv')).itertuples()}
GRID = np.exp(np.arange(np.log(ffa.PMIN), np.log(ffa.PMAX), 2.0 / 1440 / 54.0))   # dlnP = 2 min / (2 x 27 d)
SES_DUR = [20, 40, 80, 160]

def run_star(tic, inj=None, kinds=(('real', False), ('flip', True))):
    """inj = (P, t0, dur_days, depth): multiply a box transit into PDCSAP before anything else"""
    # TESScut version: light curve made by s02_tesscut.py (3x3-pixel aperture, background subtracted)
    fn = os.path.join(LCDIR, f'{tic}.npz')
    if not os.path.exists(fn):
        return tic, None, None, dict(tic=tic, err='no tesscut light curve')
    z_ = np.load(fn)
    t, q, sec = z_['time'], z_['quality'], z_['sector']
    f = np.asarray(z_['flux'], np.float64).copy()
    # sectors where the background-subtracted flux is not positive cannot be normalised: drop them
    class _D(dict): pass
    d = _D(); d.sectors = sorted(int(s_) for s_ in np.unique(sec) if np.nanmedian(f[sec == s_]) > 0)
    if not d.sectors:
        return tic, None, None, dict(tic=tic, err='no sectors')
    if inj is not None:
        P_, t0_, D_, dep_ = inj
        # exposure-averaged box: fraction of each cadence's exposure that falls inside the transit
        cadv = np.zeros(len(t))
        for s_ in np.unique(sec):
            mm = sec == s_; cadv[mm] = np.nanmedian(np.diff(t[mm])) if mm.sum() > 2 else 2 / 1440
        ph_ = ((t - t0_) / P_ + 0.5) % 1 - 0.5; x_ = ph_ * P_
        ov = np.clip(np.minimum(x_ + cadv / 2, D_ / 2) - np.maximum(x_ - cadv / 2, -D_ / 2), 0, None) / cadv
        f = f * (1 - dep_ * ov)
    out = {}; spec = {}
    for kind, flip in kinds:
        Q = np.zeros(len(GRID)); ns = 0; persec = []; Wbest = np.zeros(len(GRID)); Sbest = np.zeros(len(GRID))
        ev = []; noise = []
        for s in d.sectors:
            m = sec == s
            r = ws.prep_sector(t[m], f[m], q[m], flip=flip)
            if r is None: continue
            tt, yy, w, sig = r; noise.append(sig)
            cad = float(np.median(np.diff(tt)))
            cad = 10 / 1440 if cad > 6 / 1440 else 200 / 86400     # 10-min (S27-55) or 200-s (S56+) sectors
            z, mk = ffa.uniform(tt, yy, sig, cad)
            P, W, S = ffa.search(z, cad=cad)
            if len(P) < 100: continue                 # too little data in this sector
            Si = np.interp(GRID, P, S); Wi = np.interp(GRID, P, W)
            Q += Si**2; ns += 1
            better = Si > Sbest; Sbest[better] = Si[better]; Wbest[better] = Wi[better]
            persec.append((s, Si))
            for D in SES_DUR:
                dep, res, npt = ws.ses_sector(tt, yy, w, float(D))
                need = 0.7 * D / (cad * 1440)
                ok = npt >= max(need, 1)
                if ok.sum() < 100: continue
                rr = res[ok]; sc = 1.4826 * np.median(np.abs(rr - np.median(rr)))
                z2 = (res - np.median(rr)) / sc
                z2[~ok] = 0
                for i in np.where(z2 > 6)[0]:
                    ev.append((s, D, tt[i] + D / 2880.0, dep[i], z2[i], res[i], npt[i]))
        if ns == 0:
            out[kind] = None; continue
        # detection statistic: Q relative to a running median / MAD in log-period (window 4001 grid pts ~ 11%)
        from scipy.ndimage import median_filter
        med = median_filter(Q, size=4001, mode='nearest')
        mad = 1.4826 * median_filter(np.abs(Q - med), size=4001, mode='nearest')
        sde = (Q - med) / np.maximum(mad, 1e-9)
        peaks = []; work = sde.copy()
        work[(GRID < ffa.PMIN * 1.06) | (GRID > ffa.PMAX * 0.94)] = -np.inf     # grid ends: running median/MAD not defined
        for _ in range(5):
            i = int(np.argmax(work)); P0 = GRID[i]
            per = {int(s): round(float(Si[i]), 2) for s, Si in persec}
            peaks.append(dict(tic=tic, kind=kind, rank=len(peaks), P=P0, sde=sde[i], Q=Q[i], nsec=ns,
                              width_min=Wbest[i], smax=Sbest[i], persec=json.dumps(per)))
            work[np.abs(GRID / P0 - 1) < 0.005] = -np.inf
        # events: dedupe within 0.05 d keep highest
        evd = []
        for e in sorted(ev, key=lambda e: -e[4]):
            if all(abs(e[2] - x[2]) > 0.05 for x in evd): evd.append(e)
            if len(evd) >= 10: break
        spec[kind] = (Q, sde)
        out[kind] = (peaks, [dict(tic=tic, kind=kind, sector=e[0], dur_min=e[1], tmid=e[2], depth=e[3], ses=e[4],
                                  ses_raw=e[5], npt=e[6]) for e in evd], dict(nsec=ns, noise=float(np.median(noise))))
    # dip/bump check: the other orientation's statistic at each peak's period
    if 'real' in spec and 'flip' in spec:
        for k, o in (('real', 'flip'), ('flip', 'real')):
            if out.get(k):
                for p in out[k][0]:
                    i = int(np.argmin(np.abs(GRID - p['P'])))
                    p['Q_other'] = spec[o][0][i]; p['sde_other'] = spec[o][1][i]
    star = dict(tic=tic, nsec=out['real'][2]['nsec'] if out.get('real') else 0,
                noise=out['real'][2]['noise'] if out.get('real') else np.nan)
    pk = sum([out[k][0] for k in out if out[k]], []); evs = sum([out[k][1] for k in out if out[k]], [])
    return tic, pk, evs, star

if __name__ == '__main__':
    tag = sys.argv[1]; tics = [int(x) for x in open(sys.argv[2]).read().split()]
    os.makedirs('results', exist_ok=True)
    P_, E_, S_ = [], [], []; t0 = time.time()
    with Pool(int(os.environ.get('NPROC', 3))) as pool:
        for n, (tic, pk, ev, st) in enumerate(pool.imap_unordered(run_star, tics, chunksize=4)):
            S_.append(st)
            if pk: P_ += pk
            if ev: E_ += ev
            if n % 200 == 0: print(n, round(time.time() - t0), flush=True)
    pd.DataFrame(P_).to_csv(f'results/{tag}_peaks.csv', index=False)
    pd.DataFrame(E_).to_csv(f'results/{tag}_events.csv', index=False)
    pd.DataFrame(S_).to_csv(f'results/{tag}_stars.csv', index=False)
    print('done', len(S_), time.time() - t0)
