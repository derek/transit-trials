"""Gaia sparse-light-curve transit search library (DR3 bulk format now, DR4 adapter ready).

Design notes (see PROCESS_NOTES.md):
- Gaia gives ~40 (DR3) to ~80 (DR4) brightness points per star over years, each a
  ~40 s snapshot. A transit is found only if several snapshots happen to land in
  dips that line up on one period. So the search is a box search that only looks at
  windows starting at real data points (exact and fast), with durations tied to
  the star's density, and it only counts windows with >= MIN_EVENTS separate
  transit events (one deep outlier can never make a detection on its own).
- Dips are never clipped. Only upward outliers (> 5 sigma brighter) are dropped.
"""
import numpy as np
from numba import njit

DAY_SPIN = 0.25          # Gaia spin period 6 h
FOV_GAP = 106.5 / 1440   # preceding/following field-of-view separation, days
MIN_EVENTS = 3

# ---------------------------------------------------------------- loading
def from_dr3_npz_row(d, i, use_vari_reject=False, use_noisy=False):
    t = d['g_transit_time'][i].astype(float)
    f = d['g_transit_flux'][i].astype(float)
    e = d['g_transit_flux_error'][i].astype(float)
    ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (f > 0) & (e > 0)
    if use_vari_reject:
        ok &= ~(d['variability_flag_g_reject'][i] > 0)
    if use_noisy:
        ok &= ~(d['photometry_flag_noisy_data'][i] > 0)
    return t[ok], f[ok], e[ok]

def from_dr4_table(tab):
    """DR4 epoch_photometry (DATAMODEL_GAIA) columns per draft data model 2026-06:
    g_obs_time, g_flux, g_flux_error, g_n_obs, transit_proc_flags. Untested until release."""
    t = np.asarray(tab['g_obs_time'], float); f = np.asarray(tab['g_flux'], float)
    e = np.asarray(tab['g_flux_error'], float); n = np.asarray(tab['g_n_obs'])
    ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (f > 0) & (e > 0) & (n > 0)
    return t[ok], f[ok], e[ok]

# ---------------------------------------------------------------- cleaning
def prepare(t, f, e, win=30.0, invert=False):
    """Normalise to relative flux, remove slow variability with a +-win day running
    median, drop only bright outliers, inflate errors to the robust scatter.
    invert=True flips dips <-> bumps (null test)."""
    o = np.argsort(t); t, f, e = t[o], f[o], e[o]
    y = f / np.median(f) - 1.0; s = e / np.median(f)
    tr = np.array([np.median(y[np.abs(t - ti) < win]) for ti in t])
    y = y - tr
    if invert: y = -y
    r = y / s
    mad = 1.4826 * np.median(np.abs(r - np.median(r)))
    infl = max(1.0, mad) if np.isfinite(mad) else np.nan
    s = s * infl
    keep = y < 5 * s * 1.0          # remove only upward (brightening) outliers
    return t[keep], y[keep], s[keep], infl

