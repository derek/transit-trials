"""Validation scorecard: the "never get worse" check.

In plain words: a fixed set of tests with known right answers (real known planets, fake planets planted in
light curves, upside-down light curves that can only give false alarms, settled TOIs). Every metric has a
direction (more is better, or fewer is better). A change may only keep or improve every number; any number
that gets worse blocks the pull request. The frozen best-so-far numbers are in tests/scorecard_baseline.json.

Two tiers:
  fast  every pull request, in CI, no downloads (~3 min): replays the current gates on the frozen measurements
        of real TOIs and of the upside-down null, scores the Gaia vetting gates on the settled-TOI answer key,
        and runs the full search -> vetting -> gates chain on synthetic light curves.
  deep  before opening a testing-flow pull request (AGENTS.md), and weekly in CI: re-runs the real search on
        real light curves (24 known TOIs, upside-down null stars, fake planets planted in real light curves).

  python3 tools/scorecard.py                     # fast tier, compare with the baseline, exit 1 if anything is worse
  python3 tools/scorecard.py --deep              # deep tier too (downloads through lccache; about 2.5-3 hours on 4 cores)
  python3 tools/scorecard.py --deep --markdown   # before/after table to paste into the PR body
  python3 tools/scorecard.py --update-baseline   # write the new numbers; refused unless nothing is worse

The baseline only ever moves up: tests/test_scorecard.py also checks that the committed baseline is no worse
than the one on origin/main, so a pull request can't lower the bar by editing the file. The one exception is a
trade-off Derek accepted himself, listed in tests/scorecard_tradeoffs.json (metric, from, to, decision): only that
exact step down is allowed (first used for DIPLO 0.8.0, 6 Dec 2026).
"""
import argparse, glob, gzip, json, os, re, sys, time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import gates  # noqa: E402

BASELINE = os.path.join(ROOT, 'tests', 'scorecard_baseline.json')
TV = os.path.join(ROOT, 'searches', 'TTS-0013', 'data')
TOI_RECOVERY = os.path.join(TV, 'toi_recovery.csv')
NULL500 = os.path.join(TV, 'null500.csv')
LONG_TOIS = os.path.join(ROOT, 'searches', 'TTS-0053', 'data', 'long_tois.csv')
# Known planets the toolkit had trouble with (added 29 Nov 2026): 16 confirmed planets around young (11-400 Myr), spotted
# stars, and pi Men c and TOI-1718 b, confirmed planets the flatness gate (v6) ruled out in long light curves. Frozen list: add rows with a
# new baseline, never remove one.
HARD_KNOWN = os.path.join(ROOT, 'tests', 'data', 'hard_known_planets.csv')
# Confirmed planets on stars with two or more confirmed planets (added 7 Dec 2026, before DIPLO's Peel is graded):
# 30 stars the project had already used (none in a blind set or the fresh scorecard), every NASA CP/KP TOI on them.
# How the list was drawn: tests/data/multi_planet_tois.README.md. Frozen list: add rows with a new baseline, never remove one.
MULTI_PLANETS = os.path.join(ROOT, 'tests', 'data', 'multi_planet_tois.csv')
PERIOD_TOL = 0.003
DEEP_N = 40          # settled planets, and as many settled false positives, the deep tests are run on (deep_tests_* lines)
KNOWN_GATES = ('G0b_known', 'G0b_tce')     # "already known" is not a quality judgement; ignored for known answers

# metric -> (tier, direction, plain-language description). +1: more is better; -1: fewer is better.
METRICS = {
    'toi_signals_pass':     ('fast', +1, 'known TOIs whose recorded signal passes every quality gate (of 24)'),
    'null_false_alarms':    ('fast', -1, 'upside-down null signals (500 stars) that pass every gate: false alarms'),
    'answer_key_planets_kept': ('fast', +1, 'settled planets the Gaia vetting gates keep (answer key)'),
    'answer_key_fps_caught':   ('fast', +1, 'settled false positives the Gaia vetting gates catch (answer key)'),
    'syn_planets_found':    ('fast', +1, 'synthetic planted planets the search finds'),
    'syn_planets_pass':     ('fast', +1, 'synthetic planted planets found AND passing every gate'),
    'syn_false_alarms':     ('fast', -1, 'synthetic signals passing every gate that are not a planted planet'),
    'cbp_planets_pass':     ('fast', +1, 'synthetic circumbinary planets (dips up to a day early or late) found AND passing every gate'),
    'cbp_false_alarms':     ('fast', -1, 'synthetic eclipsing binaries: signals passing every gate that are not a planted planet'),
    'pooled_null_false_alarms': ('fast', -1, 'upside-down signals from six searches on stars the cutoffs were NOT set on (906 stars) that pass every gate'),
    'small_planets_kept':   ('fast', +1, 'settled small TOI planets (answer key, development half) passing every quality gate'),
    'small_fps_caught':     ('fast', +1, 'settled small-TOI false positives (answer key, development half) rejected by a quality gate'),
    'single_null_false_alarms': ('fast', -1, 'single dips: upside-down bumps from six searches (14,932 stars) passing every gate and the cutoff'),
    'single_fakes_pass':    ('fast', +1, 'single dips: fake lone dips planted in K dwarfs (1,600 in four slices, 2-6 Earth radii) passing every gate and the cutoff'),
    'deep_toi_found':       ('deep', +1, 'known TOIs the real search finds again (of 24)'),
    'deep_toi_pass':        ('deep', +1, 'known TOIs found AND passing every quality gate'),
    'deep_null_false_alarms': ('deep', -1, 'upside-down real light curves: signals passing every gate'),
    'deep_inject_found':    ('deep', +1, 'fake planets planted in real light curves that the search finds'),
    'deep_inject_pass':     ('deep', +1, 'planted fakes found AND passing every gate'),
    'deep_long_toi_found':  ('deep', +1, 'known 20-200 day TOIs (49, each with >= 3 dips in our data) the real search finds'),
    'deep_long_toi_pass':   ('deep', +1, 'known 20-200 day TOIs found AND passing every quality gate'),
    'deep_long_inject_found': ('deep', +1, 'fake 20-200 day planets (40, >= 3 dips, S/N 10-25) planted in real light curves, found'),
    'deep_long_inject_pass':  ('deep', +1, 'planted 20-200 day fakes found AND passing every gate'),
    'deep_phys_inject_found': ('deep', +1, 'realistic fakes (40: limb-darkened, off-centre and grazing crossings, 1-4 Earth radii) planted in real light curves, found'),
    'deep_phys_inject_pass':  ('deep', +1, 'realistic fakes found AND passing every gate'),
    'deep_young_found':     ('deep', +1, 'confirmed planets around young, spotted stars (16, tests/data/hard_known_planets.csv) the real search finds'),
    'deep_young_pass':      ('deep', +1, 'confirmed young-star planets found AND passing every quality gate'),
    'deep_must_pass':       ('deep', +1, 'confirmed planets that must be found and pass every quality gate (pi Men c, TOI-1718 b)'),
    # Derek, 6 Dec 2026: accuracy evidence should rest on professionally confirmed planets, not on TOIs that are still
    # unconfirmed candidates. The same runs as deep_toi_* and deep_long_toi_*, counted for the TOIs NASA lists as
    # confirmed (CP) or known (KP) planets only: 11 of the 24 and 9 of the 49. No new star and no new download.
    # Stars with several confirmed planets (7 Dec 2026): a weaker planet is searched for and tested next to a stronger
    # one's dips. Set before DIPLO's Peel (test each weaker signal with the stronger ones taken out) is graded.
    'deep_multi_found':     ('deep', +1, 'confirmed planets on stars with 2+ confirmed planets (MULTI_N on 30 stars, tests/data/multi_planet_tois.csv) the real search finds'),
    'deep_multi_pass':      ('deep', +1, 'confirmed planets on multi-planet stars found AND passing every quality gate'),
    'deep_multi_weaker_pass': ('deep', +1, 'the same, leaving out the planet with the deepest dips on each star (MULTI_W planets): the ones tested next to a stronger signal'),
    'deep_confirmed_found': ('deep', +1, 'confirmed (CP/KP) planets among the known TOIs (20 of 73) the real search finds again'),
    'deep_confirmed_pass':  ('deep', +1, 'confirmed (CP/KP) planets among the known TOIs found AND passing every quality gate'),
    # DIPLO's deep tests (pipeline.deep_periodic: star density, fit shape, pixels, own photometry, LEO-Vetter, hold-out, Gaia
    # flags; no TRICERATOPS, which is slow and random) on settled small TOIs of the development half of the answer key, at
    # the recorded signal. Added 9 Dec 2026: every other line above judges a signal with the quick gates, so a change to a
    # deep_tests_vN file (Spotlight, Silhouette, Referee) could not move any number and passed "nothing worse" by default.
    # REPORT ONLY until the run-to-run noise is measured (REPORT_ONLY below): shown in the table, never worse, never in the baseline.
    'deep_tests_planets_kept':   ('deep', +1, 'settled small confirmed planets (CP/KP; 40 of the answer key, development half) that survive the deep tests (no TRICERATOPS)'),
    'deep_tests_fps_ruled_out':  ('deep', +1, 'settled small false positives (TFOPWG FP; 40 of the answer key, development half) the deep tests rule out'),
}

# Metrics shown in the table but not yet counted by the never-get-worse rule. A report-only line is never "WORSE", is
# never written to tests/scorecard_baseline.json, and so can't block anything. To make one gating: measure its noise on
# two runs of main, remove it from this tuple and record it with --update-baseline in the same pull request.
REPORT_ONLY = ('deep_tests_planets_kept', 'deep_tests_fps_ruled_out')


