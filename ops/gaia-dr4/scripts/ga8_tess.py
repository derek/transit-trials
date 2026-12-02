"""GA8 for Gaia DR4 Search 1: does TESS show the dip Gaia found, at one of the periods Gaia allows?

Rule: ga8/ga8_v1.yaml (frozen 2026-12-01, before DR4). Self-test: scripts/test_ga8_tess.py.
Known answers on DR3 Gaia transit candidates: scripts/ga8_known_answers.py -> ga8/known_answers_v1.csv.

How it works, per survivor of GA0-GA7:
1. TESS light curve: TESS-SPOC, else QLP (KSPSAP flux, DET_FLUX where KSPSAP is missing), else our own from
   15x15-pixel TESScut cutouts with the TTS-0041 recipe (3x3 aperture, faint-half background > 4 px out).
2. DIPLO's periodic.prep cleans it (keeping dips deeper than 20 sigma, see clean()), once as it is and once upside
   down (same call, so both are treated alike).
3. A box search only within +-0.5% of each Gaia-allowed period (Gaia's top 10 peaks, each times 1, 2, 1/2, 3, 1/3).
4. Per star: best SNR (real and upside-down) and, at every allowed period, the 3-sigma depth limit.
5. Verdict (decide()): 'pass' = seen (SNR >= 7.1, above every upside-down SNR in the run that passes the same event
   check (stars worse upside down than right-way-up set aside, see run_cutoff()), >= own upside-down SNR + 3, and the dip is in most single crossings: median crossing depth >= half the
   folded depth over >= 3 crossings, and its depth is at least a quarter of the depth Gaia saw diluted by the TIC
   contamination ratio, taken as 3 when TIC has none); 'fail' = ruled out (at every allowed period, TESS's 3-sigma limit is below a quarter of the depth
   Gaia saw, diluted by the TIC contamination ratio); anything else, including no data, is 'unmeasured'.
An unmeasured GA8 can never let a star through (fail-closed, like gaia_gates.evaluate).

Usage (release day, after GA0-GA7):
    import ga8_tess as g8
    rows = [g8.measure(tic, periods, gaia_depth, dur_expected, contratio) for ...]   # one per survivor
    cut = g8.run_cutoff(rows)
    verdicts = [g8.decide(r, cut) for r in rows]
Record each verdict under test gaia_gates.GA8_TEST ('gaia_lc.ga8_independent'); 'unmeasured' rows say why.
"""
import os, sys, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RULE_FILE = os.path.join(HERE, '..', 'ga8', 'ga8_v1.yaml')
RULE_SHA256 = '37cfc8304b16ebe048dfb506f7ad74e46d713fc15d396ee845cf6dd02afe01a2'

# The numbers below are ga8_v1.yaml's. check_rule_file() makes sure the file is the frozen one.
HARM = [1, 2, 0.5, 3, 1 / 3]
N_PEAKS = 10
WINDOW = 0.005
STEP = 0.1
DUR_X = [0.5, 0.7, 1.0, 1.4, 2.0]
DUR_FLOOR = 1 / 24
DUR_CAP = 0.9 / 4
SNR_FLOOR = 7.1
OWN_NULL_MARGIN = 3.0
LIMIT_SIGMA = 3.0
RULED_OUT_FRAC = 0.25
MIN_GOOD = 100
EV_MIN_PTS = 3          # a TESS event counts when its window holds >= 3 cleaned points
EV_MIN_N = 3            # at least 3 such events
EV_MEDIAN_FRAC = 0.5
DEPTH_MIN_FRAC = 0.25   # a seen dip must be at least a quarter of the expected TESS depth
CR_IF_MISSING = 3.0     # contamination ratio assumed for that depth check when TIC has none (up to 4x dilution)    # the median event depth must be >= half the folded depth
TESSCUT_SIZE = 15


def check_rule_file():
    h = hashlib.sha256(open(RULE_FILE, 'rb').read()).hexdigest()
    if h != RULE_SHA256:
        raise RuntimeError('ga8_v1.yaml changed since it was frozen (sha256 %s)' % h)
    return h


def _n(x):
    try:
        x = float(x)
    except Exception:
        return np.nan
    return x