def t14_central(P, rho_cgs):
    """Central-transit duration (days) for a star of density rho (g/cc), small planet."""
    G = 6.674e-8
    aR = (G * rho_cgs * (P * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
    return P / np.pi / aR

# ---------------------------------------------------------------- search core
@njit(cache=True)
def _scan_freq(t, y, w, freq, qfrac, tbase0, min_ev):
    """For one frequency: best dip window (in phase) of width qfrac (fraction of period),
    windows starting at each data point. Returns dchi2, depth, phase0, n_in, n_events."""
    n = t.size
    ph = ((t - tbase0) * freq) % 1.0
    o = np.argsort(ph)
    php = np.empty(2 * n); yy = np.empty(2 * n); ww = np.empty(2 * n); ev = np.empty(2 * n)
    for k in range(n):
        j = o[k]
        php[k] = ph[j]; php[k + n] = ph[j] + 1.0
        yy[k] = y[j]; yy[k + n] = y[j]; ww[k] = w[j]; ww[k + n] = w[j]
        ev[k] = np.floor((t[j] - tbase0) * freq); ev[k + n] = ev[k]
    best = 0.0; bd = 0.0; bp = 0.0; bn = 0; be = 0
    hi = 0; sw = 0.0; swy = 0.0
    for lo in range(n):
        if hi < lo:
            hi = lo; sw = 0.0; swy = 0.0
        while hi < lo + n and php[hi] < php[lo] + qfrac:
            sw += ww[hi]; swy += ww[hi] * yy[hi]; hi += 1
        cnt = hi - lo
        if cnt >= min_ev and sw > 0:
            dep = -swy / sw
            if dep > 0:
                d2 = dep * dep * sw
                if d2 > best:
                    # count distinct events (cycle numbers) in window
                    m = 0
                    evs = np.empty(cnt)
                    for k in range(lo, hi):
                        e2 = ev[k] + (1.0 if php[k] >= 1.0 else 0.0)
                        seen = False
                        for q in range(m):
                            if evs[q] == e2:
                                seen = True; break
                        if not seen:
                            evs[m] = e2; m += 1
                    if m >= min_ev:
                        best = d2; bd = dep; bp = php[lo]; bn = cnt; be = m
        sw -= ww[lo]; swy -= ww[lo] * yy[lo]
    return best, bd, bp, bn, be

@njit(cache=True)
def _scan(t, y, s, freqs, qfracs, min_ev):
    w = 1.0 / (s * s)
    tb = t[0]
    nf = freqs.size
    out = np.zeros((nf, 5))
    for i in range(nf):
        r = _scan_freq(t, y, w, freqs[i], qfracs[i], tb, min_ev)
        out[i, 0] = r[0]; out[i, 1] = r[1]; out[i, 2] = r[2]; out[i, 3] = r[3]; out[i, 4] = r[4]
    return out

def freq_grid(T, rho, pmin=0.4, pmax=20.0, oversample=3.0, dur_fac=1.0):
    """Frequency grid: phase drift over the baseline <= duration/oversample."""
    fs = []; f = 1.0 / pmax
    while f < 1.0 / pmin:
        P = 1.0 / f; w = dur_fac * t14_central(P, rho)
        fs.append(f); f += w / (oversample * T * P)
    fs = np.array(fs)
    q = np.array([dur_fac * t14_central(1 / x, rho) * x for x in fs])
    return fs, q

def search(t, y, s, rho, pmin=0.4, pmax=20.0, dur_facs=(1.0, 0.5), min_ev=MIN_EVENTS):
    """Returns dict of best peak over durations: P, T0, dur, depth, snr, n_in, n_ev,
    plus the full periodogram of the best duration for SDE-like stats."""
    T = t.max() - t.min()
    best = None
    for df_ in dur_facs:
        fs, q = freq_grid(T, rho, pmin, pmax, dur_fac=df_)
        out = _scan(t, y, s, fs, q, min_ev)
        i = int(np.argmax(out[:, 0]))
        snr = np.sqrt(out[i, 0])
        # top-K distinct peaks (separated by > 1% in period), kept for TESS/ZTF period checks
        order = np.argsort(-out[:, 0]); tops = []
        for j in order:
            Pj = 1 / fs[j]
            if all(abs(Pj / q_ - 1) > 0.01 for q_, _ in tops):
                tops.append((Pj, float(np.sqrt(out[j, 0]))))
            if len(tops) >= 10: break
        if best is None or snr > best['snr']:
            P = 1 / fs[i]
            # window starts at phase bp; centre = bp + q/2
            T0 = t[0] + (out[i, 2] + q[i] / 2) * P
            pg = np.sqrt(out[:, 0])
            best = dict(P=P, T0=T0, dur=q[i] * P, depth=out[i, 1], snr=snr,
                        n_in=int(out[i, 3]), n_ev=int(out[i, 4]), dur_fac=df_,
                        sde=(snr - np.mean(pg)) / np.std(pg) if np.std(pg) > 0 else np.nan,
                        nfreq=len(fs), tops=tops)
    return best

# ---------------------------------------------------------------- vetting helpers
def in_transit(t, P, T0, dur):
    return np.abs(((t - T0 + P / 2) % P) - P / 2) < dur / 2

def box_depth(t, y, s, P, T0, dur, phase_shift=0.0):
    m = in_transit(t, P, T0 + phase_shift * P, dur)
    if m.sum() == 0: return np.nan, np.nan, 0
    w = 1 / s[m] ** 2
    return -np.sum(w * y[m]) / np.sum(w), 1 / np.sqrt(np.sum(w)), int(m.sum())

def vet(t, y, s, c):
    """Cheap light-curve diagnostics for gate evaluation (all fail-closed downstream)."""
    P, T0, dur = c['P'], c['T0'], c['dur']
    m = in_transit(t, P, T0, dur)
    cyc = np.round((t - T0) / P).astype(int)
    evs = np.unique(cyc[m])
    # per-event contribution to dchi2
    w = 1 / s ** 2
    tot = (np.sum(-w[m] * y[m])) ** 2 / np.sum(w[m]) if m.any() else np.nan
    loo = []
    for e_ in evs:
        mm = m & (cyc != e_)
        loo.append(np.sqrt(max(0, (np.sum(-w[mm] * y[mm]))) ** 2 / np.sum(w[mm])) if mm.any() and np.sum(-w[mm]*y[mm])>0 else 0.0)
    ev_frac = []
    for e_ in evs:
        mm = m & (cyc == e_)
        ev_frac.append(np.sum(-w[mm] * y[mm]))
    ev_frac = np.array(ev_frac); tot_lin = ev_frac.sum()
    odd = box_depth(t[cyc % 2 == 1], y[cyc % 2 == 1], s[cyc % 2 == 1], P, T0, dur)
    even = box_depth(t[cyc % 2 == 0], y[cyc % 2 == 0], s[cyc % 2 == 0], P, T0, dur)
    sec = box_depth(t, y, s, P, T0, dur, 0.5)
    half = t < np.median(t)
    h1 = box_depth(t[half], y[half], s[half], P, T0, dur); h2 = box_depth(t[~half], y[~half], s[~half], P, T0, dur)
    oot = ~m
    chi_oot = np.sum((y[oot] / s[oot]) ** 2) / max(1, oot.sum() - 1)
    return dict(n_ev=len(evs), loo_min_snr=min(loo) if loo else np.nan,
                max_ev_frac=(ev_frac.max() / tot_lin) if tot_lin > 0 else np.nan,
                odd=odd[0], odd_e=odd[1], even=even[0], even_e=even[1],
                sec=sec[0], sec_e=sec[1], h1_snr=h1[0] / h1[1] if h1[2] else np.nan,
                h2_snr=h2[0] / h2[1] if h2[2] else np.nan, oot_chi2=chi_oot)