# How many trials each count is out of, where that is fixed: used only to print a 95% range next to the count.
DENOM = {'toi_signals_pass': 24, 'deep_toi_found': 24, 'deep_toi_pass': 24, 'deep_inject_found': 60, 'deep_inject_pass': 60,
         'deep_long_toi_found': 49, 'deep_long_toi_pass': 49, 'deep_long_inject_found': 40, 'deep_long_inject_pass': 40,
         'deep_phys_inject_found': 40, 'deep_phys_inject_pass': 40, 'deep_young_found': 16, 'deep_young_pass': 16, 'deep_must_pass': 2,
         'deep_confirmed_found': 20, 'deep_confirmed_pass': 20, 'syn_planets_found': 15, 'syn_planets_pass': 15,
         'null_false_alarms': 500, 'deep_null_false_alarms': 100, 'pooled_null_false_alarms': 906,
         'single_fakes_pass': 1600, 'deep_tests_planets_kept': DEEP_N, 'deep_tests_fps_ruled_out': DEEP_N}


def _multi():
    """The multi-planet list: [{toi, tic, P, weaker}], weaker = not the deepest listed dip on its star."""
    import csv
    return [dict(toi=r['toi'], tic=int(r['tic']), P=float(r['period']), weaker=r['weaker'] == '1')
            for r in csv.DictReader(open(MULTI_PLANETS))]


def multi_metrics(multi, by_tic):
    """deep_multi_* from one search result per star (by_tic). Returns (metrics, stars that could not be measured)."""
    m = dict(deep_multi_found=0, deep_multi_pass=0, deep_multi_weaker_pass=0)
    for t in multi:
        r = by_tic[t['tic']]
        if 'error' in r:
            continue
        hits = [s for s in r['signals'] if _match(s['P'], t['P'])]
        ok = any(s['ok'] for s in hits)
        m['deep_multi_found'] += bool(hits); m['deep_multi_pass'] += ok; m['deep_multi_weaker_pass'] += ok and t['weaker']
    return m, sum('error' in by_tic[x] for x in {t['tic'] for t in multi})


if os.path.exists(MULTI_PLANETS):
    DENOM.update(deep_multi_found=len(_multi()), deep_multi_pass=len(_multi()),
                 deep_multi_weaker_pass=sum(t['weaker'] for t in _multi()))
    for _k in ('deep_multi_found', 'deep_multi_pass', 'deep_multi_weaker_pass'):
        METRICS[_k] = METRICS[_k][:2] + (METRICS[_k][2].replace('MULTI_N', str(DENOM['deep_multi_found']))
                                         .replace('MULTI_W', str(DENOM['deep_multi_weaker_pass'])),)

# Upside-down results of searches run on stars the frozen cutoffs were NOT derived from (the 500-star calibration
# null and its re-runs are left out on purpose). Frozen list: add a search with a new baseline, never edit old ones.
POOLED_NULL = ['TTS-0014', 'TTS-0017', 'TTS-0018',
               'TTS-0019', 'TTS-0022', 'TTS-0021']
SMALL_KEY = os.path.join(ROOT, 'searches', 'TTS-0055', 'data', 'answer_key_small.jsonl.gz')


def wilson(k, n, z=1.96):
    """95% range for k successes in n trials (Wilson score interval), as (low, high) fractions."""
    if not n:
        return (float('nan'), float('nan'))
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, c - h), min(1.0, c + h))


def dev_half(tic):
    """True for the development half of an answer key, False for the locked half. Split by a hash of the TIC
    number (the same rule as the vetting-test study), so it never depends on what the star turned out to be."""
    import hashlib
    return int(hashlib.sha256(str(int(tic)).encode()).hexdigest(), 16) % 2 == 0


def current_single_cal():
    """The newest registered single_transit_gates version (v1 is a text record only and is never scored)."""
    from transit import sgates
    vs = [int(re.search(r'_v(\d+)\.yaml$', p).group(1)) for p in glob.glob(os.path.join(ROOT, 'calibration', 'single_transit_gates_v*.yaml'))]
    return sgates.load(max(v for v in vs if v >= 2))


def single_dips(cal=None):
    """Replay the single-dip gates on the stored measurements (transit.sreplay, from DIPLO)."""
    from transit import sreplay
    cal = cal or current_single_cal()
    D = sreplay.load(os.path.join(ROOT, 'tests', 'data', 'single_dip', 'replay.csv.gz'))   # the package ships no tests/data
    r = sreplay.replay(cal, D)
    return dict(single_null_false_alarms=r['null_false_alarms'], single_fakes_pass=r['fakes_pass']), \
        dict(calibration=f"single_transit_gates_v{cal['version']}", cuts=r['cuts'], fakes_by_size=r['fakes_pass_by_size'],
             real_above_cut=r['real_above_cut'], leave_one_out=sreplay.leave_one_out(cal, D))


CONFIG_ENV = 'TT_SCORECARD_CONFIG'


def cutoff_config():
    """The DIPLO config whose cutoff files are scored: $TT_SCORECARD_CONFIG, else bare 'quick' (10 Dec 2026).

    A bare name is the newest shipped version that is on by default, so a change that ships `default: off` (the exam
    ladder, derek/diplo docs/RELEASING.md) is not scored as if it were switched on. The deep scorecard of a pull
    request that adds such a change sets the variable to the config it adds (for example quick@19), so it is measured
    as it would ship once switched on. None when the installed DIPLO has no config module (every release before
    0.11): then the newest cutoff file in calibration/ is scored, as before."""
    try:
        from transit import config
    except ImportError:
        return None
    return config.load(os.environ.get(CONFIG_ENV) or 'quick')


def _newest(family):
    vs = [int(re.search(r'_v(\d+)\.yaml$', p).group(1)) for p in glob.glob(os.path.join(ROOT, 'calibration', family + '_v*.yaml'))]
    return max(vs)


def current_periodic_cal():
    """The periodic_gates version of the scored config (cutoff_config); the newest file when there is no config."""
    cfg = cutoff_config()
    if cfg is not None:
        name, v = cfg.periodic_cutoffs
        return gates.load(name, v)
    return gates.load('periodic_gates', _newest('periodic_gates'))


def _giant_cal():
    """The newest giant_gates version in calibration/: giant-sized signals are judged with it, as in real searches."""
    global _GIANT
    try:
        return _GIANT
    except NameError:
        cfg = cutoff_config()
        g = cfg.giant_cutoffs if cfg is not None else None
        _GIANT = gates.load(*g) if g else gates.load('giant_gates', _newest('giant_gates'))
        return _GIANT


def quality_pass(V, star, cal):
    """Quality gates (the "already known" gates ignored). Like a real search (docs/PROCESS_GUIDE.md), a signal whose
    size on the target falls in the giant range (giant_gates G3_size, 8-22.4 Earth radii) is judged with the giant
    set instead of the small-planet set; the two sets split signals by size, so none is judged by both (Derek,
    1 Dec 2026: before, a planet measured at its true giant size counted as lost because only the small set was used)."""
    r = gates.evaluate(V, star, [], [], cal)
    size = next((o[2] for o in r.outcomes if o[0] == 'G3_size'), None)
    g = _giant_cal()
    lo, hi = next(x['cut'] for x in g['gates'] if x['id'] == 'G3_size')
    if isinstance(size, (int, float)) and size == size and lo <= size <= hi:
        r = gates.evaluate(V, star, [], [], g)
    return all(o == 'pass' for g_, o, _, _ in r.outcomes if g_ not in KNOWN_GATES), r


def _match(P, Ptrue, ratios=(1,)):
    return any(abs(P / (Ptrue * k) - 1) < PERIOD_TOL for k in ratios)


def _jsonl(path):
    """Stored rows; a companion `<name>.mirror.jsonl.gz` (tools/mirror_fill.py, one line per stored line) adds the
    mirror value that periodic_gates_v9 (G1_mirror) needs to the row's measurements. The stored file is not changed."""
    with gzip.open(path, 'rt') as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    comp = path[:-len('.jsonl.gz')] + '.mirror.jsonl.gz' if path.endswith('.jsonl.gz') else None
    if comp and os.path.exists(comp):
        with gzip.open(comp, 'rt') as fh:
            extra = [json.loads(l) for l in fh if l.strip()]
        if len(extra) != len(rows):
            raise ValueError(f'{comp}: {len(extra)} lines for {len(rows)} stored rows')
        for r, x in zip(rows, extra):
            V = r.get('vet') if 'vet' in r else r.get('V')
            if isinstance(V, dict):
                V.update({k: v for k, v in x.items() if k in ('mirror_sde', 'sde', 'search_mode')})
    return rows


def _tois(path=TOI_RECOVERY):
    import csv
    return [dict(toi=r['toi'], tic=int(r['tic']), P=float(r['period']), group=r.get('group'),
                 disposition=r.get('disposition') or r.get('disp')) for r in csv.DictReader(open(path))]


CONFIRMED = ('CP', 'KP')     # NASA TOI dispositions for a confirmed or already-known planet


def confirmed_metrics(dinfo):
    """deep_confirmed_found / _pass from the per-TOI results the deep tier saves (info['deep']['tois'] and
    ['long_tois']): the same runs, counted only for TOIs whose NASA disposition is CP or KP. A run that failed
    ('error') counts as neither found nor passed (it is already in `unmeasured`)."""
    m = dict(deep_confirmed_found=0, deep_confirmed_pass=0)
    for key, path in (('tois', TOI_RECOVERY), ('long_tois', LONG_TOIS)):
        truth = {t['toi']: t for t in _tois(path)}
        for r in dinfo.get(key, []):
            t = truth.get(str(r.get('toi')))
            if t is None or t['disposition'] not in CONFIRMED or 'error' in r:
                continue
            hits = [s for s in r.get('signals', []) if _match(s['P'], t['P'])]
            m['deep_confirmed_found'] += bool(hits); m['deep_confirmed_pass'] += any(s['ok'] for s in hits)
    return m


