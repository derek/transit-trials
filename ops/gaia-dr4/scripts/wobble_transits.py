"""TESS transit-window check for Searches 5-6 (giant planets / brown dwarfs by wobble). Written 2026-11-30, before DR4.
A LABEL, not a gate: it can add a lead, never remove or raise a wobble tier by itself.

Plain words: Gaia's ellipse tells us the tilt of the orbit and when the hidden object passes closest to the line
between us and the star. If the orbit is seen nearly edge-on, the object may pass in front of the star (a transit).
We predict when that would happen, look at TESS light curves at exactly those times, and ask whether a dip is there.
A dip at a time fixed in advance, by data that never saw TESS, is a strong, falsifiable test.

Astrometry alone cannot tell which side of the sky the object is on, so each orbit has TWO possible transit times
per cycle (conjunctions A and B, half a turn apart in true anomaly). Both are checked; neither is preferred.

Steps (all frozen in the prereg files, `transit_check` block):
 1. Monte Carlo (n_draws) over Thiele-Innes, parallax, period, t_periastron, eccentricity and host mass
    -> separation at each conjunction, impact parameter b = r cos(i) / R*, transit if |b| < 1 + Rp/R*
    (Rp = 1 Jupiter radius for both searches). P_geo = fraction of draws that transit (per conjunction).
 2. Only orbits with P_geo >= p_geo_min at either conjunction go on. Conjunction times in the TESS era
    (2018-07-25 to today): central 95% interval of the drawn times = the window; windows wider than max_window_d dropped.
 3. TESS light curves (lccache: tess-spoc, then qlp), TIC from a 3" MAST cone with |Tmag - G| < 2.0, exactly one (else unmeasured).
    Detrend: running median over detrend_d days. Box search inside each window, durations 0.5/1/2 x predicted T14.
 4. Null, identical code: the same search on the flipped light curve inside the window, and on n_null randomly placed
    windows of the same length elsewhere in the same sectors (real and flipped). Lead = real SNR >= snr_min AND above
    every null SNR AND >= 3 in-dip points. Empty / missing light curve inside the window = unmeasured, never 'no dip'.
 5. A lead goes to the Transit Trials single-dip vetting unchanged (toolkit freeze: nothing in tools/transit changes).
"""
import json, os, sys
import numpy as np
import wobble_gates as W

RJ_RSUN = 0.10045
AU_RSUN = 215.032
TESS_START_BTJD = 1325.0            # 2018-07-25 (sector 1 start), BTJD = BJD - 2457000
J2010_BJD = 2455197.5               # Gaia DR3/DR4 t_periastron is in days from J2010.0

TC = dict(n_draws=4000, p_geo_min=0.01, max_window_d=30.0, rp_rjup=1.0, detrend_d=1.0, n_null=200, snr_min=7.0,
          tic_radius_arcsec=3.0, tic_dmag=2.0)   # Tmag is up to ~1.3 mag brighter than G for M dwarfs


def radius_star(s):
    """Host radius (Rsun): FLAME radius if given; else main-sequence R ~ M^0.8 (R = M below 0.6 Msun)."""
    r = W._n(s.get('radius_flame'))
    if np.isfinite(r) and r > 0:
        return r
    m, _, _ = W.m1_estimate(s, W.V_GP)
    if not np.isfinite(m):
        return np.nan
    return m if m < 0.6 else m ** 0.8


def _true_to_time(nu, e, P):
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    return np.mod(M, 2 * np.pi) / (2 * np.pi) * P


