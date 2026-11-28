"""Circumbinary transit hunt: remove each binary's eclipses, then look for single dips.

Specific to this hunt (not a general library). Steps per star:
 1. TESS SPOC light curve from the shared cache (2-min for the CVZ sample, FFI for our two EBs).
 2. Eclipse mask: fold at the binary period, flag every phase bin that departs from 1, pad it
    by the largest measured eclipse-timing shift + 0.02 d.
 3. Divide out the phase-folded binary model (ellipsoidal / reflection), drop masked cadences,
    clip upward 5-sigma spikes (flares), bin to 30 min, divide by a 2-day running median.
 4. Slide boxes of 2,3,4,6,8,11,15 h (>= 70% filled). SES = box depth / robust scatter of all
    boxes of that length in that sector. Keep the 10 strongest non-overlapping events per star.
 mode='inverted' flips the light curve (2 - f) BEFORE the spike clip, so the null run is clipped
 the same way as the real run. mode='injected' adds fake transits (see inject.py).
"""
import sys, os, json, numpy as np, pandas as pd, warnings
sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc
warnings.filterwarnings('ignore')

ROOT = os.path.dirname(os.path.abspath(__file__))
TB = '/mnt/project-files/discovery-third-bodies'
CAT = pd.read_csv(f'{TB}/cvz_targets.csv').drop_duplicates('tess_id').set_index('tess_id')
ETV = pd.read_csv(f'{TB}/etv_summary.csv').drop_duplicates('tic').set_index('tic')
# our two new EBs (discovery-tess-ebs): periods from that report
EXTRA = {53820968: dict(P=4.992027, src='tess-spoc'), 64143368: dict(P=6.620050, src='qlp')}
BIN = 30 / 1440.
BOXH = [2, 3, 4, 6, 8, 11, 15]
WIN = 2.0
PERSECTOR = True
EDGE = 0.25   # days: a box edge closer than this to a >=3 h gap is flagged near_gap


def ephem(tic):
    if tic in EXTRA:
        return EXTRA[tic]['P'], None, 0.0
    P = CAT.loc[tic, 'period']; T0 = CAT.loc[tic, 'bjd0']; pad = 0.0
    if tic in ETV.index and np.isfinite(ETV.loc[tic, 'p_P']):
        P = ETV.loc[tic, 'p_P']; T0 = ETV.loc[tic, 'p_T0']
        f = f'{TB}/eclipse_times/{tic}.npz'
        if os.path.exists(f):
            z = np.load(f)
            for k in ('p', 's'):
                if k in z.files and len(z[k]):
                    oc = z[k][:, 6] if z[k].shape[1] >= 8 else None
                    if oc is not None:
                        g = z[k][:, 7] > 0
                        if g.any(): pad = max(pad, np.nanmax(np.abs(oc[g])))
    return P, T0, min(pad, 0.25)


def eclipse_centers(tic, tmin, tmax):
    """every primary and secondary eclipse time in [tmin, tmax] with its half-width (days):
    measured times from the ETV search where available, else the linear ephemeris shifted by the
    nearest measured O-C (eclipses that drift by hours to days, e.g. TIC 55652896, are then still
    masked). Catalogue widths x1.5 + 0.02 d; no width in the catalogue -> 0.05 P (max 0.5 d)."""
    if tic in EXTRA or tic not in CAT.index: return np.array([]), np.array([])
    c = CAT.loc[tic]; P, T0, _ = ephem(tic)
    if not (np.isfinite(P) and np.isfinite(T0)): return np.array([]), np.array([])   # no epoch: phase mask only
    out_t, out_h = [], []
    for lab in ('p', 's'):
        w = c.prim_width_pf if lab == 'p' else c.sec_width_pf
        if not np.isfinite(w): w = c.prim_width_2g if lab == 'p' else c.sec_width_2g
        if lab == 's':
            sp = c.sec_pos_pf if np.isfinite(c.sec_pos_pf) else c.sec_pos_2g
            pp = c.prim_pos_pf if np.isfinite(c.prim_pos_pf) else c.prim_pos_2g
            if not (np.isfinite(sp) and np.isfinite(pp)): continue
            off = ((sp - pp) % 1) * P
        else: off = 0.0
        half = 0.75 * w * P + 0.02 if np.isfinite(w) else min(0.05 * P, 0.5)
        n = np.arange(np.floor((tmin - T0 - off) / P) - 1, np.ceil((tmax - T0 - off) / P) + 2)
        tp = T0 + off + n * P
        f = f'{TB}/eclipse_times/{tic}.npz'
        if os.path.exists(f):
            z = np.load(f)
            if lab in z.files and len(z[lab]):
                tm = z[lab][:, 1]; g = z[lab][:, 7] > 0; tm = tm[g]
                if len(tm):
                    # O-C of each measured eclipse against this linear ephemeris
                    ocm = tm - (T0 + off + np.round((tm - T0 - off) / P) * P)
                    j = np.clip(np.searchsorted(tm, tp), 0, len(tm) - 1)
                    j2 = np.clip(j - 1, 0, len(tm) - 1)
                    near = np.where(np.abs(tm[j] - tp) < np.abs(tm[j2] - tp), j, j2)
                    tp = tp + ocm[near]
                    tp = np.concatenate([tp, tm])
        out_t.append(tp); out_h.append(np.full(len(tp), half))
    if not out_t: return np.array([]), np.array([])
    return np.concatenate(out_t), np.concatenate(out_h)


