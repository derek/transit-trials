"""Measure established and candidate-new vetting statistics for one TOI at its catalogue ephemeris.
All numbers come from TESS-SPOC FFI light curves via lccache. Returns a flat dict."""
import sys, math, numpy as np
sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc

def runmed(t, f, w, mask):
    """running median of f over window w (days), ignoring masked points; evaluated at every t."""
    out = np.full(len(t), np.nan)
    tt, ff = t[~mask], f[~mask]
    if len(tt) < 10: return out
    lo = np.searchsorted(tt, t - w/2); hi = np.searchsorted(tt, t + w/2)
    for i in range(len(t)):
        if hi[i] - lo[i] >= 5: out[i] = np.median(ff[lo[i]:hi[i]])
    return out

def binned_beta(r, t, D, sd):
    """red-noise factor: rms of residuals binned at transit duration vs white expectation."""
    if len(r) < 50: return 1.0
    dt = np.median(np.diff(t)); n = max(int(round(D/dt)), 1)
    if n < 2: return 1.0
    k = len(r)//n
    if k < 10: return 1.0
    b = r[:k*n].reshape(k, n).mean(1)
    return float(max(1.0, np.std(b) / (sd/np.sqrt(n))))

def prep(d, P, t0, D):
    g = d.good()
    t = np.asarray(g['time'], float); f = np.asarray(g['pdcsap_flux'], float); s = np.asarray(g['sector'])
    c1 = np.asarray(g['mom_centr1'], float); c2 = np.asarray(g['mom_centr2'], float)
    ok = np.isfinite(t) & np.isfinite(f) & (f > 0)
    t, f, s, c1, c2 = t[ok], f[ok], s[ok], c1[ok], c2[ok]
    o = np.argsort(t); t, f, s, c1, c2 = t[o], f[o], s[o], c1[o], c2[o]
    fn = np.empty_like(f)
    for sec in np.unique(s):
        m = s == sec; fn[m] = f[m] / np.nanmedian(f[m])
    ph = ((t - t0) / P + 0.5) % 1 - 0.5; x = ph * P
    intr_wide = np.abs(x) < 0.75 * D
    w = max(0.5, 3.0 * D)
    tr = np.empty_like(fn)
    for sec in np.unique(s):
        m = s == sec
        tr[m] = runmed(t[m], fn[m], w, intr_wide[m])
    fd = fn / tr
    good = np.isfinite(fd)
    # 5-sigma clip of upward outliers and gross downward outliers outside transit
    r = fd - 1; sd0 = 1.4826 * np.nanmedian(np.abs(r[good & ~intr_wide]))
    good &= ~((r > 5*sd0)) & ~((r < -5*sd0) & ~intr_wide)
    return dict(t=t[good], f=fd[good], fn=fn[good], s=s[good], c1=c1[good], c2=c2[good],
                x=x[good], ph=ph[good])

def tdepth(f, m):
    return (1 - np.mean(f[m])) if m.sum() else np.nan

def load(tic):
    """read the local cached bundle as is (no network, no footprint look-up)"""
    data, meta = lc._read_bundle(lc.lc_path(tic, 'tess-spoc'))
    d = lc.LightCurve(data); d.meta = meta
    return d

def refine(d, P, t0, D, Perr):
    """Small grid search around the catalogue ephemeris (catalogue periods drift over long baselines)."""
    g = d.good(); t = np.asarray(g['time'], float); f = np.asarray(g['pdcsap_flux'], float); s = np.asarray(g['sector'])
    ok = np.isfinite(t) & np.isfinite(f) & (f > 0); t, f, s = t[ok], f[ok], s[ok]
    if len(t) < 100: return P, t0
    fn = np.empty_like(f)
    for q in np.unique(s):
        m = s == q; fn[m] = f[m] / np.median(f[m])
    # cheap detrend: 1-d running median on 30-min bins
    B = t.max() - t.min()
    dP = 0.25 * D * P / max(B, P)
    span = max(5 * (Perr if Perr == Perr and Perr > 0 else 0), 3 * dP)
    Ps = np.arange(P - span, P + span + dP/2, dP) if span > 0 else np.array([P])
    tref = t0 + np.round((np.median(t) - t0) / P) * P      # reference epoch in the middle of the data
    best = (-np.inf, P, t0)
    for Pt in Ps:
        tr0 = t0 + np.round((np.median(t) - t0) / P) * Pt   # keep t0 fixed at the catalogue epoch
        for dt in np.arange(-0.5, 0.51, 0.125) * D:
            x = ((t - (t0 + dt)) / Pt + 0.5) % 1 - 0.5
            m = np.abs(x * Pt) < D / 2; mo = (np.abs(x * Pt) > D) & (np.abs(x * Pt) < 3 * D)
            if m.sum() < 3 or mo.sum() < 10: continue
            z = (np.mean(fn[mo]) - np.mean(fn[m])) * np.sqrt(m.sum())
            if z > best[0]: best = (z, Pt, t0 + dt)
    return best[1], best[2]