def _noise15(L):
    """White noise of 15-minute averages (point-to-point scatter), for planting a fake at a chosen S/N."""
    from transit import data, periodic
    g = data.good(L)
    _, fb, _ = periodic.binlc(L['t'][g], L['f'][g].astype(float), 15 / 1440.)
    d = np.diff(fb)
    return float(1.4826 * np.median(np.abs(d - np.median(d))) / np.sqrt(2))


def long_injections(stars, n, seed=27, pmin=20.0, pmax=200.0, snr=(10.0, 25.0), min_tr=3, max_rp=6.0):
    """Fake planets at pmin-pmax days, each with >= min_tr dips in the good data and a chosen total S/N
    (depth = S/N x 15-min noise / sqrt(15-min points in transit)), duration from the star's density.
    Stars where that depth would mean a body bigger than max_rp Earth radii are skipped (too noisy to be a
    fair planet test). Returns [(tic, (P, t0, dur_h, depth))], deterministic for a seed."""
    from transit import data
    rng = np.random.default_rng(seed)
    out, i = [], 0
    while len(out) < n and i < 10 * len(stars):
        tic = stars[i % len(stars)]; i += 1
        try:
            st = data.star(tic); L = data.load(tic)
        except Exception:
            continue
        R = float(st.get('rad') or np.nan); M = float(st.get('mass') or R)
        if not (R > 0 and M > 0):
            continue
        g = data.good(L); t = L['t'][g]
        sd = _noise15(L)
        for _ in range(10):
            P = float(np.exp(rng.uniform(np.log(pmin), np.log(pmax))))
            dur_h = 13 * (P / 365.25) ** (1 / 3) * (M / R ** 3) ** (-1 / 3) * np.sqrt(1 - rng.uniform(0, 0.8) ** 2)
            for _ in range(20):
                t0 = float(t[0] + rng.uniform(0, P))
                n_ = np.round((t - t0) / P); intr = np.abs(t - t0 - n_ * P) < dur_h / 48
                if len(np.unique(n_[intr])) >= min_tr:
                    break
            else:
                continue
            nb = len(np.unique(np.floor(t[intr] * 96)))           # 15-minute points in transit
            depth = float(rng.uniform(*snr) * sd / np.sqrt(nb))
            if np.sqrt(depth) * R * 109.1 <= max_rp:
                out.append((tic, (P, t0, float(dur_h), depth)))
            break
    return out


def physical_injections(stars, n, seed=41, min_tr=3):
    """Realistic fake planets (inject.physical_draw: 1-4 Earth radii, 1-50 days, impact parameter 0-1, limb-darkened)
    on real stars, each with >= min_tr crossings in the good data. Nothing is tuned to be findable: small and grazing
    ones are meant to be missed, and the count says how many. Returns [(tic, inject.transit kwargs)]."""
    from transit import data, inject
    rng = np.random.default_rng(seed)
    out, i = [], 0
    while len(out) < n and i < 5 * len(stars):
        tic = stars[i % len(stars)]; i += 1
        try:
            st = data.star(tic); L = data.load(tic)
        except Exception:
            continue
        R = float(st.get('rad') or np.nan); M = float(st.get('mass') or R)
        if not (R > 0 and M > 0):
            continue
        t = L['t'][data.good(L)]
        kw, _ = inject.physical_draw(rng, R, M)
        for _ in range(20):
            t0 = float(t[0] + rng.uniform(0, kw['P']))
            n_ = np.round((t - t0) / kw['P'])
            if len(np.unique(n_[np.abs(t - t0 - n_ * kw['P']) < 0.02])) >= min_tr:
                out.append((tic, dict(kw, t0=t0))); break
    return out


# ---------------------------------------------------------------- fast tier: replays of frozen real measurements
def replay_tois(cal):
    rows = _jsonl(os.path.join(TV, 'toi_triage.jsonl.gz'))
    n = 0
    for t in _tois():
        n += any('vet' in r and r['tic'] == t['tic'] and _match(r['vet']['P'], t['P'])
                 and quality_pass(r['vet'], r['star'], cal)[0] for r in rows)
    return n


def replay_null(cal):
    rows = _jsonl(os.path.join(TV, 'periodic_null_triage.jsonl.gz'))
    return sum(1 for r in rows if 'vet' in r and gates.evaluate(r['vet'], r['star'], [], [], cal).verdict == 'PASS')


def replay_pooled_null(cal):
    """Upside-down signals of the POOLED_NULL searches judged with the current gates. Each star's rows go through
    pipeline.candidate_rows, the same rule the real runs use (copies dropped, both scores merged).
    Returns (false alarms, upside-down signals judged)."""
    from transit import pipeline
    fa = n = 0
    for name in POOLED_NULL:
        by_star = {}
        for r in _jsonl(os.path.join(ROOT, 'searches', name, 'data', 'triage_inv.jsonl.gz')):
            if 'vet' in r:
                res = gates.evaluate(r['vet'], r['star'], [], [], cal)
                by_star.setdefault(r['tic'], []).append(dict(r, verdict=res.verdict, outcomes=[list(o) for o in res.outcomes]))
        for rows in by_star.values():
            kept = [rows[i] for i in sorted(range(len(rows)), key=lambda i: -(rows[i]['vet'].get('snr') or 0))]
            for j, r in enumerate(kept):                  # files written before `dup_of` existed: mark copies now
                r['dup_of'] = pipeline.duplicate_of(r['vet'], [k['vet'] for k in kept[:j]])
            c = pipeline.candidate_rows(kept)
            n += len(c); fa += sum(r['verdict'] == 'PASS' for r in c)
    return fa, n


def small_answer_key(cal, locked=False):
    """Settled small TOIs (planets and false positives) measured once at their TOI period and judged with the
    current quality gates. Only the development half counts toward the baseline; the locked half is printed on
    request (--locked) and never used to choose between versions of a gate. A row whose measurement left the TOI
    period (alias_jump: the fit moved to another signal or a multiple) is unmeasured: neither kept nor caught.
    Returns None if the measurements have not been made yet, else dict(kept, n_planets, caught, n_fps)."""
    if not os.path.exists(SMALL_KEY):
        return None
    out = dict(kept=0, n_planets=0, caught=0, n_fps=0)
    for r in _jsonl(SMALL_KEY):
        if 'V' not in r or dev_half(r['tic']) == locked:
            continue
        o = [x for g, x, _, _ in gates.evaluate(r['V'], r['star'], [], [], cal).outcomes if g not in KNOWN_GATES + ('G0_stat',)]
        if r.get('alias_jump'):
            o = ['unmeasured']                                                     # a different signal was measured
        if r['group'] == 'planet':
            out['n_planets'] += 1; out['kept'] += all(x == 'pass' for x in o)      # unmeasured is not "kept"
        else:
            out['n_fps'] += 1; out['caught'] += any(x == 'fail' for x in o)        # unmeasured is not "caught"
    return out


def deep_test_set(n=DEEP_N):
    """The settled TOIs the deep tests are run on: up to n confirmed planets (CP/KP) and n false positives (TFOPWG FP) from the
    development half of the small answer key, each with the signal measured for it (period, first dip, duration, depth).
    The choice is fixed by a hash of the TIC number and the TOI, never by what a star turned out to do, so it can't drift
    toward easy or hard stars. A row whose measurement left the TOI period (alias_jump) is left out: the recorded signal is not
    the TOI. Returns [] if the measurements have not been made. Frozen: change n or the file only with a new baseline."""
    import hashlib
    if not os.path.exists(SMALL_KEY):
        return []
    rows = []
    for r in _jsonl(SMALL_KEY):
        if 'V' not in r or not dev_half(r['tic']) or r.get('alias_jump'):
            continue
        V = r['V']
        if not all(V.get(k) is not None for k in ('P', 't0', 'dur_h', 'depth')):
            continue
        rows.append(dict(group=r['group'], tic=int(r['tic']), toi=str(r['toi']), disposition=r.get('disposition'),
                         V={k: float(V[k]) for k in ('P', 't0', 'dur_h', 'depth')}))
    rows.sort(key=lambda x: hashlib.sha256(f"{x['tic']}:{x['toi']}".encode()).hexdigest())
    out = []
    for g in ('planet', 'fp'):
        out += [x for x in rows if x['group'] == g][:n]
    return out


def deep_test_metrics(items, results):
    """(metrics, details) from the deep-test set and one result per item (_deep_tests_job). A result with an 'error'
    (archive down, step crashed) or a call of 'unmeasured' (a kill test could not be run) is neither kept nor ruled out:
    a planet is kept only when every kill test passed, a false positive is caught only when one failed."""
    m = dict(deep_tests_planets_kept=0, deep_tests_fps_ruled_out=0)
    rows, errors = [], 0
    for it, r in zip(items, results):
        call = 'error' if 'error' in r else r.get('call')
        errors += call == 'error'
        if it['group'] == 'planet':
            m['deep_tests_planets_kept'] += call == 'pass'
        else:
            m['deep_tests_fps_ruled_out'] += call == 'fail'
        rows.append(dict(group=it['group'], toi=it['toi'], tic=it['tic'], call=call, why=(r.get('why') or r.get('error') or '')[:200]))
    return m, dict(rows=rows, errors=errors, not_settled=sum(x['call'] == 'unmeasured' for x in rows))


