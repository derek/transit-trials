"""B28f / H-184010. Rule written before any result (see README): for each star, at Gaia's period P
 (a) ellipsoidal test: sine amplitude at 2/P (light-curve period P/2, what a tidally stretched star gives) and at 1/P, per-sector
     quadratic removed; each compared with 300 random frequencies drawn log-uniformly over 0.5/P..4/P excluding +-5% of 1/P, 2/P, 3/P.
     'seen' = amplitude above the 99th percentile of those 300 (so about 1 in 100 by chance, per test).
 (b) eclipse test: running-median (1 d) removed, fold at P, 3-sigma-clipped; deepest 1.5%-of-P wide dip S/N at P compared with
     300 random periods in 0.7P..1.4P (excl +-3% of P/2,P,2P): 'seen' = above the 99th percentile.
 Real and upside-down (flux flipped) are treated alike; (a) is sign-blind so the null for (a) is the random frequencies only."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from transit import data
import s02_search as S
RNG = np.random.default_rng(193)
def clean(L, hp):
    g = data.good(L); t, f, sec = L['t'][g], L['f'][g], np.asarray(L['s'])[g]
    out_t, out_f = [], []
    for s in np.unique(sec):
        m = sec == s; tt, ff = t[m], f[m] / np.nanmedian(f[m])
        nb = max(1, int((tt.max() - tt.min()) / (30 / 1440)))
        edges = np.linspace(tt.min(), tt.max(), nb + 1); idx = np.clip(np.digitize(tt, edges) - 1, 0, nb - 1)
        cnt = np.bincount(idx, minlength=nb); ok = cnt >= 1
        tb = (np.bincount(idx, tt, nb)[ok] / cnt[ok]); fb = (np.bincount(idx, ff, nb)[ok] / cnt[ok])
        if len(tb) < 50: continue
        if hp is None:   # quadratic per sector
            c = np.polyfit(tb - tb.mean(), fb, 2); fb = fb / np.polyval(c, tb - tb.mean())
        else:            # running median, window hp days
            fm = np.array([np.median(fb[np.abs(tb - x) < hp / 2]) for x in tb]); fb = fb / fm
        out_t.append(tb); out_f.append(fb)
    t, f = np.concatenate(out_t), np.concatenate(out_f)
    s = 1.4826 * np.median(np.abs(f - np.median(f))); k = np.abs(f - np.median(f)) < 5 * s
    return t[k], f[k]
def amp(t, f, fr):
    X = np.column_stack([np.sin(2*np.pi*fr*t), np.cos(2*np.pi*fr*t)]); c, *_ = np.linalg.lstsq(X, f - f.mean(), rcond=None)
    return float(np.hypot(*c))
def rand_freqs(P, n=300):
    out = []
    while len(out) < n:
        x = np.exp(RNG.uniform(np.log(0.5 / P), np.log(4 / P)))
        if all(abs(x - h / P) > 0.05 * h / P for h in (1, 2, 3)): out.append(x)
    return np.array(out)
def dip_snr(t, f, P, w=0.015):
    ph = (t / P) % 1.0; nb = int(1 / w); b = np.floor(ph * nb).astype(int)
    best = 0
    for sh in (0, 0.5):
        bb = np.floor(((ph + sh / nb) % 1.0) * nb).astype(int); cnt = np.bincount(bb, minlength=nb)
        if cnt.min() == 0 and cnt.max() < 5: continue
        m = np.bincount(bb, f, nb) / np.maximum(cnt, 1); ok = cnt >= 5
        sd = np.std(f); sn = (1 - m[ok]) / (sd / np.sqrt(cnt[ok])); best = max(best, sn.max() if len(sn) else 0)
    return float(best)
def rand_periods(P, n=300):
    out = []
    while len(out) < n:
        x = np.exp(RNG.uniform(np.log(0.7 * P), np.log(1.4 * P)))
        if all(abs(x - h * P) > 0.03 * h * P for h in (0.5, 1, 2)): out.append(x)
    return np.array(out)
if __name__ == '__main__':
    s = pd.read_csv('data/sample.csv'); rows = []
    for r in s.itertuples():
        P = float(r.period); row = dict(tic=int(r.tic), gaia=int(r.source_id), P=P)
        try:
            L, src = S.load(int(r.tic)); row['source'] = src
            t, f = clean(L, None); row['n_pts'] = len(t); row['span'] = float(t.max() - t.min())
            row['rms_ppm'] = float(np.std(f) * 1e6)
            for lab, fr in (('a_2P', 2 / P), ('a_1P', 1 / P)):
                A = amp(t, f, fr); nul = np.array([amp(t, f, x) for x in rand_freqs(P)])
                row[lab + '_ppm'] = A * 1e6; row[lab + '_p99_ppm'] = float(np.percentile(nul, 99) * 1e6); row[lab + '_seen'] = bool(A > np.percentile(nul, 99))
            # wide-band check: any strong peak anywhere (for context): max amp over frequencies 0.5/P..4/P
            for inv in (False, True):
                te, fe = clean(L, 1.0)
                if inv: fe = 2 - fe
                sd = np.std(fe); k = np.abs(fe - 1) < 3 * sd; te, fe = te[k], fe[k]
                sn = dip_snr(te, fe, P); nul = np.array([dip_snr(te, fe, x) for x in rand_periods(P)])
                nm = 'ecl_inv' if inv else 'ecl'
                row[nm + '_snr'] = sn; row[nm + '_p99'] = float(np.percentile(nul, 99)); row[nm + '_seen'] = bool(sn > np.percentile(nul, 99))
            row['status'] = 'measured'
        except Exception as e:
            row['status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
        rows.append(row); print(row, flush=True)
    pd.DataFrame(rows).to_csv('data/signal.csv', index=False)