def measure(tic, P, t0, D, Rs, Ms, d=None, Perr=np.nan):
    if d is None: d = load(tic)
    P0, t00 = P, t0
    P, t0 = refine(d, P, t0, D, Perr)
    L = prep(d, P, t0, D)
    t, f, s, x = L['t'], L['f'], L['s'], L['x']
    o = dict(tic=int(tic), P=P, t0=t0, P_cat=P0, t0_cat=t00, dur_h=D*24, nsec=int(len(np.unique(s))), npts=int(len(t)))
    if len(t) < 100: o['err'] = 'too few points'; return o
    intr = np.abs(x) < D/2
    oot = np.abs(x) > D
    sd = 1.4826 * np.median(np.abs(f[oot] - np.median(f[oot])))
    beta = binned_beta(f[oot] - 1, t[oot], D, sd)
    o['sd'] = float(sd); o['beta'] = beta
    n_in = int(intr.sum()); o['n_in'] = n_in
    if n_in < 3: o['err'] = 'no in-transit points'; return o
    dep = tdepth(f, intr); de = sd / np.sqrt(n_in) * beta
    o['depth'] = float(dep); o['depth_e'] = float(de); o['snr'] = float(dep / de)
    # per-transit depths (local)
    ep = np.round((t - t0) / P).astype(int); xl = t - (t0 + ep * P)
    near = (np.abs(xl) > 0.75*D) & (np.abs(xl) < 2.5*D)
    E = []
    for e in np.unique(ep[intr]):
        a = intr & (ep == e); b = near & (ep == e)
        if a.sum() >= 3 and b.sum() >= 4:
            E.append((e, np.mean(f[b]) - np.mean(f[a]), sd/np.sqrt(a.sum()), int(s[a][0])))
    E = np.array(E) if E else np.zeros((0, 4))
    o['ntr'] = int(len(E))
    if len(E):
        snr_i = E[:, 1] / E[:, 2]
        pos = np.clip(snr_i, 0, None)
        o['max_ev_frac'] = float(pos.max()**2 / np.sum(pos**2)) if pos.sum() > 0 else 1.0
        o['dmm'] = float(np.median(E[:, 1]) / np.mean(E[:, 1])) if np.mean(E[:, 1]) > 0 else np.nan
        # per-transit chi2 about the mean depth with scatter-free (white) errors: SNR-consistency analogue
        w8 = 1 / E[:, 2]**2; mu = np.sum(w8 * E[:, 1]) / np.sum(w8)
        o['ev_chi2r'] = float(np.sum((E[:, 1] - mu)**2 * w8) / max(len(E) - 1, 1))
    # odd/even with scatter errors (v2)
    if len(E) >= 4:
        od = E[E[:, 0] % 2 == 1, 1]; ev = E[E[:, 0] % 2 == 0, 1]
        if len(od) >= 2 and len(ev) >= 2:
            eo = np.std(od, ddof=1)/np.sqrt(len(od)); ee = np.std(ev, ddof=1)/np.sqrt(len(ev))
            o['oe_sig_scatter'] = float(abs(od.mean() - ev.mean()) / np.hypot(eo, ee))
    # odd/even white (for reference)
    odm = intr & (ep % 2 == 1); evm = intr & (ep % 2 == 0)
    if odm.sum() > 2 and evm.sum() > 2:
        o['oe_sig_white'] = float(abs(tdepth(f, odm) - tdepth(f, evm)) / (beta*sd*np.hypot(1/np.sqrt(odm.sum()), 1/np.sqrt(evm.sum()))))
    # secondary at 0.5 and best phase in 0.2-0.8
    xs = ((t - t0) / P) % 1
    m5 = np.abs(xs - 0.5) < D/2/P
    if m5.sum() > 3:
        o['sec05'] = float(tdepth(f, m5)); o['sec05_sig'] = float(o['sec05'] / (beta*sd/np.sqrt(m5.sum())))
    best = (-np.inf, np.nan)
    for c in np.arange(0.2, 0.8, 0.0025):
        m = np.abs(xs - c) < D/2/P
        if m.sum() > 3:
            z = tdepth(f, m) / (beta*sd/np.sqrt(m.sum()))
            if z > best[0]: best = (z, c)
    o['sec_best_sig'], o['sec_best_ph'] = float(best[0]), float(best[1])
    # shape: depth in central half / outer half of the transit window
    cen = np.abs(x) < D/4; edg = intr & ~cen
    if cen.sum() > 2 and edg.sum() > 2:
        o['shape_edge_over_cen'] = float(tdepth(f, edg) / tdepth(f, cen)) if tdepth(f, cen) > 0 else np.nan
    # out-of-transit folded structure
    nb = max(int(P / D), 10); b = np.floor(xs * nb).astype(int) % nb
    S = np.bincount(b, 1 - f, nb); C = np.bincount(b, None, nb); gg = C > 3
    v = np.where(gg, S/np.maximum(C, 1), 0); e = sd/np.sqrt(np.maximum(C, 1))
    phc = (np.arange(nb) + 0.5)/nb; away = gg & (np.abs(((phc + 0.5) % 1) - 0.5) > 1.5*D/P)
    o['oot_chi2'] = float(np.mean((v[away]/e[away])**2)) if away.sum() else np.nan
    # seasons (gap > 60 d splits)
    sec_u = np.unique(s); seasons = []; cur = [sec_u[0]]
    tmid = {q: np.median(t[s == q]) for q in sec_u}
    for q in sec_u[1:]:
        if tmid[q] - tmid[cur[-1]] > 60: seasons.append(cur); cur = [q]
        else: cur.append(q)
    seasons.append(cur)
    ss = []
    for grp in seasons:
        m = np.isin(s, grp) & intr
        if m.sum() > 3: ss.append(float(tdepth(f, m) / (beta*sd/np.sqrt(m.sum()))))
    o['season_snr'] = ss
    # size and duration
    if Rs == Rs and Rs > 0 and dep > 0: o['rp_re'] = float(math.sqrt(dep) * Rs * 109.1)
    Mx = Ms if (Ms == Ms and Ms > 0) else Rs
    if Rs == Rs and Rs > 0 and Mx == Mx and Mx > 0:
        aR = 4.2 * P**(2/3) * Mx**(1/3) / Rs; o['aR'] = float(aR)
        o['dur_ratio'] = float(D / (P / math.pi / aR))
    # centroid shift in/out (flux-weighted moment centroids, per sector median subtracted)
    sig = []
    for cc in (L['c1'], L['c2']):
        vv = cc.copy()
        for q in sec_u:
            m = s == q; vv[m] = cc[m] - np.nanmedian(cc[m])
        a = intr & np.isfinite(vv); bb = near & np.isfinite(vv)
        if a.sum() > 3 and bb.sum() > 3:
            sh = np.nanmean(vv[a]) - np.nanmean(vv[bb])
            er = 1.4826*np.nanmedian(np.abs(vv[bb]-np.nanmedian(vv[bb])))/np.sqrt(a.sum()) * beta
            sig.append(sh/er)
    if len(sig) == 2: o['cen_sig'] = float(np.hypot(*sig))
    # ---------- candidate new statistics ----------
    # N1: per-sector depths vs crowding
    ps = []
    for q in sec_u:
        m = (s == q) & intr; mo = (s == q) & oot
        if m.sum() >= 3 and mo.sum() > 50:
            sdq = 1.4826*np.median(np.abs(f[mo]-np.median(f[mo])))
            bq = binned_beta(f[mo]-1, t[mo], D, sdq)
            meta = d.meta['per_sector'].get(int(q), {})
            ps.append((int(q), float(tdepth(f, m)), float(sdq*bq/np.sqrt(m.sum())),
                       float(meta.get('CROWDSAP', np.nan) or np.nan), float(meta.get('FLFRCSAP', np.nan) or np.nan)))
    o['per_sector'] = ps
    # N5: ellipsoidal / beaming / reflection on un-detrended normalized flux, per orbit segments
    o.update(phase_curve(L, P, t0, D))
    return o