def answer_key():
    import vetting_gates as vg
    cal = vg.load(max(int(re.search(r'_v(\d+)\.yaml$', p).group(1))
                      for p in glob.glob(os.path.join(ROOT, 'calibration', 'vetting_gates_v*.yaml'))))
    ka = json.load(open(os.path.join(ROOT, 'tests', 'vetting_known_answers.json')))['cases']
    kept = caught = 0
    for c in ka:
        outs = [vg.gaia_eb_neighbour(c['P'], c['depth'], c['target_g'], c['ebs'], cal)[0],
                vg.gaia_rv_scatter(c['gaia'], cal)[0]]
        if c['disposition'] in ('CP', 'KP'):
            kept += all(o == 'pass' for o in outs)          # unmeasured is not "kept"
        else:
            caught += any(o == 'fail' for o in outs)
    return kept, caught


# ---------------------------------------------------------------- fast tier: synthetic end to end
SYN_STAR = dict(rad=0.45, mass=0.45, teff=3500)


def syn_lc(seed, seasons=((0, 54), (365, 419), (730, 784)), sd=1e-3, cad=10 / 1440.):
    """A TESS-like light curve: 27-day sectors with a 1-day gap each, white noise."""
    rng = np.random.default_rng(seed)
    t = np.concatenate([np.arange(a, b, cad) for a, b in seasons]) + 1500
    t = t[(t % 27.0) > 1.0]
    n = len(t)
    s = (1 + (t - 1500) // 27).astype(np.int16)
    return dict(t=t, f=1 + rng.normal(0, sd, n), e=np.full(n, sd), q=np.zeros(n, np.int64), b=np.ones(n),
                c1=np.zeros(n), c2=np.zeros(n), s=s, cam=np.ones(n, np.int16), ccd=np.ones(n, np.int16))


def _box(L, P, t0, dur_h, depth, every=1, phase=0.0):
    """Box-ish dips. every=2 puts the dip only on alternate cycles (for an odd/even binary)."""
    from transit import inject
    if every == 1:
        return inject.periodic(L, P, t0 + phase * P, dur_h, depth)
    return inject.periodic(L, P * every, t0 + phase * P, dur_h, depth)


def syn_cases():
    """(name, kind, builder args). kind 'planet' carries the planted period; others must give no passing signal.
    Frozen: changing this list changes the baseline, so add cases with a new baseline, never edit old ones."""
    C = []
    k = 0
    for P in (1.3, 3.7, 8.2, 14.5, 23.0):
        for depth in (0.004, 0.0015):
            k += 1
            C.append((f'planet P={P} d={depth}', 'planet', dict(seed=100 + k, planets=[(P, 1500.4 + 0.37 * P, None, depth)])))
    # exactly three transits in one 54-day season (the 3-transit bug, fix 1)
    C.append(('3 transits, P=17', 'planet', dict(seed=201, seasons=((0, 54),), planets=[(17.0, 1505.3, None, 0.004)])))
    C.append(('3 transits, P=19.5', 'planet', dict(seed=202, seasons=((0, 54),), planets=[(19.5, 1504.1, None, 0.003)])))
    # exactly three transits spread over two seasons (added with periodic_gates_v5: the one-season cases above
    # also meet the deliberate ">= 2 seasons" rule, so they can't show the 3-transit fix on their own)
    C.append(('3 transits over 2 seasons, P=40', 'planet', dict(seed=203, seasons=((0, 54), (365, 419)), planets=[(40.0, 1503.0, None, 0.004)])))
    C.append(('3 transits over 2 seasons, P=45', 'planet', dict(seed=204, seasons=((0, 54), (365, 419)), planets=[(45.0, 1502.0, None, 0.003)])))
    # a planet on a fast-spinning spotted star (fix 3)
    C.append(('spotted star + planet P=3.1', 'planet', dict(seed=301, planets=[(3.1, 1501.2, None, 0.004)], spots=(0.7, 0.01))))
    # signals that must NOT pass
    for i in range(6):
        C.append((f'noise {i}', 'noise', dict(seed=400 + i)))
    C.append(('red noise', 'noise', dict(seed=410, red=0.0015)))
    C.append(('eclipsing binary, odd/even', 'fake', dict(seed=501, eb=(4.4, 1501.0, 0.008, 0.002))))
    C.append(('eclipsing binary, secondary', 'fake', dict(seed=502, eb2=(5.6, 1502.0, 0.006, 0.003))))
    C.append(('one glitch', 'fake', dict(seed=503, glitch=(1620.3, 0.02, 4.0))))
    C.append(('spotted star, no planet', 'fake', dict(seed=504, spots=(2.3, 0.01))))
    return C


def build_syn(a):
    L = syn_lc(a['seed'], **({'seasons': a['seasons']} if 'seasons' in a else {}))
    rng = np.random.default_rng(a['seed'] + 7)
    t = L['t']
    if 'red' in a:                                     # correlated noise: smoothed random walk
        w = np.cumsum(rng.normal(0, 1, len(t)))
        w = np.convolve(w - np.convolve(w, np.ones(721) / 721, 'same'), np.ones(13) / 13, 'same')
        L['f'] = L['f'] + a['red'] * w / np.std(w)
    if 'spots' in a:
        Pr, amp = a['spots']
        L['f'] = L['f'] * (1 + amp * np.sin(2 * np.pi * t / Pr) + 0.4 * amp * np.sin(4 * np.pi * t / Pr + 1))
    for P, t0, dur, depth in a.get('planets', []):
        L = _box(L, P, t0, dur if dur else _dur(P), depth)
    if 'eb' in a:
        P, t0, d1, d2 = a['eb']
        L = _box(L, P, t0, _dur(P), d1, every=2)
        L = _box(L, P, t0 + P, _dur(P), d2, every=2)
    if 'eb2' in a:
        P, t0, d1, d2 = a['eb2']
        L = _box(L, P, t0, _dur(P), d1)
        L = _box(L, P, t0 + P / 2, _dur(P), d2)
    if 'glitch' in a:
        tc, depth, dur_h = a['glitch']
        from transit import inject
        L = inject.single(L, tc, dur_h, depth)
    return L


def _dur(P, rho=None):
    """Central-transit duration (hours) for SYN_STAR."""
    G = 6.674e-11; Ms, Rs = SYN_STAR['mass'] * 1.989e30, SYN_STAR['rad'] * 6.957e8
    a = (G * Ms * (P * 86400) ** 2 / (4 * np.pi ** 2)) ** (1 / 3)
    return P * 24 / np.pi * np.arcsin(Rs / a)


def run_syn_case(case):
    from transit import periodic, vet
    name, kind, a = case
    cal = current_periodic_cal()
    L = build_syn(a)
    try:
        res = periodic.search(L, SYN_STAR)
    except Exception as e:                              # unmeasured: never a find, never a pass
        return dict(name=name, kind=kind, found=False, passed=False, false_alarms=0, error=repr(e)[:200])
    prepped = periodic.prep(L, star=SYN_STAR)
    truth = [p[0] for p in a.get('planets', [])]
    found = passed = False
    fa = 0
    from transit import pipeline
    sig = [dict(vet=vet.measure(L, SYN_STAR, pk, prepped=prepped)) for pk in res['peaks']]
    for r in sig:
        r['ok'] = quality_pass(r['vet'], SYN_STAR, cal)[0]
    pipeline.mark_duplicates(sig, prepped[0])
    for r in sig:
        V, ok = r['vet'], r['ok']
        hit = any(_match(V['P'], P) for P in truth)
        alias = any(_match(V['P'], P, ratios=gates.ratios(cal)) for P in truth)
        found |= hit
        passed |= hit and ok
        fa += ok and not alias and r['dup_of'] is None    # a copy re-uses a stronger signal's dips: judged with it
    return dict(name=name, kind=kind, found=bool(found), passed=bool(passed), false_alarms=int(fa))


def synthetic(procs=4):
    cases = syn_cases()
    with Pool(procs) as p:
        rows = p.map(run_syn_case, cases)
    pl = [r for r in rows if r['kind'] == 'planet']
    return dict(syn_planets_found=sum(r['found'] for r in pl), syn_planets_pass=sum(r['passed'] for r in pl),
                syn_false_alarms=sum(r['false_alarms'] for r in rows)), rows


# ---------------------------------------------------------------- circumbinary (tools/transit/circumbinary.py)

def current_cbp_cal():
    from transit import circumbinary as cb
    vs = [int(re.search(r'_v(\d+)\.yaml$', p).group(1)) for p in glob.glob(os.path.join(ROOT, 'calibration', 'circumbinary_gates_v*.yaml'))]
    return cb.load_gates(max(vs))


def cbp_lc(seed, Pb, T0=1502.0, days=420, sd=6e-4, cad=10 / 1440., sec_phase=0.5, wave=0.002):
    """A synthetic eclipsing binary: 12% primary and 3% secondary eclipses, an egg-shape wave, white noise."""
    L = syn_lc(seed, seasons=((0, days),), sd=sd, cad=cad)
    t = L['t']
    for phase, depth in ((0.0, 0.12), (sec_phase, 0.03)):
        ph = ((t - T0) / Pb - phase + 0.5) % 1 - 0.5
        L['f'] = L['f'] * (1 - depth * np.clip(1 - np.abs(ph * Pb) / 0.12, 0, 1))
    L['f'] = L['f'] * (1 + wave * np.cos(4 * np.pi * (t - T0) / Pb))
    return L


def cbp_cases():
    """Frozen like syn_cases: add cases with a new baseline, never edit old ones."""
    C = []
    for k, (Pb, Pp, depth, q) in enumerate([(10.3, 57.3, 0.0025, 0.5), (7.1, 44.9, 0.0020, 0.3), (14.6, 94.1, 0.0030, 0.28),
                                              (4.2, 31.7, 0.0015, 0.8), (10.3, 66.3, 0.0012, 0.5)]):
        C.append((f'circumbinary planet Pb={Pb} P={Pp} d={depth}', 'planet', dict(seed=600 + k, Pb=Pb, P=Pp, depth=depth, q=q)))
    C.append(('circumbinary planet, eccentric binary and planet', 'planet',
              dict(seed=610, Pb=10.3, P=57.3, depth=0.0025, q=0.5, ecc_b=0.2, ecc_p=0.06, days=600)))
    for i in range(3):
        C.append((f'binary, no planet {i}', 'noise', dict(seed=620 + i, Pb=(10.3, 4.2, 14.6)[i])))
    C.append(('binary + leftover dips at a fixed binary phase', 'fake', dict(seed=630, Pb=10.3, leftover=(0.31, 5, 0.003))))
    C.append(('binary + one glitch', 'fake', dict(seed=631, Pb=10.3, glitch=(1650.3, 0.01, 6.0))))
    return C


def run_cbp_case(case):
    from transit import circumbinary as cb, inject
    from transit.outcome import all_pass
    name, kind, a = case
    cal = current_cbp_cal()
    T0 = 1502.0
    eb = a.get('ecc_b', 0.0)
    Btrue = cb.Binary(a['Pb'], T0, eb, 2.0 if eb else np.pi / 2)
    L = cbp_lc(a['seed'], a['Pb'], T0, days=a.get('days', 420))
    times = []
    if kind == 'planet':
        L, times = cb.inject(L, Btrue, a['P'], a['depth'], 13.0 * (a['P'] / 365.25) ** (1 / 3.), 1521.3, q=a['q'],
                             ecc_p=a.get('ecc_p', 0.0), omega_p=1.0)
    if 'leftover' in a:
        ph, every, depth = a['leftover']
        k = np.round((L['t'] - T0 - ph * a['Pb']) / (every * a['Pb']))
        L['f'] = L['f'] * (1 - depth * (np.abs(L['t'] - T0 - ph * a['Pb'] - k * every * a['Pb']) < 0.15))
    if 'glitch' in a:
        L = inject.single(L, *a['glitch'][:1], a['glitch'][2], a['glitch'][1])
    try:
        B, _ = cb.binary_from_lightcurve(L, a['Pb'] * 1.001)        # the search measures the binary itself
        res = cb.search(L, B)
    except Exception as e:                                          # unmeasured: never a find, never a pass
        return dict(name=name, kind=kind, found=False, passed=False, false_alarms=0, error=repr(e)[:200])
    found = passed = False
    fa = 0
    for pk in res['peaks']:
        V = cb.vet(res['prepped'], B, pk)
        ok = all_pass(cb.gate(V, cal, known=dict(host=False, tce_periods=[])))
        ev = np.array([e['tc'] for e in V['events']])
        hit = kind == 'planet' and len(ev) >= 3 and np.mean([np.min(np.abs(np.array(times) - x)) < 0.3 for x in ev]) >= 0.6
        found |= bool(hit)
        passed |= bool(hit and ok)
        fa += bool(ok and not hit)
    return dict(name=name, kind=kind, found=bool(found), passed=bool(passed), false_alarms=int(fa))


def circumbinary(procs=4):
    with Pool(procs) as p:
        rows = p.map(run_cbp_case, cbp_cases())
    return dict(cbp_planets_pass=sum(r['passed'] for r in rows if r['kind'] == 'planet'),
                cbp_false_alarms=sum(r['false_alarms'] for r in rows)), rows


def fast(procs=4):
    cal = current_periodic_cal()
    kept, caught = answer_key()
    m = dict(toi_signals_pass=replay_tois(cal), null_false_alarms=replay_null(cal),
             answer_key_planets_kept=kept, answer_key_fps_caught=caught)
    s, rows = synthetic(procs)
    m.update(s)
    c, crows = circumbinary(procs)
    m.update(c)
    m['pooled_null_false_alarms'], n_pooled = replay_pooled_null(cal)
    info = dict(calibration=f"periodic_gates_v{cal['version']}", synthetic=rows, circumbinary=crows,
                pooled_null_signals=n_pooled, denominators=dict(DENOM))
    sm, sinfo = single_dips()
    m.update(sm); info['single_dips'] = sinfo
    key = small_answer_key(cal)
    if key:
        m['small_planets_kept'], m['small_fps_caught'] = key['kept'], key['caught']
        info['denominators'].update(small_planets_kept=key['n_planets'], small_fps_caught=key['n_fps'])
    return m, info


# ---------------------------------------------------------------- deep tier: real light curves (lccache / MAST)
# ---- measuring stage of a deep job, and what is saved from it (9 Dec 2026, derek/diplo "reuse what a change can't touch")
# A deep job = load the star -> MEASURE (search, measure each dip, mark copies) -> JUDGE (compare each dip with the newest
# cutoffs). Judging takes seconds; measuring takes minutes. With SCORECARD_MEASURE_FP set (DIPLO's workflow gives it:
# scripts/measure_fingerprint.py there, a hash of the code measuring can reach), each job's measured dips are saved under
# a name made from a hash of everything measuring depends on: the light curve and star row as actually read, the
# environment switches the cutoff file sets, the job's direction, this stage version and that code fingerprint. A job
# whose hash is already saved (SCORECARD_MEASURE_IN: folders separated by ':') is not measured again: the saved dips are
# judged with today's cutoffs. Dips are judged from their saved form in BOTH cases (measured now, or read back), so the
# two paths cannot differ. Any doubt (no fingerprint, a file that does not read, a key that differs) = measure.
# SCORECARD_MEASURE_VERIFY=1 measures anyway and writes down whether the saved dips and the judged result were the same
# (verify.jsonl in SCORECARD_MEASURE_OUT): used to prove the reuse on past releases, never in the real run.
MEASURE_STAGE_VERSION = 1
MEASURE_FLAGS = ('DIPLO_MIRROR', 'DIPLO_EXACT_MATH', 'DIPLO_KEEP_DEEP_DIPS')    # set from the cutoff file by gates.load


def _hash_value(h, v):
    if isinstance(v, np.ndarray):
        a = np.ascontiguousarray(v)
        h.update(f'nd:{a.dtype.str}:{a.shape}:'.encode()); h.update(a.tobytes())
    elif isinstance(v, dict):
        h.update(b'{')
        for k in sorted(v, key=str):
            h.update(repr(k).encode()); _hash_value(h, v[k])
        h.update(b'}')
    elif isinstance(v, (list, tuple)):
        h.update(f'{type(v).__name__}['.encode())
        for x in v:
            _hash_value(h, x)
        h.update(b']')
    elif isinstance(v, (float, np.floating)):
        h.update(b'f:' + float(v).hex().encode())
    else:
        h.update(f'{type(v).__name__}:{v!r}'.encode())


# What the star row holds that measuring never reads: the Gaia look-up (it can fail or differ between runs; the search and
# the measuring read only the TIC row's size, mass and temperature, and scripts' tests check no measuring code names it).
STAR_NOT_READ = ('gaia', 'gaia_error')
# Labels on a light curve saying where it came from (added by DIPLO's Cadence, 9 Dec 2026: the numbers are the same, the
# labels differ). Measuring reads the numbers; a test in derek/diplo checks periodic.py and vet.py never name these.
LC_NOT_READ = ('source', 'lc_source')


def measure_parts(L, st, invert):
    """{name: short hash} of every input to measuring, kept in the saved file so a miss can be explained."""
    import hashlib

    def one(v):
        h = hashlib.sha256(); _hash_value(h, v); return h.hexdigest()[:10]
    parts = {f'L.{k}': one(v) for k, v in sorted(L.items(), key=lambda kv: str(kv[0])) if k not in LC_NOT_READ}
    parts.update({f'star.{k}': one(v) for k, v in sorted(st.items(), key=lambda kv: str(kv[0])) if k not in STAR_NOT_READ})
    parts['invert'] = str(bool(invert))
    for k in MEASURE_FLAGS:
        parts[f'env.{k}'] = str(os.environ.get(k))
    return parts


def measure_key(L, st, invert, fp, parts=None):
    """The name a job's measured dips are saved under, or None when nothing may be saved or reused (no fingerprint)."""
    if not fp:
        return None
    import hashlib
    parts = parts or measure_parts(L, st, invert)
    h = hashlib.sha256(f'stage{MEASURE_STAGE_VERSION}|{fp}|'.encode())
    for k in sorted(parts):
        h.update(f'{k}={parts[k]}|'.encode())
    return h.hexdigest()[:32]


def _measure_stage(L, st, invert):
    """Search, measure every peak, mark copies: everything before the cutoffs. Returns [{vet, dup_of}]."""
    from transit import pipeline, periodic, vet
    res = periodic.search(L, st, invert=invert)
    prepped = periodic.prep(L, invert=invert, star=st)
    sig = [dict(vet=vet.measure(L, st, pk, prepped=prepped, invert=invert)) for pk in res['peaks']]
    pipeline.mark_duplicates(sig, prepped[0])
    return [dict(vet=d['vet'], dup_of=d['dup_of']) for d in sig]


def _plain(o):
    """numpy values as the plain Python value they are (True stays True, 3 stays 3), for the saved form."""
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f'{type(o).__name__} is not saved')       # never guess: the job is reported not measured


