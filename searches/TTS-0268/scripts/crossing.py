"""TTS-0268: does a triple-star system's outer star dim the light when it crosses the inner pair?
Lead rule (written before any result): a predicted crossing window is a 'dip' only if its deepest 12-hour running-mean
dip D is bigger than the biggest D found in 300 random windows of the same star in the UPSIDE-DOWN residuals
(brightenings), and D > 0.0005 (0.05%). Windows with under 60% coverage are unmeasured, never a pass.
Stars where fewer than 3/4 of planted 0.5-day fakes of 0.3% depth come back are 'too noisy to tell' (unmeasured)."""
import sys, json, glob
import numpy as np
from scipy.optimize import brentq
from transit import data
import os
DETREND = os.environ.get('DETREND') == '1'
OUT = 'searches/TTS-0268/data/' + ('v2' if DETREND else 'v1')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(268)
FITS = 'searches/TTS-0074/data/fits'
GOOD = [164557531,76989773,366972961,387107961,434437489,164784457,353650675,418292424,427240420,470124714,396486931,
        270204401,27843942,137503140,143022688,338465029,51955546,312230566,376067182,305386053]

def kep_time(f, P, e, tp):
    E = 2*np.arctan2(np.sqrt(1-e)*np.sin(f/2), np.sqrt(1+e)*np.cos(f/2))
    M = E - e*np.sin(E)
    return tp + (M/(2*np.pi))*P

def conjunctions(fit, t0, t1):
    P, e, tp, w = fit['P2'], fit['e'], fit['tp'], fit['w']
    out = []
    for name, f in (('A', -w), ('B', np.pi - w)):
        tc = kep_time(f, P, e, tp)
        k0 = int(np.floor((t0 - 10 - tc)/P)); k1 = int(np.ceil((t1 + 10 - tc)/P))
        out += [(name, tc + k*P) for k in range(k0, k1+1) if t0-10 <= tc + k*P <= t1+10]
    return out

def residuals(t, f, sec, Pin, T0, nb=120):
    ph = ((t - T0)/Pin) % 1.0
    ib = np.minimum((ph*nb).astype(int), nb-1)
    res = np.full(len(t), np.nan)
    for s in np.unique(sec):
        m = sec == s
        med = np.nanmedian(f[m]); fm = f[m]/med
        tm = np.full(nb, np.nan)
        for b in range(nb):
            x = fm[ib[m] == b]
            if len(x) >= 5: tm[b] = np.median(x)
        res[m] = fm/tm[ib[m]] - 1
    if DETREND:
        from scipy.ndimage import median_filter
        out = res.copy()
        for s in np.unique(sec):
            m = np.where(sec == s)[0]; tt = t[m]
            e = np.arange(tt[0], tt[-1]+0.1, 0.1); k = np.clip(np.searchsorted(e, tt)-1, 0, len(e)-2)
            bm = np.array([np.nanmedian(res[m][k == j]) if np.any(k == j) else np.nan for j in range(len(e)-1)])
            idx = np.arange(len(bm)); ok = np.isfinite(bm)
            if ok.sum() < 5: continue
            bm = np.interp(idx, idx[ok], bm[ok]); sm = median_filter(bm, size=31, mode='nearest')  # 3.1-day running median
            out[m] = res[m] - sm[k]
        res = out
    return res

def window_stat(t, r, tc, W, cad, step=0.125, half=0.25):
    """deepest and highest 12-h running mean of residual r inside |t-tc|<=W; coverage fraction"""
    lo, hi = np.searchsorted(t, tc-W), np.searchsorted(t, tc+W)
    if hi - lo < 10: return None
    tt, rr = t[lo:hi], r[lo:hi]
    ok = np.isfinite(rr)
    cov = ok.sum()*cad/(2*W)
    cs = np.concatenate([[0], np.cumsum(np.where(ok, rr, 0))]); cn = np.concatenate([[0], np.cumsum(ok)])
    cen = np.arange(tc-W+half, tc+W-half+1e-9, step)
    a = np.searchsorted(tt, cen-half); b = np.searchsorted(tt, cen+half)
    n = cn[b]-cn[a]; need = 0.5*(2*half)/cad
    mean = np.where(n >= need, (cs[b]-cs[a])/np.maximum(n, 1), np.nan)
    if np.all(np.isnan(mean)): return None
    return dict(dip=float(-np.nanmin(mean)), up=float(np.nanmax(mean)), cov=float(cov))

def run(tic):
    fit = json.load(open(f'{FITS}/{tic}.json'))
    import pandas as pd
    tg = pd.read_csv('searches/TTS-0074/data/targets.csv'); row = tg[tg.TIC == tic].iloc[0]
    Pin, T0 = float(row.Per), float(row.BJD0)
    lc = data.load(tic)
    good = (lc['q'] == 0) & np.isfinite(lc['f']) & np.isfinite(lc['t'])
    t, f, sec = lc['t'][good], lc['f'][good], lc['s'][good]
    o = np.argsort(t); t, f, sec = t[o], f[o], sec[o]
    cad = float(np.median(np.diff(t)))
    W = float(min(15, 3 + 2*fit['P2_err']))
    res = residuals(t, f, sec, Pin, T0)
    # null: random windows, upside-down
    ups = []
    for _ in range(300):
        tc = rng.choice(t)
        s = window_stat(t, res, tc, W, cad)
        if s and s['cov'] >= 0.6: ups.append(s['up'])
    ups = np.array(ups)
    thr = max(float(ups.max()) if len(ups) else np.nan, 0.0005)
    wins = []
    for name, tc in conjunctions(fit, t[0], t[-1]):
        s = window_stat(t, res, tc, W, cad)
        if s is None or s['cov'] < 0.6:
            wins.append(dict(which=name, tc=float(tc), status='unmeasured (no or thin TESS coverage)', cov=None if s is None else s['cov'])); continue
        wins.append(dict(which=name, tc=float(tc), cov=s['cov'], dip=s['dip'], status='DIP' if s['dip'] > thr else 'flat'))
    # planted fakes: 0.5-d box dips
    rec = {}
    for depth in (0.001, 0.003, 0.01):
        hit = n = 0
        for _ in range(40):
            tc = rng.choice(t); m = np.abs(t - tc) <= 0.25
            f2 = f.copy(); f2[m] *= (1 - depth)
            r2 = residuals(t, f2, sec, Pin, T0)
            s = window_stat(t, r2, tc, W, cad)
            if s is None or s['cov'] < 0.6: continue
            n += 1; hit += s['dip'] > thr
        rec[str(depth)] = [hit, n]
    return dict(tic=tic, P2=fit['P2'], e=fit['e'], W=W, cadence_d=cad, null_up_max=thr, n_null=len(ups), windows=wins, fakes=rec,
                n_windows_measured=sum(1 for w in wins if w['status'] in ('flat', 'DIP')), n_windows=len(wins))

if __name__ == '__main__':
    tic = int(sys.argv[1])
    try: r = run(tic)
    except Exception as ex: r = dict(tic=tic, error=repr(ex)[:300])
    json.dump(r, open(f'{OUT}/res_{tic}.json', 'w'), default=float)
    print(tic, {k: v for k, v in r.items() if k != 'windows'}, flush=True)