def phase_curve(L, P, t0, D):
    out = {}
    if P > 10: return out
    t, fn, s = L['t'], L['fn'], L['s']
    xs = ((t - t0)/P) % 1
    msk = (np.abs(((xs + 0.5) % 1) - 0.5) > 0.75*D/P) & (np.abs(xs - 0.5) > 0.75*D/P)
    t, fn, s, xs = t[msk], fn[msk], s[msk], xs[msk]
    if len(t) < 200: return out
    # segments: split at gaps > 1 d
    seg = np.concatenate([[0], np.cumsum(np.diff(t) > 1.0)])
    cols = []; 
    for g in np.unique(seg):
        m = (seg == g)
        if m.sum() < 50: continue
        tc = (t - t[m].mean()) / max(np.ptp(t[m]), 1e-3)
        for k in range(3): cols.append(np.where(m, tc**k, 0.0))
    keep = np.zeros(len(t), bool)
    for c in cols[::3]: keep |= c != 0
    if not cols or keep.sum() < 200: return out
    ph = 2*np.pi*xs
    harm = [np.cos(2*ph), np.sin(ph), np.cos(ph)]   # ellipsoidal, beaming, reflection
    X = np.column_stack(cols + harm)[keep]; y = fn[keep] - 1
    try:
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    except Exception:
        return out
    r = y - X @ beta; sd = 1.4826*np.median(np.abs(r))
    # red-noise-aware errors: inflate by binned beta at P/4 timescale
    try:
        cov = np.linalg.inv(X.T @ X) * sd**2
    except Exception:
        return out
    bt = binned_beta(r, t[keep], P/8, sd)
    e = np.sqrt(np.diag(cov)[-3:]) * bt
    out['ell_amp'] = float(-beta[-3]); out['ell_err'] = float(e[0])   # positive = brightness minima at phase 0 and 0.5
    out['beam_amp'] = float(beta[-2]); out['beam_err'] = float(e[1])
    out['refl_amp'] = float(-beta[-1]); out['refl_err'] = float(e[2])
    out['pc_beta'] = float(bt)
    return out