def _saved_form(rows):
    """What goes to disk and what is judged: the rows as plain JSON values (NaN stays NaN)."""
    return json.loads(json.dumps(rows, default=_plain))


def _read_measured(key):
    for d in filter(None, os.environ.get('SCORECARD_MEASURE_IN', '').split(':')):
        r = _read_saved(os.path.join(d, key + '.json'))
        if r and r.get('key') == key and r.get('stage') == MEASURE_STAGE_VERSION and isinstance(r.get('rows'), list):
            return r['rows']
    return None


def _write_measured(key, rows, job=None, parts=None):
    out = os.environ.get('SCORECARD_MEASURE_OUT')
    if not out or not key:
        return
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, key + '.json')
    with open(path + '.tmp', 'w') as fh:
        json.dump(dict(key=key, stage=MEASURE_STAGE_VERSION, job=job, parts=parts, rows=rows), fh, default=_plain)
    os.replace(path + '.tmp', path)


def _judge(rows, st, cal):
    """The cutoffs part: one dict per dip, as a deep job has always returned them."""
    out = []
    for d in rows:
        ok, res = quality_pass(d['vet'], st, cal)
        out.append(dict(P=d['vet']['P'], ok=bool(ok), verdict=res.verdict, dup_of=d['dup_of'],
                        # nonpass: every gate that did not pass (not only the first), for tools/gate_coverage.py (6 Dec 2026)
                        nonpass={g: o for g, o, _, _ in res.outcomes if o != 'pass' and g not in KNOWN_GATES}))
    return out