# ---------------------------------------------------------------- light curves
def tesscut_lightcurve(tic, cuts=None):
    """TTS-0041 s05_tesscut.py photometry, unchanged, in DIPLO's light-curve layout. cuts: {sector: fits path}."""
    from astropy.io import fits
    from transit import data
    if cuts is None:
        cuts = data.lc.tesscut(int(tic), size=TESSCUT_SIZE, workers=8)
    if not cuts:
        raise data.Unavailable('no TESScut cutouts')
    T, F, Q, B, X, Y, S = [], [], [], [], [], [], []
    for s, p in sorted(cuts.items()):
        try:
            with fits.open(p) as h:
                d = h[1].data
                t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
        except Exception:
            continue                                    # a broken file is a missing sector, never a flat one
        if fl.ndim != 3 or fl.shape[1] < TESSCUT_SIZE:
            continue
        n = fl.shape[1]; c = n // 2
        yy, xx = np.mgrid[:n, :n]
        with np.errstate(all='ignore'):
            med = np.nanmedian(fl, axis=0)
        sub = med[c - 1:c + 2, c - 1:c + 2]
        if not np.isfinite(sub).any():
            continue                                    # all-blank cutout (TESScut sometimes returns zeros/NaN)
        j = np.unravel_index(np.nanargmax(sub), sub.shape); cy, cx = c - 1 + j[0], c - 1 + j[1]
        ap = (abs(yy - cy) <= 1) & (abs(xx - cx) <= 1)
        far = np.hypot(yy - c, xx - c) > 4
        bkpix = far & (med <= np.nanmedian(med[far]))
        with np.errstate(all='ignore'):
            bk = np.nanmedian(fl[:, bkpix], axis=1)
            f = np.nansum(fl[:, ap], axis=1) - bk * ap.sum()
            w = np.clip(fl[:, ap] - bk[:, None], 0, None); ws = w.sum(1)
            cxs = (w * xx[ap]).sum(1) / ws; cys = (w * yy[ap]).sum(1) / ws
        f[~np.isfinite(f) | (np.nansum(np.isfinite(fl[:, ap]), axis=1) == 0)] = np.nan
        T.append(t); F.append(f); Q.append(q); B.append(bk); X.append(cxs); Y.append(cys); S.append(np.full(len(t), s))
    if not T:
        raise data.Unavailable('TESScut photometry failed on every sector')

    class _B(dict):
        meta = {}
    b = _B(time=np.concatenate(T), pdcsap_flux=np.concatenate(F), pdcsap_flux_err=np.full(sum(map(len, T)), np.nan),
           quality=np.concatenate(Q), sap_bkg=np.concatenate(B), mom_centr1=np.concatenate(X),
           mom_centr2=np.concatenate(Y), sector=np.concatenate(S))
    for k in ('pdcsap_flux',):
        v = b[k]; v[v <= 0] = np.nan                       # a negative background-subtracted flux is unusable
    return data.from_bundle(b)


