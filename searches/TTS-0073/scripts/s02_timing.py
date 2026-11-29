"""True period, eclipse timing and the Gaia-orbit timing test for one TTS-0071 lead.

    python3 s02_timing.py <TIC>         -> data/timing/<TIC>.json (+ .npz with every eclipse time)

Steps (PROCESS_GUIDE step 8, timing code imported from searches/TTS-0060/scripts/etv2.py, not copied):
 1. light curve: TESS-SPOC full-frame + SPOC 2-minute through lccache; a sector with 2-minute data uses it.
 2. period check at the search period (etv2.period_check: odd/even > 5 sigma and 10% -> double; equal
    phase-0 and phase-0.5 dips with a separate dip at P/2 -> halve). Then the second eclipse searched over the
    whole phase at the adopted period (an oval orbit puts it away from phase 0.5).
 3. every main (and, if seen, second) eclipse timed with a template fit centred on its own previous time.
 4. Gaia test: eclipse times = zero points (main, second) + period x cycle + c x delay_A(t), where delay_A is
    the light-travel delay Gaia DR3's orbit predicts if the eclipsing pair is the star Gaia sees wobbling
    (scripts/orbit.py). c = +1 (or more, for a photocentre orbit): hypothesis A; c = -M1/M2: the pair is Gaia's
    faint companion (B); c = 0: the eclipses are not on Gaia's orbit (C, e.g. a star in the background).
    Errors scaled so the best fit has chi2r = 1 (never shrunk).
 5. noise ceiling and injection (same code path as the real eclipses): the star's own eclipse template copied
    into its own light curve at up to 12 quiet phases at a constant period (no delay) and timed; the fitted c
    of these fakes is the noise floor. A real c counts only if |c| > 5 x the largest fake |c| AND > 5 sigma.
    The same fakes are planted again with c = 1 (the Gaia-predicted delay) and must come back near 1, or the
    test has no power (then unmeasured).
 6. shape rule (added after the first star, TIC 54041318, before any other star was run): the fit has three
    numbers that matter between sectors (zero point, period, c), and the eclipse times within one sector barely
    constrain a 170-960-day curve. With 3 sectors any bend fits, so 'follows Gaia's orbit' also needs at least
    5 sectors with timed eclipses; with fewer, a significant c is reported as 'consistent with Gaia's orbit
    (too few sectors to test its shape)'.
"""
import os, sys, json, warnings
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'searches/TTS-0060/scripts'))
warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
from transit import data
import etv2, orbit
D = os.path.join(HERE, '..', 'data')
NFAKE, RULE = 12, 5.0


def local_norm(t, f, tc, half):
    """etv2.local_norm, made to work at 10- and 30-minute cadence (changed after the first full run of all 14,
    which showed every TESS-SPOC full-frame sector of 2018-2022 silently dropped: etv2 asks for 20 points
    outside the eclipse within 3 half-widths, which a 10- or 30-minute light curve cannot give for a
    1-2 hour eclipse). Window = 3 half-widths or half-width + 6 cadences, whichever is wider; at least
    6 points outside the eclipse. Same for real and planted eclipses."""
    near = np.abs(t - tc) < 3 * half + 0.5
    cad = np.median(np.diff(t[near])) if near.sum() > 3 else 2 / 1440
    W = max(3 * half, half + 6 * cad)
    w = np.abs(t - tc) < W
    oot = w & (np.abs(t - tc) > 1.2 * half)
    if oot.sum() < 6: return None
    p = np.polyfit(t[oot] - tc, f[oot], 1)
    return w, f / np.polyval(p, t - tc)


etv2.local_norm = local_norm