def current_deep_cal():
    """The deep_tests version of the scored config (cutoff_config); the newest file when there is no config."""
    import yaml
    vs = {int(re.search(r'_v(\d+)\.yaml$', p).group(1)): p for p in glob.glob(os.path.join(ROOT, 'calibration', 'deep_tests_v*.yaml'))}
    v = max(vs)
    cfg = cutoff_config()
    if cfg is not None:
        v = int(re.search(r'_v(\d+)\.yaml$', cfg.deep_cutoffs).group(1))
    cal = yaml.safe_load(open(vs[v]))
    cal.setdefault('version', v)
    return cal


def _deep_tests_job(args):
    """One deep-test job: ('deeptests', tic, V). DIPLO's deep tests at the recorded signal, no TRICERATOPS (as in the sealed
    grades). call: pass / fail / unmeasured from pipeline.overall; any crash is an 'error' (unmeasured, tried again)."""
    _, tic, V = args
    try:
        from transit import pipeline
        checks, det = pipeline.deep_periodic(tic, dict(V), current_deep_cal(), run_triceratops=False)
        call, why = pipeline.overall(checks, current_deep_cal())
        return dict(tic=tic, call=call, why=str(why)[:200], tests={c.test: c.outcome for c in checks})
    except Exception as e:
        return dict(tic=tic, error=repr(e)[:300])


def _deep_search_triage(args):
    if args and args[0] == 'deeptests':
        return _deep_tests_job(args)
    tic, invert, inj = args
    from transit import data, inject  # noqa: F401
    cal = current_periodic_cal()
    try:
        L = data.load(tic); st = data.star(tic)
        if inj and isinstance(inj, dict):             # realistic fake (inject.transit keyword arguments)
            L = inject.transit(L, **inj)
        elif inj:
            L = inject.periodic(L, *inj)
        fp = os.environ.get('SCORECARD_MEASURE_FP')
        parts = measure_parts(L, st, invert) if fp else None
        key = measure_key(L, st, invert, fp, parts)
        job = [tic, bool(invert), inj if inj is None else json.loads(json.dumps(inj, default=_plain))]
        rows = _read_measured(key) if key else None
        if rows is not None and os.environ.get('SCORECARD_MEASURE_VERIFY') == '1':
            fresh = _saved_form(_measure_stage(L, st, invert))
            verify = dict(tic=tic, key=key, same_rows=fresh == rows,
                          same_judged=_judge(fresh, st, cal) == _judge(rows, st, cal))
            out = os.environ.get('SCORECARD_MEASURE_OUT')
            if out:
                os.makedirs(out, exist_ok=True)
                with open(os.path.join(out, f'verify-{key}.json'), 'w') as fh:
                    json.dump(verify, fh)
            rows = fresh
            _write_measured(key, rows, job, parts)
        elif rows is None:
            rows = _saved_form(_measure_stage(L, st, invert))
            _write_measured(key, rows, job, parts)
        else:
            _write_measured(key, rows, job, parts)                # kept for the next run too (it takes only the newest runs' files)
        return dict(tic=tic, signals=_judge(rows, st, cal))
    except Exception as e:
        return dict(tic=tic, error=repr(e)[:300])


def job_key(j):
    """The name a deep job's saved result goes by (the same for every run of the same job)."""
    import hashlib
    return hashlib.sha256(json.dumps(j, sort_keys=True, default=float).encode()).hexdigest()[:24]


def _indexed_job(ij):
    t = time.time()
    r = _deep_search_triage(ij[1])
    return ij[0], r, time.time() - t


def _read_saved(path):
    """A saved job result, or None if there is none or it can't be read. A damaged file (two copies run together
    when parallel slices are collected: diplo PRs 6 Dec 2026, "Extra data") is never trusted: the job is run again,
    which can only reproduce the result, never change it."""
    try:
        with open(path) as fh:
            r = json.load(fh)
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as e:
        print(f'scorecard: ignoring a damaged saved result, running the job again: {os.path.basename(path)} ({e})',
              file=sys.stderr)
        return None
    return r if isinstance(r, dict) else None


def _map_resumable(jobs, procs, resume_dir=None):
    """Pool.map over the deep jobs. With resume_dir, each finished job is written to a file named after the job
    and the code version, and a later run with the same directory picks up where a killed run stopped (cloud
    machines get reset during a 3-hour run). A job that could not be measured is never stored, so it is tried again."""
    if not resume_dir:
        with Pool(procs) as p:
            return p.map(_deep_search_triage, jobs, chunksize=1)
    os.makedirs(resume_dir, exist_ok=True)
    key = job_key
    res, todo, same = [None] * len(jobs), [], {}
    for i, j in enumerate(jobs):
        path = os.path.join(resume_dir, key(j) + '.json')
        saved = _read_saved(path)
        if saved is not None:
            res[i] = saved
        elif key(j) in same:                  # the same job listed twice is run once (its result fills both places)
            same[key(j)].append(i)
        else:
            same[key(j)] = [i]
            todo.append((i, j))
    with Pool(procs) as p:
        for i, r, secs in p.imap_unordered(_indexed_job, todo, chunksize=1):
            for m in same[key(jobs[i])]:
                res[m] = r if m == i else json.loads(json.dumps(r, default=float))     # its own copy
            if 'error' not in r:
                path = os.path.join(resume_dir, key(jobs[i]) + '.json')
                with open(path[:-5] + '.secs', 'w') as fh:        # how long it took: used only to share the jobs fairly
                    fh.write(f'{secs:.1f}')
                with open(path + '.tmp', 'w') as fh:
                    json.dump(r, fh, default=float)
                os.replace(path + '.tmp', path)
    return res


JOB_SECONDS = os.path.join(ROOT, 'tests', 'scorecard_job_seconds.json')


def load_job_seconds(path=None):
    """Measured seconds per deep job (job_key -> seconds), written by --write-costs from the finished slices of an
    earlier scorecard. {} when there is no file: the jobs are then shared round-robin as before."""
    try:
        return json.load(open(path or JOB_SECONDS))
    except (OSError, ValueError):
        return {}