def load(tic):
    src = EXTRA.get(tic, {}).get('src', 'spoc2min')
    d = lc.lightcurve(tic, src)
    g = d.good()
    if src == 'qlp':      # QLP: no PDC; use its SAP flux for both, sap_x/y as centroids
        g = dict(g); g['pdcsap_flux'] = g['sap_flux']; g['mom_centr1'] = g['sap_x']; g['mom_centr2'] = g['sap_y']
    t = np.asarray(g['time'], float); f = np.asarray(g['pdcsap_flux'], float)
    ok = np.isfinite(t) & np.isfinite(f) & (f > 0)
    out = {k: np.asarray(g[k])[ok] for k in ('time', 'pdcsap_flux', 'sap_flux', 'sap_bkg',
                                             'mom_centr1', 'mom_centr2', 'sector')}
    for s in np.unique(out['sector']):
        m = out['sector'] == s
        for k in ('pdcsap_flux', 'sap_flux'):
            out[k] = out[k].astype(float)
            out[k][m] /= np.nanmedian(out[k][m])
    out['src'] = src
    return out


def phase_model(t, f, P, nb):
    ph = (t / P) % 1
    k = np.minimum((ph * nb).astype(int), nb - 1)
    med = np.full(nb, np.nan); cnt = np.bincount(k, minlength=nb)
    order = np.argsort(k); ks = k[order]; fs = f[order]
    edges = np.searchsorted(ks, np.arange(nb + 1))
    for i in range(nb):
        if edges[i + 1] - edges[i] >= 5: med[i] = np.median(fs[edges[i]:edges[i + 1]])
    return k, med, cnt


def eclipse_mask(t, f, P, pad):
    """flag phase bins that depart from the out-of-eclipse level (both eclipses, any phase)."""
    nb = int(np.clip(P / (10 / 1440.), 100, 4000))     # ~10-min phase bins
    k, med, cnt = phase_model(t, f, P, nb)
    base = np.nanmedian(med)
    # scatter of a bin median: from the bin-to-bin differences (robust)
    dif = np.diff(med[np.isfinite(med)])
    sig = 1.4826 * np.nanmedian(np.abs(dif - np.nanmedian(dif))) / np.sqrt(2)
    low = med < base - max(5 * sig, 0.0005)
    low = np.where(np.isfinite(med), low, False)
    # pad in phase
    padb = int(np.ceil((pad + 0.02) / P * nb)) + 1
    m = np.zeros(nb, bool)
    for i in np.where(low)[0]:
        idx = np.arange(i - padb, i + padb + 1) % nb
        m[idx] = True
    return m[k], m.mean(), k, med


def running_median(x, y, w):
    out = np.full_like(y, np.nan)
    ok = np.isfinite(y); xs = x[ok]; ys = y[ok]
    lo = np.searchsorted(xs, x - w / 2); hi = np.searchsorted(xs, x + w / 2)
    for i in range(len(x)):
        if hi[i] - lo[i] >= 10: out[i] = np.median(ys[lo[i]:hi[i]])
    return out