def windows(s, mass, now_btjd, tc=TC, seed=2):
    """Returns dict with P_geo per conjunction and a list of windows (btjd_lo, btjd_hi, conj, cycle, t14_h, P_geo)."""
    ks = ('a_thiele_innes', 'b_thiele_innes', 'f_thiele_innes', 'g_thiele_innes')
    need = [s.get(k) for k in ks] + [s.get(k + '_error') for k in ks] + \
           [s.get(k) for k in ('period', 'period_error', 'parallax', 'parallax_error', 't_periastron', 't_periastron_error',
                               'eccentricity')]
    R = radius_star(s); m1 = W._n(mass.get('m1')); m2 = W._n(mass.get('med'))
    if not W._ok(*need, R, m1, m2):
        return dict(status='unmeasured', reason='orbit, time of periastron, star radius or mass missing')
    rs = np.random.default_rng(seed); n = tc['n_draws']
    T = [rs.normal(W._n(s[k]), W._n(s[k + '_error']), n) for k in ks]
    P = rs.normal(W._n(s['period']), W._n(s['period_error']), n)
    tp = rs.normal(W._n(s['t_periastron']), W._n(s['t_periastron_error']), n)
    e = np.clip(rs.normal(W._n(s['eccentricity']), W._n(s.get('eccentricity_error')) if W._ok(s.get('eccentricity_error')) else 0, n), 0, 0.95)
    M1 = rs.normal(m1, W._n(mass.get('m1')) * 0.1, n)
    a0, inc, w, _ = W.campbell(*T)
    a_rel = ((M1 + m2 / W.MJ_PER_MSUN) * (P / W.YR) ** 2) ** (1 / 3) * AU_RSUN          # Rsun
    k = tc['rp_rjup'] * RJ_RSUN / R
    out = dict(status='measured', R_star=R, conj={})
    for name, nu in (('A', np.pi / 2 - w), ('B', 3 * np.pi / 2 - w)):
        r = a_rel * (1 - e ** 2) / (1 + e * np.cos(nu))
        b = r * np.cos(inc) / R
        tr = np.abs(b) < 1 + k
        pg = float(np.mean(tr))
        t_off = _true_to_time(nu, e, P)                                    # days after periastron
        t14 = P / np.pi * np.arcsin(np.clip(R / r * np.sqrt(np.clip((1 + k) ** 2 - b ** 2, 0, None)), 0, 1)) * \
            np.sqrt(1 - e ** 2) / (1 + e * np.cos(nu)) * 24
        wins = []
        if pg >= tc['p_geo_min']:
            t0 = J2010_BJD + tp + t_off - 2457000.0                       # BTJD of the conjunction after periastron
            pm = W._n(s['period'])
            n_lo = int(np.floor((TESS_START_BTJD - np.median(t0)) / pm)) - 1
            n_hi = int(np.ceil((now_btjd - np.median(t0)) / pm)) + 1
            for cyc in range(n_lo, n_hi + 1):
                tt = t0 + cyc * P
                lo, hi = np.percentile(tt, [2.5, 97.5])
                if hi < TESS_START_BTJD or lo > now_btjd or hi - lo > tc['max_window_d']:
                    continue
                wins.append(dict(btjd_lo=float(lo), btjd_hi=float(hi), conj=name, cycle=cyc,
                                 t14_h=float(np.median(t14[tr])) if tr.any() else np.nan, P_geo=pg))
        out['conj'][name] = dict(P_geo=pg, windows=wins)
    return out


def _detrend(t, f, width):
    o = np.argsort(t); t, f = t[o], f[o]
    m = np.empty_like(f)
    j0 = 0; j1 = 0
    for i in range(len(t)):
        while t[j0] < t[i] - width / 2:
            j0 += 1
        while j1 < len(t) and t[j1] <= t[i] + width / 2:
            j1 += 1
        m[i] = np.median(f[j0:j1])
    return t, f / m


def _box_max(t, f, lo, hi, durs):
    """Largest box SNR inside [lo, hi]; SNR = (1 - mean_in) / sigma * sqrt(n_in), sigma robust from outside the box."""
    sel = (t >= lo - 1) & (t <= hi + 1)
    if ((t >= lo) & (t <= hi)).sum() < 10:
        return np.nan, None
    t, f = t[sel], f[sel]
    sig = 1.4826 * np.median(np.abs(f - np.median(f)))
    best, at = -np.inf, None
    for d in durs:
        step = max(d / 4, 2 / 1440)
        for c in np.arange(lo, hi + step, step):
            m = np.abs(t - c) <= d / 2
            if m.sum() < 3:
                continue
            snr = (1 - np.mean(f[m])) / sig * np.sqrt(m.sum())
            if snr > best:
                best, at = snr, dict(center=float(c), dur_d=float(d), n_in=int(m.sum()), depth=float(1 - np.mean(f[m])))
    return (best if np.isfinite(best) else np.nan), at