def tesscut_phot(tic, path, rap=2.0, rbg=5.0):
    """simple aperture light curve from a cached TESScut cut-out (lccache.tesscut): pixels within rap of the
    target's position (Gaia DR3 moved by proper motion), minus the median of pixels beyond rbg. Used only for
    sectors with no SPOC light curve; the pixel test (s03) checks that the eclipses are on the target."""
    from astropy.io import fits
    from astropy.wcs import WCS
    import lccache as lc
    g = lc.gaia_for_tic(int(tic))
    h = fits.open(path); d = h[1].data; w = WCS(h[2].header)
    t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
    yr = 2000 + (np.nanmean(t) + 2457000 - 2451545) / 365.25 - 2016.0
    ra = g['ra'] + np.nan_to_num(g.get('pmra') or 0) * yr / 3.6e6 / np.cos(np.radians(g['dec']))
    de = g['dec'] + np.nan_to_num(g.get('pmdec') or 0) * yr / 3.6e6
    px, py = w.world_to_pixel_values(ra, de)
    yy, xx = np.mgrid[:fl.shape[1], :fl.shape[2]]
    r = np.hypot(xx - px, yy - py)
    ap, bg = r < rap, r > rbg
    ok = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fl[:, ap]), axis=1)
    f = np.nansum(fl[:, ap], 1) - ap.sum() * np.nanmedian(fl[:, bg], 1)
    ok &= np.isfinite(f) & (f > 0)
    t, f = t[ok], f[ok]
    if len(t) < 200: return None
    f = f / np.median(f)
    e = np.full(len(t), 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2))
    return t, f, e


def lightcurve(tic, use_tesscut=True):
    """(t, f, e, s, cadence_min per point, sources) with 2-minute data preferred sector by sector, then TESS-SPOC
    full-frame light curves, then (sectors with neither) our own aperture photometry on TESScut cut-outs."""
    parts, src = [], {}
    L2 = None
    for name in ('spoc2min', 'tess-spoc'):
        try:
            L = data.load(tic, name)
        except data.Unavailable as ex:
            src[name] = f'unavailable: {ex}'[:120]; continue
        g = data.good(L) & np.isfinite(L['e']) & (L['e'] > 0)
        secs = sorted(set(np.unique(L['s'][g]).tolist()))
        if name == 'tess-spoc' and L2 is not None:
            secs = [x for x in secs if x not in L2]
        for x in secs:
            k = g & (L['s'] == x)
            if k.sum() < 200: continue
            parts.append((L['t'][k], L['f'][k], L['e'][k], L['s'][k], np.full(k.sum(), 1440 * np.median(np.diff(L['t'][k])))))
        src[name] = secs
        if name == 'spoc2min': L2 = set(secs)
    if use_tesscut:
        import lccache as lc
        have = set(L2 or []) | set(src.get('tess-spoc', []) if isinstance(src.get('tess-spoc'), list) else [])
        try:
            cuts = lc.tesscut(int(tic))
        except Exception as ex:
            cuts = {}; src['tesscut'] = f'unavailable: {ex}'[:120]
        added = []
        for sc, path in sorted(cuts.items()):
            if int(sc) in have: continue
            r = tesscut_phot(tic, path)
            if r is None: continue
            tt, ff, ee = r
            parts.append((tt, ff, ee, np.full(len(tt), int(sc)), np.full(len(tt), 1440 * np.median(np.diff(tt)))))
            added.append(int(sc))
        if cuts: src['tesscut'] = added
    if not parts: return None
    t, f, e, s, c = map(np.concatenate, zip(*parts))
    o = np.argsort(t)
    return t[o], f[o], e[o], s[o].astype(int), c[o], src


def vet_row(tic, P):
    for line in open(os.path.join(ROOT, 'searches/TTS-0071/data/triage.jsonl')):
        d = json.loads(line)
        if d['tic'] != tic or d['invert']: continue
        best = min((r for r in d['rows'] if 'vet' in r), key=lambda r: abs(r['vet']['P'] - P))
        return best['vet']


def gaia_pred(sid, orbits='gaia_orbits.csv'):
    O = pd.read_csv(os.path.join(D, orbits))
    O = O[O.source_id == sid]
    # a spectroscopic solution fixes the sign of the delay; prefer it, keep the other for reference
    order = {'AstroSpectroSB1': 0, 'SB1': 1, 'Orbital': 2}
    rows = sorted([r for _, r in O.iterrows() if r.nss_solution_type in order], key=lambda r: order[r.nss_solution_type])
    return [orbit.prediction(r) for r in rows]