def qlp_lightcurve(tic):
    from transit import data
    try:
        d = data.lc.lightcurve(int(tic), 'qlp')
    except data.lc.FetchError as e:
        raise data.Unavailable(f'archive error: {e}') from e
    if d is None or len(d.get('time', [])) == 0:
        raise data.Unavailable('no QLP light curve')
    n = len(d['time'])
    f = np.asarray(d['kspsap_flux'], float) if 'kspsap_flux' in d else np.full(n, np.nan)
    e = np.asarray(d['kspsap_flux_err'], float) if 'kspsap_flux_err' in d else np.full(n, np.nan)
    if 'det_flux' in d:                                    # QLP sector 91+ files carry DET_FLUX instead
        m = ~np.isfinite(f)
        f[m] = np.asarray(d['det_flux'], float)[m]
        if 'det_flux_err' in d:
            e[m] = np.asarray(d['det_flux_err'], float)[m]

    class _B(dict):
        meta = {}
    b = _B(time=d['time'], sector=d['sector'], pdcsap_flux=f, pdcsap_flux_err=e, quality=d['quality'],
           sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y'])
    b.meta = getattr(d, 'meta', {})
    return data.from_bundle(b)


def load_any(tic, order=('tess-spoc', 'qlp', 'tesscut15')):
    """(L, source) from the first source that loads; raises data.Unavailable with every reason if none does."""
    from transit import data
    why = []
    for src in order:
        try:
            if src == 'tess-spoc':
                return data.load(int(tic), 'tess-spoc'), src
            if src == 'qlp':
                return qlp_lightcurve(tic), src
            if src == 'tesscut15':
                return tesscut_lightcurve(tic), src
        except data.Unavailable as e:
            why.append('%s: %s' % (src, e))
        except Exception as e:                            # network or file error: unmeasured, never flat
            why.append('%s: %r' % (src, e))
    raise data.Unavailable('; '.join(why) or 'no source')


# ---------------------------------------------------------------- cleaning
_CLEAN = None
_CLIP_LINE = 'keep = (fl < 1 + 4 * sd) & (fl > 1 - 20 * sd)'


def clean(L, invert=False, star=None):
    """DIPLO's periodic.prep (the pinned version, read from the installed package), with ONE change: points more
    than 20 sigma DOWN are kept. DIPLO drops them as wild points; GA8 looks for the deep dips of giant planets and
    eclipses, which on bright stars are 20-40 sigma deep (known-answer run 1 Dec: prep removed every in-transit
    point of TIC 367366318). Flares up are still clipped, real and upside-down alike. Fails loudly if the pinned
    prep no longer has the line this replaces."""
    global _CLEAN
    if _CLEAN is None:
        import inspect, textwrap
        from transit import periodic
        src = textwrap.dedent(inspect.getsource(periodic.prep))
        if src.count(_CLIP_LINE) != 1:
            raise RuntimeError('DIPLO prep changed: GA8 clean() must be re-checked against the new version')
        src = src.replace(_CLIP_LINE, 'keep = (fl < 1 + 4 * sd)').replace('def prep(', 'def _ga8_prep(', 1)
        ns = dict(vars(periodic))
        exec(compile(src, '<ga8 clean>', 'exec'), ns)
        _CLEAN = ns['_ga8_prep']
    return _CLEAN(L, invert=invert, star=star)


# ---------------------------------------------------------------- the check itself
def allowed_periods(peaks):
    """Gaia's top peaks (periods in days, best first), each with its harmonics; duplicates within 0.1% dropped."""
    out = []
    for P in list(peaks)[:N_PEAKS]:
        P = _n(P)
        if not P > 0:
            continue
        for m in HARM:
            q = P * m
            if all(abs(q / r - 1) > 0.001 for r in out):
                out.append(q)
    return out


def bls_near(t, f, sd, P, dur):
    from astropy.timeseries import BoxLeastSquares
    B = t.max() - t.min()
    step = STEP * dur * P / max(B, P)
    Ps = np.arange(P * (1 - WINDOW), P * (1 + WINDOW) + step / 2, step)
    durs = np.clip(np.array(DUR_X) * dur, DUR_FLOOR, DUR_CAP * P)
    durs = np.unique(durs[durs < Ps.min()])
    r = BoxLeastSquares(t, f, dy=np.full(len(t), sd)).power(Ps, durs, objective='snr', oversample=20)
    snr = np.nan_to_num(np.asarray(r.depth_snr, float), nan=-np.inf)
    j = int(np.argmax(snr))
    return dict(P=float(r.period[j]), t0=float(r.transit_time[j]), dur_d=float(r.duration[j]),
                depth=float(r.depth[j]), depth_err=float(r.depth_err[j]), snr=float(r.depth_snr[j]),
                n_trials=int(len(Ps) * len(durs)))


def events(t, f, P, t0, dur, depth):
    """Every TESS crossing at (P, t0) with data: is the dip in most of them? A strong dip at another period
    lines up with a few crossings at a wrong period and gives a high folded SNR there; this catches it."""
    base = float(np.median(f))
    n0 = int(np.floor((t.min() - t0) / P)); n1 = int(np.ceil((t.max() - t0) / P))
    d = []
    for n in range(n0, n1 + 1):
        m = np.abs(t - (t0 + n * P)) < dur / 2
        if m.sum() >= EV_MIN_PTS:
            d.append(base - float(np.mean(f[m])))
    med = float(np.median(d)) if d else np.nan
    ok = len(d) >= EV_MIN_N and depth > 0 and med >= EV_MEDIAN_FRAC * depth
    return dict(n_events=len(d), median_event_depth=med, events_ok=bool(ok))


def measure_lc(L, star, peaks, gaia_depth, dur_expected, contratio):
    """Pure part of measure(): a loaded light curve in, one result dict out (no network)."""
    from transit import periodic, data
    out = dict(gaia_depth=_n(gaia_depth), contratio=_n(contratio), dur_expected=_n(dur_expected))
    Ps = allowed_periods(peaks)
    out['n_periods'] = len(Ps)
    if not Ps:
        out['why'] = 'no Gaia period given'; return out
    dur = _n(dur_expected)
    if not dur > 0:
        out['why'] = 'no expected duration'; return out
    for inv in (False, True):
        pre = 'null_' if inv else ''
        try:
            t, f, sd, meta = clean(L, invert=inv, star=star)
        except data.Unavailable as e:
            out['why'] = 'prep: %s' % e; return out
        if len(t) < MIN_GOOD or not np.isfinite(sd) or sd <= 0:
            out['why'] = 'too few good points'; return out
        best = None; limits = []
        for P in Ps:
            r = bls_near(t, f, sd, P, min(dur, DUR_CAP * P))
            lim = (r['depth'] if r['depth'] > 0 else 0.0) + LIMIT_SIGMA * r['depth_err']
            limits.append(lim)
            if best is None or r['snr'] > best['snr']:
                best = dict(r, P_allowed=P)
        best.update(events(t, f, best['P'], best['t0'], best['dur_d'], best['depth']))
        for k, v in best.items():
            out[pre + k] = v
        if not inv:
            out['limits'] = limits
            out['n_pts'] = int(len(t)); out['sd'] = float(sd); out['baseline_d'] = float(t.max() - t.min())
    return out


def measure(tic, peaks, gaia_depth, dur_expected, contratio, star=None, L=None, source=None):
    """Load TESS for one star and measure it (real and upside-down). Never raises: failures go in 'why'."""
    from transit import data
    out = dict(tic=int(tic), source=source)
    try:
        if L is None:
            L, out['source'] = load_any(tic)
        if star is None:
            try:
                star = data.star(int(tic), gaia=False)
            except Exception:
                star = {}
        out.update(measure_lc(L, star, peaks, gaia_depth, dur_expected, contratio))
    except data.Unavailable as e:
        out['why'] = 'no TESS light curve: %s' % e
    except Exception as e:
        out['why'] = 'error: %r' % (e,)
    return out


def run_cutoff(rows):
    """Highest upside-down SNR in this run, floored at SNR_FLOOR, counting only upside-down signals that
    (a) pass the same event check a real signal must pass, and (b) come from a star whose upside-down SNR is not
    above its own right-way-up SNR. Such a star is dominated by brightenings or broken data; the own-null rule in
    decide() already stops it from passing, so it does not set the bar for every other star either.
    (ga8_v1, motivated_by TIC 341299943: in the DR3 known-answer run its TESScut light curve scored 338 upside
    down and, with a plain maximum, would have blocked every known planet.)"""
    nulls = []
    for r in rows:
        x, y = _n(r.get('null_snr')), _n(r.get('snr'))
        if r.get('null_events_ok') is True and np.isfinite(x) and np.isfinite(y) and x <= y:
            nulls.append(x)
    return max([SNR_FLOOR] + nulls)


def decide(r, cutoff):
    """('pass' | 'fail' | 'unmeasured', reason). Fail-closed: anything missing is 'unmeasured'."""
    snr, nsnr = _n(r.get('snr')), _n(r.get('null_snr'))
    cutoff = _n(cutoff)
    if not (np.isfinite(snr) and np.isfinite(nsnr)):
        return 'unmeasured', r.get('why') or 'not measured'
    if not (np.isfinite(cutoff) and cutoff >= SNR_FLOOR):
        return 'unmeasured', 'no valid run cutoff'
    gd0, cr0 = _n(r.get('gaia_depth')), _n(r.get('contratio'))
    cr_seen = cr0 if (np.isfinite(cr0) and cr0 >= 0) else CR_IF_MISSING
    deep_enough = gd0 > 0 and _n(r.get('depth')) >= DEPTH_MIN_FRAC * gd0 / (1 + cr_seen)
    if snr >= cutoff and snr >= nsnr + OWN_NULL_MARGIN and r.get('events_ok') is True and deep_enough:
        return 'pass', 'TESS sees a dip at %.5f d, SNR %.1f (run cutoff %.1f, own upside-down %.1f)' % (
            r['P'], snr, cutoff, nsnr)
    gd, cr = _n(r.get('gaia_depth')), _n(r.get('contratio'))
    lims = r.get('limits') or []
    if not (gd > 0):
        return 'unmeasured', 'no Gaia depth'
    if not (np.isfinite(cr) and cr >= 0):
        return 'unmeasured', 'not seen; TIC contamination ratio missing, so dilution unknown'
    expected = gd / (1 + cr)
    lims = [_n(x) for x in lims]
    if lims and all(np.isfinite(x) for x in lims) and max(lims) < RULED_OUT_FRAC * expected:
        return 'fail', 'TESS rules out the dip: 3-sigma limit %.0f ppm < 1/4 of the expected %.0f ppm at all %d periods' % (
            max(lims) * 1e6, expected * 1e6, len(lims))
    return 'unmeasured', 'not seen, and TESS is not deep enough to rule it out at every allowed period'