def dip_check(t, f, win, tc=TC, seed=3):
    """One window. t (BTJD), f (normalised flux), win from windows(). Returns dict(status, snr, null_max, lead, at)."""
    t = np.asarray(t, float); f = np.asarray(f, float)
    g = np.isfinite(t) & np.isfinite(f)
    t, f = t[g], f[g]
    if len(t) < 100:
        return dict(status='unmeasured', reason='light curve empty or too short')
    t, f = _detrend(t, f, tc['detrend_d'])
    lo, hi = win['btjd_lo'], win['btjd_hi']
    if ((t >= lo) & (t <= hi)).sum() < 10:
        return dict(status='unmeasured', reason='no TESS data inside the window')
    t14 = win['t14_h'] / 24 if np.isfinite(win['t14_h']) else 0.25
    durs = [0.5 * t14, t14, 2 * t14]
    snr, at = _box_max(t, f, lo, hi, durs)
    flip = 2 - f
    nulls = [_box_max(t, flip, lo, hi, durs)[0]]
    rs = np.random.default_rng(seed); L = hi - lo
    span = [(a, b) for a, b in _segments(t) if b - a > L]
    for _ in range(tc['n_null']):
        if not span:
            break
        a, b = span[rs.integers(len(span))]
        x = rs.uniform(a, b - L)
        if x < hi and x + L > lo:
            continue
        nulls += [_box_max(t, f, x, x + L, durs)[0], _box_max(t, flip, x, x + L, durs)[0]]
    nulls = [v for v in nulls if np.isfinite(v)]
    if not nulls or not np.isfinite(snr):
        return dict(status='unmeasured', reason='null run empty')
    nm = float(np.max(nulls))
    lead = bool(snr >= tc['snr_min'] and snr > nm and at is not None and at['n_in'] >= 3)
    return dict(status='measured', snr=float(snr), null_max=nm, n_null=len(nulls), lead=lead, at=at)


def _segments(t, gap=1.0):
    br = np.where(np.diff(t) > gap)[0]
    starts = np.r_[0, br + 1]; ends = np.r_[br, len(t) - 1]
    return [(t[a], t[b]) for a, b in zip(starts, ends)]


def tic_for(ra, dec, G):
    """TIC id of the Gaia star: MAST TIC cone (3"), |Tmag - G| < 2.0, exactly one match; else None (unmeasured)."""
    import urllib.request, urllib.parse
    req = {"service": "Mast.Catalogs.Tic.Cone", "format": "json",
           "params": {"ra": float(ra), "dec": float(dec), "radius": TC['tic_radius_arcsec'] / 3600}}
    body = urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',
                                  data=urllib.parse.urlencode({'request': json.dumps(req)}).encode()), timeout=120).read()
    out = json.loads(body)
    if out.get('status') != 'COMPLETE':
        return None
    rows = [r for r in out.get('data', []) if r.get('Tmag') is not None and abs(float(r['Tmag']) - float(G)) < TC['tic_dmag']]
    return int(rows[0]['ID']) if len(rows) == 1 else None


def lightcurve(tic):
    """(t, f, source) from the shared cache: tess-spoc first, then qlp. Raises on outage (caller records unmeasured)."""
    sys.path.insert(0, '/mnt/project-files/shared-data')
    import lccache as lc
    for src in ('tess-spoc', 'qlp'):
        try:
            d = lc.lightcurve(tic, src)
        except Exception:
            continue
        g = d.good()
        col = 'pdcsap_flux' if 'pdcsap_flux' in g else ('kspsap_flux' if 'kspsap_flux' in g else 'sap_flux')
        t, f = np.asarray(g['time'], float), np.asarray(g[col], float)
        ok = np.isfinite(t) & np.isfinite(f)
        if ok.sum() > 100:
            return t[ok], f[ok] / np.nanmedian(f[ok]), src
    return None, None, None