def times(t, f, e, s, P, t0, half):
    r = etv2.time_eclipse(t, f, e, s, P, t0, half)
    if r is None: return None
    out, good = r['out'], r['good']
    return dict(k=out[good, 0], T=out[good, 1], sT=out[good, 2], n_all=len(out), n_good=int(good.sum()), eph=r['eph'].tolist())


def gaia_fit(ecl, pr, Pb):
    """least squares in (zero point main, zero point second, period, c) on every eclipse time."""
    T = np.concatenate([x['T'] for x in ecl]); sT = np.concatenate([x['sT'] for x in ecl])
    k = np.concatenate([x['k'] + (0.5 if i else 0) for i, x in enumerate(ecl)])
    sec = np.concatenate([np.full(len(x['T']), i) for i, x in enumerate(ecl)])
    cols = [np.ones_like(T) * (sec == 0), k]
    if len(ecl) > 1: cols.insert(1, (sec == 1).astype(float))
    X0 = np.vstack(cols).T
    dA = orbit.delay(T, pr) / 86400.0
    X1 = np.column_stack([X0, dA])
    w = 1 / sT
    c0, *_ = np.linalg.lstsq(X0 * w[:, None], T * w, rcond=None); r0 = T - X0 @ c0; chi0 = float(np.sum((r0 * w) ** 2))
    c1, *_ = np.linalg.lstsq(X1 * w[:, None], T * w, rcond=None); r1 = T - X1 @ c1; chi1 = float(np.sum((r1 * w) ** 2))
    dof = len(T) - X1.shape[1]
    scale = np.sqrt(max(chi1 / max(dof, 1), 1.0))
    cov = np.linalg.pinv((X1 * w[:, None]).T @ (X1 * w[:, None])) * scale ** 2
    return dict(c=float(c1[-1]), c_err=float(np.sqrt(cov[-1, -1])), chi2_line=chi0, chi2_gaia=chi1, n=len(T), dof=dof,
                err_scale=float(scale), rms_line_min=float(np.std(r0) * 1440), rms_gaia_min=float(np.std(r1) * 1440),
                predicted_ptp_min=float(np.ptp(dA) * 1440), span_d=float(T.max() - T.min()),
                orbit_phase_coverage=float(np.ptp(((T - pr['tp']) / pr['P']) % 1)) if len(T) > 1 else 0.0,
                n_orbit_phase_bins=int(len(np.unique(np.floor(((T - pr['tp']) / pr['P']) % 1 * 10))))), (T, r0, r1, sec)


def plant(t, f, tpl, P, tfirst, half, shift_fn):
    """multiply the star's own eclipse shape into its light curve at tfirst + nP (+ shift_fn(t) days)."""
    tx, ty = tpl
    n = np.round((t - tfirst) / P)
    c = tfirst + n * P
    c = c + shift_fn(c)
    y = np.interp(t - c, tx, ty, left=1.0, right=1.0)
    return f * y