def prepare(tic, mode='real', inject=None):
    d = load(tic)
    t = d['time']; f = d['pdcsap_flux'].copy(); sap = d['sap_flux'].copy()
    P, T0, pad = ephem(tic)
    if inject is not None:                    # multiplicative fake dips before anything else
        f = f * inject(t); sap = sap * inject(t)
    emask, mfrac, k, med = eclipse_mask(t, f, P, pad)
    # divide out the binary's phase curve (out-of-eclipse variability)
    nb = len(med); mod = np.interp(np.arange(nb), np.where(np.isfinite(med))[0], med[np.isfinite(med)])
    f = f / mod[k]; sap = sap / mod[k]
    if PERSECTOR and P < 6.5:
        # spots and depths drift over the years: refit the leftover phase curve sector by sector
        # (>= 4 binary cycles per sector, median per phase bin, so one transit barely moves it)
        nb2 = int(np.clip(P / (20 / 1440.), 40, 400))
        for s_ in np.unique(d['sector']):
            m_ = d['sector'] == s_
            k2, med2, _ = phase_model(t[m_], f[m_], P, nb2)
            g2 = np.isfinite(med2)
            if g2.sum() < 0.5 * nb2: continue
            mod2 = np.interp(np.arange(nb2), np.where(g2)[0], med2[g2], period=nb2)
            f[m_] = f[m_] / mod2[k2]; sap[m_] = sap[m_] / mod2[k2]
    if mode == 'inverted':
        f = 2 - f; sap = 2 - sap
    ect, ech = eclipse_centers(tic, t.min(), t.max())
    for a, b in zip(ect, ech):
        lo, hi = np.searchsorted(t, [a - b, a + b]); emask[lo:hi] = True
    keep = ~emask
    # flare / spike clip (upward only, same rule for real and inverted)
    r = f[keep]; s = 1.4826 * np.median(np.abs(r - np.median(r)))
    keep &= ~(f > 1 + 5 * s)
    t, f, sap = t[keep], f[keep], sap[keep]
    bkg, c1, c2, sec = (d[x][keep] for x in ('sap_bkg', 'mom_centr1', 'mom_centr2', 'sector'))
    # 30-min bins on an absolute grid
    ib = np.floor(t / BIN).astype(np.int64)
    u, inv, n = np.unique(ib, return_inverse=True, return_counts=True)
    def bmean(v): return np.bincount(inv, weights=v) / n
    B = pd.DataFrame(dict(ib=u, t=bmean(t), f=bmean(f), sap=bmean(sap), bkg=bmean(bkg),
                          c1=bmean(c1), c2=bmean(c2), n=n,
                          sec=np.bincount(inv, weights=sec.astype(float)) // np.maximum(n, 1)))
    B['sec'] = np.round(np.bincount(inv, weights=sec.astype(float)) / n).astype(int)
    # expected cadences per bin per sector
    cad = {s: np.median(np.diff(t[sec == s])) for s in np.unique(sec)}
    B['nexp'] = [BIN / cad[s] for s in B.sec]
    B = B[B.n >= 0.5 * B.nexp].reset_index(drop=True)
    tr = running_median(B.t.values, B.f.values, WIN)
    trs = running_median(B.t.values, B.sap.values, WIN)
    B['r'] = B.f / tr - 1; B['rs'] = B.sap / trs - 1
    meta = dict(tic=int(tic), P=float(P), pad=float(pad), mask_frac=float(emask.mean()), phase_mask_frac=float(mfrac), src=d['src'],
                n_sec=int(len(np.unique(sec))), span=float(t.max() - t.min()))
    return B.dropna(subset=['r']).reset_index(drop=True), meta


def gap_distance(c, minrun=6):
    """bins from each grid position to the nearest gap bin (run of >= minrun empty bins, or outside)."""
    L = len(c); gap = np.zeros(L + 2, bool); gap[0] = gap[-1] = True
    e = np.concatenate([[1], c, [1]]) == 0
    i = 0
    while i < len(e):
        if e[i]:
            j = i
            while j < len(e) and e[j]: j += 1
            if j - i >= minrun: gap[i:j] = True
            i = j
        else: i += 1
    idx = np.where(gap)[0]
    pos = np.arange(1, L + 1)
    k = np.searchsorted(idx, pos)
    d = np.minimum(np.abs(pos - idx[np.clip(k - 1, 0, len(idx) - 1)]), np.abs(idx[np.clip(k, 0, len(idx) - 1)] - pos))
    return d


def boxes(B):
    """per sector, per box length: depth and SES on a continuous bin grid."""
    rows = []
    for s, g in B.groupby('sec'):
        i0 = g.ib.min(); L = g.ib.max() - i0 + 1
        y = np.zeros(L); c = np.zeros(L)
        y[g.ib - i0] = g.r.values; c[g.ib - i0] = 1
        gapdist = gap_distance(c)
        for h in BOXH:
            nb = int(round(h * 2))
            if nb > L: continue
            k = np.ones(nb)
            sy = np.convolve(y, k, 'valid'); sc = np.convolve(c, k, 'valid')
            ok = sc >= 0.7 * nb
            if ok.sum() < 20: continue
            dep = np.where(ok, -sy / np.maximum(sc, 1), np.nan)
            v = dep[ok]; sig = 1.4826 * np.median(np.abs(v - np.median(v)))
            ses = dep / sig
            cen = (np.arange(len(dep)) + nb / 2) * BIN + i0 * BIN
            # distance (days) from each box edge to the nearest gap of >= 3 h (incl. eclipse masks,
            # sector ends). Boxes too close to a gap are flagged: ramps there are systematics.
            dl = gapdist[:len(dep)]; dr = gapdist[nb - 1:nb - 1 + len(dep)]
            rows.append(pd.DataFrame(dict(sec=s, h=h, tc=cen, depth=dep, ses=ses, sig=sig,
                                          edge_d=np.minimum(dl, dr) * BIN)).dropna())
    return pd.concat(rows) if rows else pd.DataFrame()


def events(B, nmax=10, smin=5.0):
    X = boxes(B)
    if X.empty: return X
    X = X[X.ses > smin].sort_values('ses', ascending=False)
    X['near_gap'] = X.edge_d < EDGE
    out = []
    for flag, n in ((False, nmax), (True, 5)):       # rank clean and near-gap boxes separately
        picked = []
        for r in X[X.near_gap == flag].itertuples():
            if all(abs(r.tc - p.tc) > 0.5 * (r.h + p.h) / 24 + 0.25 for p in picked):
                picked.append(r)
                if len(picked) >= n: break
        out += picked
    return pd.DataFrame(out).drop(columns=['Index'], errors='ignore')


def run_star(tic, mode='real', inject=None, save_bins=True):
    try:
        B, meta = prepare(tic, mode, inject)
    except lc.FetchError as e:
        return None, dict(tic=int(tic), error='FetchError: ' + str(e)[:150])
    except Exception as e:
        return None, dict(tic=int(tic), error=repr(e)[:200])
    E = events(B)
    if save_bins:
        os.makedirs(f'{ROOT}/bins/{mode}', exist_ok=True)
        B.to_parquet(f'{ROOT}/bins/{mode}/{tic}.parquet')
    if not E.empty: E.insert(0, 'tic', int(tic))
    meta['n_bins'] = int(len(B)); meta['ses_max'] = float(E.ses.max()) if len(E) else 0.0
    return E, meta


def sample():
    return [int(x) for x in CAT.index] + list(EXTRA)


if __name__ == '__main__':
    from multiprocessing import Pool
    mode = sys.argv[1] if len(sys.argv) > 1 else 'real'
    tics = sample()
    with Pool(4) as p:
        res = p.starmap(run_star, [(t, mode) for t in tics])
    E = pd.concat([r[0] for r in res if r[0] is not None and len(r[0])])
    M = pd.DataFrame([r[1] for r in res])
    E.to_csv(f'{ROOT}/events_{mode}.csv', index=False); M.to_csv(f'{ROOT}/meta_{mode}.csv', index=False)
    print(mode, len(E), 'events;', M.error.notna().sum() if 'error' in M else 0, 'errors')