def shard_jobs(jobs, k, n, costs=None):
    """The jobs shard k (0-based) of n runs. Together the n shards cover every job exactly once, whichever way they are
    shared (sharing never changes a number, only which machine runs a job).
    With measured seconds for at least half of the jobs: the slowest are handed out first, each to the slice with the
    least work so far (a job nobody timed counts as the median), so the slices finish together (5 Dec 2026: round-robin
    left them 25 to 48 minutes apart). Otherwise every n-th job, so each shard gets a mix of the cheap and the slow."""
    if not (n >= 1 and 0 <= k < n):
        raise ValueError(f'shard {k}/{n} is not valid')
    costs = load_job_seconds() if costs is None else costs
    try:
        keys = [job_key(j) for j in jobs]
    except TypeError:
        keys = []
    if keys and len(set(keys)) < len(keys):
        # The same job can be listed twice (a star on two TOI lists; an injection whose star could not be looked up
        # becomes a plain search). Each distinct job goes to one slice only: two slices saving the same file made the
        # artifact download write one file twice at once, two copies run together (6 Dec 2026, diplo PR 138: 36 jobs).
        first = {}
        for j, x in zip(jobs, keys):
            first.setdefault(x, j)
        jobs, keys = list(first.values()), list(first)
    known = sorted(float(costs[x]) for x in keys if x in costs)
    if not keys or len(known) * 2 < len(keys):
        return [j for i, j in enumerate(jobs) if i % n == k]
    typical = known[len(known) // 2]
    w = [float(costs.get(x, typical)) for x in keys]
    load, owner = [0.0] * n, {}
    for i in sorted(range(len(jobs)), key=lambda i: (-w[i], i)):
        m = min(range(n), key=lambda m: (load[m], m))
        owner[i] = m; load[m] += w[i]
    return [j for i, j in enumerate(jobs) if owner[i] == k]


def write_costs(resume_dir, out):
    """Collect the seconds each finished job took (the .secs files in resume_dir) into one file."""
    d = {f[:-5]: float(open(os.path.join(resume_dir, f)).read()) for f in sorted(os.listdir(resume_dir)) if f.endswith('.secs')}
    json.dump(d, open(out, 'w'), indent=0, sort_keys=True)
    return len(d)


def _planted_fakes(null, seed, n_inject, n_long, n_phys, plan_file=None):
    """The three lists of planted fakes (injection jobs, long-period injections, realistic injections). Building them
    loads about 140 real light curves one after the other (17 minutes in a GitHub run, 8 Dec 2026), so a run that
    already built them can save them with plan_file and every later step of the same run reads that file instead: the
    same lists, exactly (a job's name is made from its JSON, which a tuple and a list share)."""
    if plan_file and os.path.exists(plan_file):
        d = json.load(open(plan_file))
        return ([(a, b, None if c is None else tuple(c)) for a, b, c in d['inj_jobs']],
                [(a, b, c) for a, b, c in d['long_inj']], [(a, b, c) for a, b, c in d['phys_inj']])
    import csv
    from transit import data
    rng = np.random.default_rng(seed)
    inj_jobs, inj_truth = [], []
    for i in range(n_inject):
        tic = null[i % len(null)]
        P = float(np.exp(rng.uniform(np.log(1.0), np.log(30.0))))
        rp = float(rng.uniform(2.0, 6.0))
        inj_truth.append((tic, P, rp))
    # depth needs the star radius: look it up once (cheap, cached)
    for tic, P, rp in inj_truth:
        try:
            st = data.star(tic); L = data.load(tic)
            depth = (rp * 6371e3 / (st['rad'] * 6.957e8)) ** 2
            t0 = float(L['t'][0] + rng.uniform(0, P))
            inj_jobs.append((tic, False, (P, t0, 2.0, depth)))
        except Exception:
            inj_jobs.append((tic, False, None))
    long_inj = [(tic, False, inj) for tic, inj in long_injections(null[::-1], n_long)]
    phys_inj = [(tic, False, inj) for tic, inj in physical_injections(
        [int(r['tic']) for r in csv.DictReader(open(NULL500))][100:300], n_phys)]
    if plan_file:
        with open(plan_file + '.tmp', 'w') as fh:
            json.dump(dict(inj_jobs=inj_jobs, long_inj=long_inj, phys_inj=phys_inj), fh, default=float)
        os.replace(plan_file + '.tmp', plan_file)
    return inj_jobs, long_inj, phys_inj


def deep(procs=4, n_null=100, n_inject=60, seed=7, n_long=40, n_phys=40, resume_dir=None, shard=None, plan_file=None):
    """Real-star tier. Archive failures are counted as 'unmeasured' (reported, never a pass).
    With shard=(k, n) only that slice of the jobs is run and saved to resume_dir (nothing is scored): the workflow runs
    the n slices on n machines, merges their resume directories, and a normal run then scores from the saved results."""
    import csv
    from transit import data
    cal = current_periodic_cal()
    tois = _tois()
    long_tois = _tois(LONG_TOIS)
    null = [int(r['tic']) for r in csv.DictReader(open(NULL500))][:n_null]
    inj_jobs, long_inj, phys_inj = _planted_fakes(null, seed, n_inject, n_long, n_phys, plan_file)
    hard = _tois(HARD_KNOWN)
    hard_tics = sorted({t['tic'] for t in hard})              # one search per star, however many planets it has
    multi = _multi()
    multi_tics = sorted({t['tic'] for t in multi})            # one search per star, as for the young-star planets
    dset = deep_test_set()                                    # the deep tests on settled TOIs (report only, see REPORT_ONLY)
    jobs = ([(t['tic'], False, None) for t in tois] + [(t, True, None) for t in null] + inj_jobs
            + [(t['tic'], False, None) for t in long_tois] + long_inj + phys_inj + [(t, False, None) for t in hard_tics]
            + [(t, False, None) for t in multi_tics] + [('deeptests', x['tic'], x['V']) for x in dset])
    if shard:
        mine = shard_jobs(jobs, *shard)
        out = _map_resumable(mine, procs, resume_dir)
        return {}, dict(shard=list(shard), jobs=len(mine), unmeasured=sum('error' in r for r in out))
    res = _map_resumable(jobs, procs, resume_dir)
    rdeep = res[len(res) - len(dset):] if dset else []
    res = res[:len(res) - len(dset)]
    rmulti = dict(zip(multi_tics, res[len(res) - len(multi_tics):]))
    res = res[:len(res) - len(multi_tics)]
    rhard = dict(zip(hard_tics, res[len(res) - len(hard_tics):]))
    res = res[:len(res) - len(hard_tics)]
    a, b, c, d = len(tois), len(null), len(inj_jobs), len(long_tois)
    rt, rn, ri = res[:a], res[a:a + b], res[a + b:a + b + c]
    rlt, rli = res[a + b + c:a + b + c + d], res[a + b + c + d:a + b + c + d + len(long_inj)]
    rph = res[a + b + c + d + len(long_inj):]
    m = dict(deep_toi_found=0, deep_toi_pass=0, deep_null_false_alarms=0, deep_inject_found=0, deep_inject_pass=0,
             deep_long_toi_found=0, deep_long_toi_pass=0, deep_long_inject_found=0, deep_long_inject_pass=0,
             deep_phys_inject_found=0, deep_phys_inject_pass=0, deep_young_found=0, deep_young_pass=0, deep_must_pass=0)
    mm, unmeasured = multi_metrics(multi, rmulti)
    m.update(mm)
    dm, dd = deep_test_metrics(dset, rdeep)
    if dset:
        m.update(dm)       # report only: its crashes are listed in info['deep']['deep_tests']['errors'] but do not stop a release
    for t in hard:
        r = rhard[t['tic']]
        if 'error' in r:
            unmeasured += 1; continue
        hits = [s for s in r['signals'] if _match(s['P'], t['P'])]
        if t['group'] == 'young':
            m['deep_young_found'] += bool(hits); m['deep_young_pass'] += any(s['ok'] for s in hits)
        else:
            m['deep_must_pass'] += any(s['ok'] for s in hits)
    for t, r in zip(tois, rt):
        if 'error' in r:
            unmeasured += 1; continue
        hits = [s for s in r['signals'] if _match(s['P'], t['P'])]
        m['deep_toi_found'] += bool(hits); m['deep_toi_pass'] += any(s['ok'] for s in hits)
    for r in rn:
        if 'error' in r:
            unmeasured += 1; continue
        m['deep_null_false_alarms'] += sum(s['ok'] and s.get('dup_of') is None for s in r['signals'])
    for j, r in zip(inj_jobs, ri):
        if 'error' in r or j[2] is None:
            unmeasured += 1; continue
        hits = [s for s in r['signals'] if _match(s['P'], j[2][0])]
        m['deep_inject_found'] += bool(hits); m['deep_inject_pass'] += any(s['ok'] for s in hits)
    for t, r in zip(long_tois, rlt):
        if 'error' in r:
            unmeasured += 1; continue
        hits = [s for s in r['signals'] if _match(s['P'], t['P'])]
        m['deep_long_toi_found'] += bool(hits); m['deep_long_toi_pass'] += any(s['ok'] for s in hits)
    if len(long_inj) < n_long:
        unmeasured += n_long - len(long_inj)
    for j, r in zip(long_inj, rli):
        if 'error' in r:
            unmeasured += 1; continue
        hits = [s for s in r['signals'] if _match(s['P'], j[2][0])]
        m['deep_long_inject_found'] += bool(hits); m['deep_long_inject_pass'] += any(s['ok'] for s in hits)
    if len(phys_inj) < n_phys:
        unmeasured += n_phys - len(phys_inj)
    for j, r in zip(phys_inj, rph):
        if 'error' in r:
            unmeasured += 1; continue
        hits = [s for s in r['signals'] if _match(s['P'], j[2]['P'])]
        m['deep_phys_inject_found'] += bool(hits); m['deep_phys_inject_pass'] += any(s['ok'] for s in hits)
    return m, dict(calibration=f"periodic_gates_v{cal['version']}", n_null=len(null), n_inject=n_inject,
                   n_long_toi=len(long_tois), n_long_inject=len(long_inj),
                   unmeasured=unmeasured, tois=[dict(toi=t['toi'], **r) for t, r in zip(tois, rt)],
                   long_tois=[dict(toi=t['toi'], **r) for t, r in zip(long_tois, rlt)],
                   long_inject=[dict(truth=j[2], **r) for j, r in zip(long_inj, rli)],
                   phys_inject=[dict(truth=j[2], **r) for j, r in zip(phys_inj, rph)],
                   hard_known=[dict(toi=t['toi'], group=t['group'], **rhard[t['tic']]) for t in hard],
                   multi=[dict(toi=t['toi'], weaker=t['weaker'], **rmulti[t['tic']]) for t in multi],
                   deep_tests=dict(dd, results=[dict(x, **r) for x, r in zip(dset, rdeep)]),
                   # kept for tools/gate_coverage.py (which gates catch upside-down signals and planted fakes); not scored here
                   null=[dict(r, tic=t) for t, r in zip(null, rn)],
                   inject=[dict(truth=j[2], **r) for j, r in zip(inj_jobs, ri)])


# ---------------------------------------------------------------- comparison
def compare(cur, base):
    """List of (metric, baseline, current, status). status: better / same / WORSE / unmeasured / new."""
    out = []
    for k, (tier, d, _) in METRICS.items():
        if k not in cur and k not in base:
            continue
        b, c = base.get(k), cur.get(k)
        if c is None:
            out.append((k, b, c, 'not run' if b is None or tier == 'deep' else 'WORSE'))
        elif k in REPORT_ONLY:
            out.append((k, b, c, 'report only'))              # shown, never worse (see REPORT_ONLY)
        elif b is None:
            out.append((k, b, c, 'new'))
        elif (c - b) * d > 0:
            out.append((k, b, c, 'better'))
        elif c == b:
            out.append((k, b, c, 'same'))
        else:
            out.append((k, b, c, 'WORSE'))
    return out


TRADEOFFS = os.path.join(ROOT, 'tests', 'scorecard_tradeoffs.json')


def accepted_tradeoffs():
    """Drops Derek accepted himself (tests/scorecard_tradeoffs.json): {(metric, from, to), ...}. Each entry allows
    exactly one step down, from that value to that value; nothing else may ever go down."""
    if not os.path.exists(TRADEOFFS):
        return set()
    return {(t['metric'], t['from'], t['to']) for t in json.load(open(TRADEOFFS))['tradeoffs']}


def dominates(new, old, accepted=()):
    """True when `new` is no worse than `old` on every metric `old` has (the ratchet rule), apart from a drop listed
    exactly in `accepted` ((metric, from, to) triples, see accepted_tradeoffs())."""
    return all(k in new and ((new[k] - old[k]) * METRICS[k][1] >= 0 or (k, old[k], new[k]) in accepted)
               for k in old if k in METRICS)


def range_text(k, c, denom=None):
    """'58-80%' for a count with a known number of trials, 'under 3.0%' for a zero count, '' when unknown."""
    n = (denom or DENOM).get(k)
    if c is None or not n:
        return ''
    if c == 0:
        return f'under {300 / n:.1f}%'                 # rule of three
    lo, hi = wilson(c, n)
    return f'{100 * lo:.0f}-{100 * hi:.0f}%'


def markdown(rows, denom=None):
    s = ['| Metric | What it counts | Before (baseline) | After | 95% range of "after" | |', '| --- | --- | --- | --- | --- | --- |']
    for k, b, c, st in rows:
        s.append(f"| `{k}` | {METRICS[k][2]} | {b} | {c} | {range_text(k, c, denom)} | {st} |")
    s.append('\nA difference smaller than the 95% range is within chance: say so in the PR instead of calling it a gain or a loss.')
    return '\n'.join(s)


def load_baseline():
    return json.load(open(BASELINE))


PLAN_ENV = 'TT_SCORECARD_LIGHTCURVE_CONFIG'


def use_diplo_lightcurves(ref='quick'):
    """Read every real star as DIPLO's newest quick config does (which light curves, and from which pipelines).

    Since DIPLO's release Cadence a config can read more than the TESS-SPOC full-frame curves (2-minute and QLP
    sectors, docs/CADENCE.md there), through data.plan.for_config. The scorecard calls data.load() itself, so without
    this it would score a release on the old light curves and could not see such a change. With a DIPLO that has no
    for_config (every release before Cadence) this does nothing, so the numbers are exactly the older ones.
    Kept for the whole process; the environment variable carries it to worker processes however they are started."""
    try:
        from transit import data
    except ImportError:
        return None
    make = getattr(getattr(data, 'plan', None), 'for_config', None)
    if make is None:
        return None
    os.environ[PLAN_ENV] = ref
    p = make(ref)
    p.__enter__()
    return p


if os.environ.get(PLAN_ENV):          # a worker process started fresh (spawn/forkserver): same light curves as main
    use_diplo_lightcurves(os.environ[PLAN_ENV])


def split_accepted(worse, base_metrics, cur, ok):
    """(still worse, accepted) of the worse rows: a row is accepted only when its exact step (metric, from, to) is in
    `ok` (tests/scorecard_tradeoffs.json, Derek's own decisions). The deep scorecard then exits 0 for accepted steps
    alone, as --update-baseline already allows them, so the release bot's status can clear."""
    acc = [r for r in worse if (r[0], base_metrics.get(r[0]), cur.get(r[0])) in ok]
    return [r for r in worse if r not in acc], acc


def main(argv=None):
    use_diplo_lightcurves()
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--deep', action='store_true')
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--markdown', action='store_true')
    ap.add_argument('--update-baseline', action='store_true')
    ap.add_argument('--locked', action='store_true',
                    help='also print the locked half of the small-TOI answer key (weekly check; never tune on it)')
    ap.add_argument('--resume-dir', help='keep each finished deep job here so a killed run can pick up where it stopped '
                    '(use a fresh directory for each code version)')
    ap.add_argument('--shard', metavar='K/N', help='deep tier only: run slice K (from 0) of N and save it to --resume-dir, '
                    'without scoring (used by the deep scorecard workflow to run the slices on N machines)')
    ap.add_argument('--plan-file', help='save the planted-fake job lists here after building them (17 minutes of light-curve '
                    'loading), or read them from here if the file exists: the same lists, built once per run')
    ap.add_argument('--write-costs', metavar='FILE', help='write the seconds each finished deep job in --resume-dir took to '
                    'FILE (tests/scorecard_job_seconds.json: used only to share the jobs between slices)')
    ap.add_argument('--fast-only', action='store_true',
                    help='run only the fast tier and save its metrics to --out (the deep scorecard workflow runs this on its '
                    'own machine beside the real-star slices)')
    ap.add_argument('--fast-from', help='use the fast-tier metrics saved by --fast-only instead of running the fast tier again')
    ap.add_argument('--out', help='write the full scorecard (metrics + details) to this JSON file')
    ap.add_argument('--from-run', help='use the metrics of a finished run saved with --out (for example the artifact of '
                    'the "Deep scorecard against a DIPLO branch" workflow) instead of running again; the same '
                    'never-worse check applies')
    a = ap.parse_args(argv)
    t0 = time.time()
    if a.write_costs:
        if not a.resume_dir:
            ap.error('--write-costs needs --resume-dir')
        print(f'{write_costs(a.resume_dir, a.write_costs)} job timings written to {a.write_costs}')
        return 0
    if a.shard:
        if not a.resume_dir:
            ap.error('--shard needs --resume-dir')
        k, n = (int(x) for x in a.shard.split('/'))
        _, sinfo = deep(a.procs, resume_dir=a.resume_dir, shard=(k, n), plan_file=a.plan_file)
        print(f"shard {k}/{n}: {sinfo['jobs']} jobs, {sinfo['unmeasured']} could not be measured (tried again in the merge step)")
        return 0
    if a.fast_only:
        if not a.out:
            ap.error('--fast-only needs --out')
        cur, info = fast(a.procs)
        json.dump(dict(metrics=cur, info=info, seconds=round(time.time() - t0)), open(a.out, 'w'), indent=1, default=str)
        print(f'fast tier saved to {a.out}')
        return 0
    if a.from_run:
        saved = json.load(open(a.from_run))
        cur, info = saved['metrics'], saved['info']
        a.deep = 'deep' in info
    elif a.fast_from:
        saved = json.load(open(a.fast_from))                # the same numbers the fast tier gave on another machine
        cur, info = saved['metrics'], saved['info']
    else:
        cur, info = fast(a.procs)
    if a.deep and not a.from_run:
        dm, dinfo = deep(a.procs, resume_dir=a.resume_dir, plan_file=a.plan_file)
        cur.update(dm); info['deep'] = dinfo
    if a.deep and 'deep_confirmed_found' not in cur:
        cur.update(confirmed_metrics(info['deep']))      # also for a saved run from before these lines existed
    base = load_baseline()
    rows = compare(cur, {**base.get('report_only', {}), **base['metrics']})   # report-only lines show the last recorded value
    if a.out:
        json.dump(dict(metrics=cur, info=info, seconds=round(time.time() - t0)), open(a.out, 'w'), indent=1, default=str)
    print(markdown(rows, info.get('denominators')) if a.markdown else '\n'.join(f'{st:10s} {k:26s} {b} -> {c}' for k, b, c, st in rows))
    if a.locked:
        lk = small_answer_key(current_periodic_cal(), locked=True)
        print('\nLocked half of the small-TOI answer key (reported, never used to choose between gate versions): '
              + (f"planets kept {lk['kept']} of {lk['n_planets']}, false positives caught {lk['caught']} of {lk['n_fps']}"
                 if lk else 'not measured yet'))
    worse = [r for r in rows if r[3] == 'WORSE']
    if a.deep and info['deep']['unmeasured']:
        print(f"\nUNMEASURED: {info['deep']['unmeasured']} real-star runs failed (archive down?). The deep scorecard is "
              "incomplete; re-run later. An incomplete scorecard never counts as a pass.")
        return 1
    if a.update_baseline:
        new = dict(base['metrics']); new.update({k: v for k, v in cur.items() if k not in REPORT_ONLY})
        ok = accepted_tradeoffs()
        if any((r[0], base['metrics'].get(r[0]), cur.get(r[0])) not in ok for r in worse) or \
                not dominates(new, base['metrics'], ok):
            print('\nRefused: a metric is worse than the baseline. The baseline only moves up.'); return 1
        base['metrics'] = new
        ro = {k: v for k, v in cur.items() if k in REPORT_ONLY}
        if ro:
            base['report_only'] = dict(base.get('report_only', {}), **ro)      # last value, for the table; not a bar
        base['updated'] = time.strftime('%Y-%m-%d')
        base['calibration'] = info['calibration']
        json.dump(base, open(BASELINE, 'w'), indent=1); open(BASELINE, 'a').write('\n')
        print(f'\nBaseline updated: {BASELINE}')
    worse, accepted = split_accepted(worse, base['metrics'], cur, accepted_tradeoffs())
    if accepted:
        print('\nWORSE, but a trade-off Derek accepted (tests/scorecard_tradeoffs.json): ' + ', '.join(r[0] for r in accepted))
    if worse:
        print('\nWORSE than the baseline: ' + ', '.join(r[0] for r in worse))
    return 1 if worse else 0


if __name__ == '__main__':
    sys.exit(main())