def main(tic, given=None, orbits='gaia_orbits.csv'):
    """given = dict(P, t0, dur_h, depth, source_id) for a star outside the lead list (the sign check, s04)."""
    if given is None:
        Ld = pd.read_csv(os.path.join(D, 'leads.csv')).set_index('tic')
        lead = Ld.loc[tic]
        V = vet_row(tic, lead.P)
    else:
        lead = pd.Series(dict(source_id=given['source_id'])); V = given
    lcv = lightcurve(tic)
    res = dict(tic=tic, source_id=int(lead.source_id), search_P=float(V['P']), search_t0=float(V['t0']), dur_h=float(V['dur_h']))
    if lcv is None:
        res['unmeasured'] = 'no light curve'; return res
    t, f, e, s, cad, src = lcv
    res.update(sources=src, sectors=sorted(set(s.tolist())), n_points=int(len(t)))
    P, t0 = V['P'], V['t0']
    half = 1.1 * V['dur_h'] / 48
    pc = etv2.period_check(t, f, P, t0, half)
    res['period_check'] = {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in pc.items()}
    if pc['decision'] == 'double':
        Pt = 2 * P
        da = etv2.box_depth(t, f, Pt, t0, half)[0]; db = etv2.box_depth(t, f, Pt, t0 + P, half)[0]
        tp_ = t0 if da >= db else t0 + P
    elif pc['decision'] == 'halve':
        Pt, tp_ = P / 2, t0
    else:
        Pt, tp_ = P, t0
    # refine the period on the whole baseline before timing (the search period drifts by more than an eclipse
    # width over 2-8 years, and the timing windows only re-centre by a fraction of the eclipse): box depth on a
    # fine grid of +-3 'drift widths' (one width = eclipse half-width / number of cycles), then the epoch.
    ncyc = max((t.max() - t.min()) / Pt, 1)
    step = half / ncyc / 4
    grid = Pt + step * np.arange(-12 * 4, 12 * 4 + 1)
    dep = [etv2.box_depth(t, f, q, tp_, half)[0] for q in grid]
    Pr = float(grid[int(np.nanargmax(dep))])
    tg = tp_ + np.linspace(-0.5, 0.5, 41) * half
    tp_ = float(tg[int(np.nanargmax([etv2.box_depth(t, f, Pr, x, half)[0] for x in tg]))])
    res.update(P_before_refine=float(Pt), P_refine_step=float(step), P_refine_edge=bool(np.nanargmax(dep) in (0, len(grid) - 1)))
    Pt = Pr
    res['P_true'] = float(Pt)
    dprim = etv2.box_depth(t, f, Pt, tp_, half)
    sp, sd, ssnr = etv2.find_secondary(t, f, Pt, tp_, half)
    res.update(primary_depth=float(dprim[0]), primary_depth_err=float(dprim[1]),
               secondary_phase=float(sp), secondary_depth=float(sd), secondary_snr=float(ssnr))
    # smooth out-of-eclipse light (ellipsoidal = cos 4 pi phase, reflection/beaming = 2 pi): information only
    ph = etv2.phase(t, Pt, tp_)
    oot = (np.minimum(ph, 1 - ph) * Pt > 2 * half) & (np.abs(((ph - sp + 0.5) % 1 - 0.5) * Pt) > 2 * half)
    X = np.column_stack([np.ones(oot.sum())] + [fn(2 * np.pi * h * ph[oot]) for h in (1, 2) for fn in (np.cos, np.sin)])
    cc, *_ = np.linalg.lstsq(X, f[oot], rcond=None)
    res['oot_wave_ppm'] = dict(cos1=float(cc[1] * 1e6), sin1=float(cc[2] * 1e6), cos2=float(cc[3] * 1e6), sin2=float(cc[4] * 1e6))
    ecl = []
    pt = times(t, f, e, s, Pt, tp_, half)
    if pt is None or len(pt['T']) < 6:
        res['unmeasured'] = 'fewer than 6 main eclipses could be timed'; return res
    ecl.append(pt)
    if ssnr > 10 and np.isfinite(sp):
        st_ = times(t, f, e, s, Pt, tp_ + sp * Pt, half)
        if st_ is not None and len(st_['T']) >= 6: ecl.append(st_)
    res['n_main'] = pt['n_good']; res['n_second'] = ecl[1]['n_good'] if len(ecl) > 1 else 0
    res['timing_err_median_min'] = float(np.median(pt['sT']) * 1440)
    preds = gaia_pred(int(lead.source_id), orbits)
    res['gaia'] = []
    for pr in preds:
        g, (T, r0, r1, sec) = gaia_fit(ecl, pr, Pt)
        g.update({k: pr[k] for k in ('type', 'P', 'e', 'w', 'A_s', 'sign_known', 'what')})
        res['gaia'].append(g)
    pr = preds[0]
    # noise ceiling + injection: own eclipse template planted at quiet phases
    tl = etv2.time_eclipse(t, f, e, s, Pt, tp_, half)
    tpl = (tl['tpl'][0], tl['tpl'][1])
    busy = [0.0] + ([sp] if len(ecl) > 1 else [])
    hw = 3 * half / Pt
    cands = [p for p in np.linspace(0, 1, 48, endpoint=False) if all(min(abs(p - b) % 1, 1 - abs(p - b) % 1) > hw for b in busy)]
    pick = cands[::max(1, len(cands) // NFAKE)][:NFAKE] if cands else []
    fakes, inj = [], []
    for p in pick:
        tf = tp_ + p * Pt
        # the real eclipses stay in the light curve; the fake ones sit between them
        for mode, out in ((0.0, fakes), (1.0, inj)):
            ff = plant(t, f, tpl, Pt, tf, half, lambda c: mode * orbit.delay(c, pr) / 86400.0)
            x = times(t, ff, e, s, Pt, tf, half)
            if x is None or len(x['T']) < 6: continue
            gg, _ = gaia_fit([x], pr, Pt)
            out.append(dict(phase=float(p), c=gg['c'], c_err=gg['c_err'], n=gg['n']))
    res['fakes'] = fakes; res['injected_c1'] = inj
    g0 = res['gaia'][0]
    nsec = len(set(s[np.searchsorted(t, x)] if np.searchsorted(t, x) < len(t) else s[-1] for e_ in ecl for x in e_['T']))
    res['n_sectors_timed'] = int(nsec)
    if len(fakes) < 3 or len(inj) < 3:
        verdict, why = 'unmeasured', f'only {len(fakes)} fake sets could be timed (no quiet room in the orbit)'
    else:
        cmax = max(abs(x['c']) for x in fakes)
        rec = np.median([x['c'] for x in inj])
        res.update(fake_c_max=float(cmax), injected_c1_recovered_median=float(rec))
        if abs(rec - 1) > 0.3:
            verdict, why = 'unmeasured', f'planted Gaia-sized delays came back at c = {rec:.2f}, not 1: no power'
        elif abs(g0['c']) > RULE * cmax and abs(g0['c']) > RULE * g0['c_err'] and nsec < 5:
            verdict, why = 'consistent_few_sectors', f"c = {g0['c']:.2f} +- {g0['c_err']:.2f}, fakes up to {cmax:.2f}, but only {nsec} sectors timed: shape not tested"
        elif abs(g0['c']) > RULE * cmax and abs(g0['c']) > RULE * g0['c_err']:
            verdict, why = 'follows_gaia_orbit', f"c = {g0['c']:.2f} +- {g0['c_err']:.2f}, fakes up to {cmax:.2f}"
        elif abs(g0['c']) < 3 * g0['c_err'] and 3 * g0['c_err'] < 0.5:
            verdict, why = 'not_on_gaia_orbit', f"c = {g0['c']:.2f} +- {g0['c_err']:.2f}: the eclipses do not follow Gaia's orbit"
        else:
            verdict, why = 'undecided', f"c = {g0['c']:.2f} +- {g0['c_err']:.2f}, fakes up to {cmax:.2f}"
    res.update(gaia_timing=verdict, gaia_timing_why=why)
    os.makedirs(os.path.join(D, 'timing'), exist_ok=True)
    np.savez(os.path.join(D, 'timing' if given is None else 'sign_check', f'{tic}.npz'), **{f'{n}_{k}': x[k] for n, x in zip(('main', 'second'), ecl) for k in ('k', 'T', 'sT')})
    return res


if __name__ == '__main__':
    tic = int(sys.argv[1])
    r = main(tic)
    os.makedirs(os.path.join(D, 'timing'), exist_ok=True)
    json.dump(r, open(os.path.join(D, 'timing', f'{tic}.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    print(json.dumps({k: v for k, v in r.items() if k not in ('fakes', 'injected_c1')}, indent=1, default=str)[:4000])
