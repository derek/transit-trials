"""Fresh-star scorecard: a check for overfitting that the "never get worse" scorecard can't make on its own.

In plain words: tools/scorecard.py scores every change on the same fixed stars. Over many changes, the method can
quietly get good at those particular stars instead of at the real job (overfitting). So once a month we draw a
**fresh set** of stars that nothing in the project has used yet: settled NASA planets, settled false positives,
stars searched upside down, and realistic fake planets planted in real light curves. The rules and the random seed
are written down (and fingerprinted) before the draw. The set is scored on main with the frozen method, totals only,
and compared with the matching lines of the fixed baseline. If the fresh stars do clearly worse than the fixed ones
(their 95% ranges don't overlap), the method has learnt the baseline rather than the job, and Derek is told.

Fresh sets never enter the ratchet (tests/scorecard_baseline.json), and no pull request is scored on them: a set
that people tune against stops being fresh. Each set lives in its own search folder (searches/TTS-NNNN/, with
data/fresh_sample.csv); every later draw excludes the stars of every earlier set. Rules: docs/FRESH_SCORECARD.md.

  python3 tools/fresh_scorecard.py draw searches/TTS-NNNN --dry-run   # eligibility funnel only, draws nothing
  python3 tools/fresh_scorecard.py draw searches/TTS-NNNN             # after the prereg is committed and hashed
  python3 tools/fresh_scorecard.py score searches/TTS-NNNN --label start --resume-dir /some/dir   # ~1-1.5 h, 4 cores
"""
import argparse, csv, glob, gzip, hashlib, io, json, os, re, subprocess, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

SAMPLE = 'data/fresh_sample.csv'           # every fresh set's sample, in its own search folder
PREREG = 'prereg/PREREGISTRATION.md'
ANSWER_KEY = os.path.join(ROOT, 'searches', 'TTS-0011', 'data', 'answer_key.csv')   # settled TOIs, dev / held-out
MODEL = 'claude-opus-5-5'                 # the AI model that wrote and ran this step (docs/MODELS.md)
BLIND_SAMPLE = os.path.join(ROOT, 'searches', 'TTS-0057', 'data', 'sample.csv')     # stars only: no labels here
SPOC_LISTS = 'https://archive.stsci.edu/hlsps/tess-spoc/target_lists/s{:04d}.csv'
# Runs in the verdicts table that measured the whole TOI answer key without choosing or tuning a periodic gate:
# the vetting-test study and its Gaia-only use of the held-out half (the blind test, TTS-0057, makes the same
# exception). Every other run's stars count as used.
STUDY_RUNS = ('2026-11-26_toi-answer-key-vetting-study_7e83d5', '2026-11-26_toi-answer-key-vetting-study_ff7c3c')
GAIA_RUNS = ('2026-11-27_gaia-ruleout-2026-11-27_',)
STUDY_FOLDER = 'searches/TTS-0011/'      # the vetting-test study itself (the answer key and its measurements)
# Copies of outside catalogues kept in the repository: listing a star is not using it (named in the prereg).
CATALOGUE_COPIES = ('searches/TTS-0005/data/toi_used.csv',            # NASA TOI list, used to mark known signals
                    'searches/TTS-0039/data/nss_period_match.csv')    # the study's Gaia orbit look-up of every TOI
TIC_RE = re.compile(r'(?i)TIC[\s_:-]*(\d{5,10})')


# ---------------------------------------------------------------- rules and seed
def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def seed_of(prereg_path):
    """The draw seed: the first 16 hex digits of the pre-registration's SHA-256, as a number. Changing one
    character of the rules changes every star drawn, so the rules can't be adjusted after seeing the stars."""
    return int(sha(prereg_path)[:16], 16)


def rules_of(prereg_path):
    """The machine-readable rules: the first ```yaml block of the pre-registration."""
    import yaml
    m = re.search(r'```yaml\n(.*?)```', open(prereg_path).read(), re.S)
    if not m:
        raise ValueError(f'{prereg_path}: no ```yaml rules block')
    return yaml.safe_load(m.group(1))


# ---------------------------------------------------------------- what counts as used
def _tics_in_csv(path):
    try:
        with open(path, newline='') as fh:
            r = csv.DictReader(fh)
            col = next((c for c in (r.fieldnames or []) if c and c.strip().lower() in ('tic', 'tic id', 'tic_id', 'ticid')), None)
            if not col:
                return set()
            return {int(float(x[col])) for x in r if (x.get(col) or '').strip().replace('.', '', 1).isdigit()}
    except (OSError, UnicodeDecodeError, ValueError, csv.Error):
        return set()


def repo_tics(root=ROOT):
    """Every TIC number the repository names: 'TIC nnn' in any tracked text file, and any 'tic' column of a
    tracked CSV. Cases, searches, scorecard inputs, tests, docs, calibration files: all count as used."""
    files = subprocess.run(['git', 'ls-files'], cwd=root, capture_output=True, text=True, check=True).stdout.split()
    out = {}
    for f in files:
        p = os.path.join(root, f)
        if f.endswith('.csv'):
            s = _tics_in_csv(p)
        elif f.endswith(('.md', '.yaml', '.yml', '.json', '.py', '.txt', '.html', '.jsonl')):
            try:
                s = {int(x) for x in TIC_RE.findall(open(p, encoding='utf-8', errors='ignore').read())}
            except OSError:
                s = set()
        elif f.endswith('.jsonl.gz'):
            try:
                s = {int(json.loads(l)['tic']) for l in gzip.open(p, 'rt') if l.strip() and '"tic"' in l}
            except (OSError, ValueError, KeyError, TypeError, EOFError):
                s = set()
        else:
            continue
        if s and not f.startswith(STUDY_FOLDER) and f not in CATALOGUE_COPIES:
            top = '/'.join(f.split('/')[:2])
            out.setdefault(top, set()).update(s)
    return out


def used_tics(verdicts=None, root=ROOT, extra=None):
    """{source: set of TICs} of every star the project has used. `verdicts` is the shared verdicts table
    (pandas); its rows count except the TOI-study runs named in STUDY_RUNS / GAIA_RUNS. `extra` adds sets."""
    import pandas as pd
    ex = {f'repo {k}': v for k, v in repo_tics(root).items()}
    ex['blind test TTS-0057 sample'] = _tics_in_csv(BLIND_SAMPLE) if os.path.exists(BLIND_SAMPLE) else set()
    for p in glob.glob(os.path.join(root, 'searches', '*', SAMPLE)):
        ex['fresh set ' + p.split(os.sep)[-3]] = _tics_in_csv(p)
    if verdicts is not None:
        keep = verdicts.run_id.isin(STUDY_RUNS) | verdicts.run_id.astype(str).str.startswith(GAIA_RUNS)
        ex['verdicts table (all runs but the TOI study)'] = set(
            pd.to_numeric(verdicts.loc[~keep, 'tic'], errors='coerce').dropna().astype(np.int64).tolist())
    for k, v in (extra or {}).items():
        ex[k] = set(int(x) for x in v)
    return ex


def union(sets):
    u = set()
    for s in sets.values():
        u |= s
    return u


# ---------------------------------------------------------------- the draw
def spoc_sector_counts(max_sector=120, cache_dir=None):
    """{tic: number of TESS-SPOC full-frame sectors} from every published TESS-SPOC target list, plus the newest
    sector found. The toolkit reads these light curves (transit.data.load, source 'tess-spoc')."""
    import requests
    counts, newest = {}, 0
    for s in range(1, max_sector + 1):
        path = cache_dir and os.path.join(cache_dir, f's{s:04d}.csv')
        if path and os.path.exists(path):
            text = open(path).read()
        else:
            for k in range(5):
                try:
                    r = requests.get(SPOC_LISTS.format(s), timeout=180)
                    break
                except requests.RequestException:
                    time.sleep(5 * (k + 1))
            else:
                raise RuntimeError(f'TESS-SPOC target list s{s:04d}: archive did not answer (unmeasured: draw nothing)')
            if r.status_code == 404:
                continue
            r.raise_for_status()
            text = r.text
            if path:
                os.makedirs(cache_dir, exist_ok=True)
                open(path, 'w').write(text)
        newest = s
        for line in io.StringIO(text):
            if line[:1].isdigit():
                t = int(line.split(',', 1)[0])
                counts[t] = counts.get(t, 0) + 1
    return counts, newest


def toi_pools(key, live, rules, used, spoc):
    """Eligible planets and false positives, each sorted by TIC, plus the funnel. key: the TTS-0011 answer key;
    live: the live TOI list (lccache.toi_table). Two sources: the key's held-out half, and TOIs settled after the
    key was built (in the live list, not in the key)."""
    import pandas as pd
    R = rules['toi_pool']
    disp = live.set_index('TOI')['TFOPWG Disposition']
    n_on_star = live.groupby('TIC ID').size()
    a = key[key.split == 'holdout'].assign(pool='answer key, held-out half')
    a = a[['TOI', 'tic', 'TFOPWG Disposition', 'P', 't0_btjd', 'dur_h', 'depth_ppm_toi', 'pool']].copy()
    a['rp'] = a.TOI.map(live.set_index('TOI')['Planet Radius (R_Earth)'])
    new = live[~live.TOI.isin(key.TOI) & live['TFOPWG Disposition'].isin(R['planet'] + R['false_positive'])]
    b = pd.DataFrame(dict(TOI=new.TOI, tic=new['TIC ID'].astype(np.int64), **{'TFOPWG Disposition': new['TFOPWG Disposition']},
                          P=new['Period (days)'], t0_btjd=new['Epoch (BJD)'] - 2457000.0, dur_h=new['Duration (hours)'],
                          depth_ppm_toi=new['Depth (ppm)'], pool='settled after the answer key',
                          rp=new['Planet Radius (R_Earth)']))
    k = pd.concat([a, b], ignore_index=True)
    lo, hi = R['period_days']
    steps = [('settled TOIs in the two pools', np.ones(len(k), bool)),
             ('planet or false positive disposition', k['TFOPWG Disposition'].isin(R['planet'] + R['false_positive'])),
             ('same disposition in the live list', k.TOI.map(disp) == k['TFOPWG Disposition']),
             ('one TOI on the star', k.tic.map(n_on_star) == 1),
             (f'period {lo}-{hi} d, epoch and duration given', k.P.between(lo, hi) & k.t0_btjd.notna() & (k.dur_h > 0)),
             (f'listed size under {R["radius_earth_max"]} Earth radii', k.rp < R['radius_earth_max']),
             (f'>= {rules["star_pool"]["spoc_ffi_sectors_min"]} TESS-SPOC sectors',
              k.tic.map(lambda t: spoc.get(int(t), 0)) >= rules['star_pool']['spoc_ffi_sectors_min']),
             ('not used anywhere in the project', ~k.tic.isin(used))]
    m = np.ones(len(k), bool)
    funnel = []
    for name, s in steps:
        m &= np.asarray(s, bool)
        sub = k[m]
        funnel.append([name, int(sub['TFOPWG Disposition'].isin(R['planet']).sum()),
                       int(sub['TFOPWG Disposition'].isin(R['false_positive']).sum())])
    e = k[m].sort_values(['tic', 'TOI'])
    return (e[e['TFOPWG Disposition'].isin(R['planet'])].reset_index(drop=True),
            e[e['TFOPWG Disposition'].isin(R['false_positive'])].reset_index(drop=True), funnel)


def null_ok(row, R):
    """TIC filter for an upside-down / fake-planet host: a main-sequence star like those our searches cover."""
    def f(k):
        try:
            v = float(row.get(k))
            return v if np.isfinite(v) else None
        except (TypeError, ValueError):
            return None
    T, teff, logg, rad, mass = f('Tmag'), f('Teff'), f('logg'), f('rad'), f('mass')
    if None in (T, teff, logg) or not (R['null_tmag'][0] <= T <= R['null_tmag'][1]):
        return False
    if not (R['null_teff'][0] <= teff <= R['null_teff'][1]) or logg < R['null_logg_min']:
        return False
    return not R['null_needs_radius_and_mass'] or (rad is not None and rad > 0 and mass is not None and mass > 0)


def draw_null(pool_sorted, n, rng, ok, batch=500):
    """Walk the pool in a seeded random order, keeping stars `ok` accepts (ok: list of TICs -> set kept), until n."""
    order = rng.permutation(len(pool_sorted))
    out, i, looked = [], 0, 0
    while len(out) < n and i < len(order):
        chunk = [int(pool_sorted[j]) for j in order[i:i + batch]]
        i += batch
        good = ok(chunk)
        for t in chunk:
            looked += 1
            if t in good:
                out.append(t)
                if len(out) == n:
                    break
    return out, looked


def draw(folder, dry_run=False, toi=None, verdicts=None, spoc_cache=None):
    import pandas as pd
    prereg = os.path.join(folder, PREREG)
    rules = rules_of(prereg)
    seed = seed_of(prereg)
    out_csv = os.path.join(folder, SAMPLE)
    if os.path.exists(out_csv) and not dry_run:
        sys.exit(f'{out_csv} exists: a fresh set is drawn once and never redrawn')
    sys.path.insert(0, '/mnt/project-files/shared-data')
    import lccache as lc
    if verdicts is None:
        import verdicts as vd
        verdicts = vd.table()
    live = toi if toi is not None else lc.toi_table()
    fetched = live.attrs.get('fetched_utc', 'unknown')
    ctoi = lc.ctoi_table()
    spoc, newest = spoc_sector_counts(cache_dir=spoc_cache)
    ex = used_tics(verdicts)
    used = union(ex)
    key = pd.read_csv(ANSWER_KEY)
    planets, fps, funnel = toi_pools(key, live, rules, used, spoc)
    hosts = set(live['TIC ID'].astype(np.int64)) | set(pd.to_numeric(ctoi['TIC ID'], errors='coerce').dropna().astype(np.int64))
    S = rules['star_pool']
    null_pool = np.array(sorted(t for t, c in spoc.items() if c >= S['spoc_ffi_sectors_min'] and t not in used
                                and (not S['null_not_toi_or_ctoi_host'] or t not in hosts)), dtype=np.int64)
    C = rules['counts']
    summary = dict(set=rules['set'], prereg_sha256=sha(prereg), seed=seed, toi_list_fetched_utc=fetched,
                   spoc_target_lists=f'sectors 1-{newest}', used_stars=len(used),
                   used_by_source={k: len(v) for k, v in ex.items()}, funnel_planets_fps=funnel,
                   eligible_planets=len(planets), eligible_false_positives=len(fps), null_pool=int(len(null_pool)))
    print(json.dumps({k: v for k, v in summary.items() if k != 'used_by_source'}, indent=1))
    if dry_run:
        return summary
    if len(planets) < C['planets'] or len(fps) < C['false_positives']:
        sys.exit('not enough eligible TOIs: draw nothing')
    rng = np.random.default_rng(seed)
    pp = planets.iloc[np.sort(rng.choice(len(planets), C['planets'], replace=False))]
    ff = fps.iloc[np.sort(rng.choice(len(fps), C['false_positives'], replace=False))]

    def ok(chunk):
        info = lc.tic_info(chunk)
        return {int(r['_tic']) for _, r in info.iterrows() if r.get('_missing') is not True and null_ok(r, S)}
    stars, looked = draw_null(null_pool, C['upside_down'] + C['fakes'], rng, ok)
    if len(stars) < C['upside_down'] + C['fakes']:
        sys.exit('not enough eligible null stars: draw nothing')
    rows = ([dict(role='planet', tic=int(r.tic), toi=float(r.TOI), disposition=r['TFOPWG Disposition'], P=r.P,
                  t0_btjd=r.t0_btjd, dur_h=r.dur_h, pool=r.pool) for _, r in pp.iterrows()]
            + [dict(role='false_positive', tic=int(r.tic), toi=float(r.TOI), disposition=r['TFOPWG Disposition'], P=r.P,
                    t0_btjd=r.t0_btjd, dur_h=r.dur_h, pool=r.pool) for _, r in ff.iterrows()]
            + [dict(role='upside_down', tic=t) for t in stars[:C['upside_down']]]
            + [dict(role='fake_host', tic=t) for t in stars[C['upside_down']:]])
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    cols = ['role', 'tic', 'toi', 'disposition', 'P', 't0_btjd', 'dur_h', 'pool']
    pd.DataFrame(rows).reindex(columns=cols).to_csv(out_csv, index=False)
    summary.update(null_stars_looked_at=looked, sample_sha256=sha(out_csv), drawn_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    json.dump(summary, open(os.path.join(folder, 'data', 'draw.json'), 'w'), indent=1)
    _provenance(folder, inputs=[prereg, ANSWER_KEY, BLIND_SAMPLE, out_csv], model=MODEL,
                     extra=dict(step='draw (tools/fresh_scorecard.py draw)', set=rules['set'], toi_list_fetched_utc=fetched,
                                spoc_target_lists=summary['spoc_target_lists']))
    print('sample', out_csv, summary['sample_sha256'])
    return summary


# ---------------------------------------------------------------- scoring
METRICS = {   # fresh metric -> (direction, plain words). +1 more is better, -1 fewer is better.
    'fresh_planets_found':     (+1, 'settled planets the real search finds again at the NASA period'),
    'fresh_planets_pass':      (+1, 'settled planets found AND passing every quality gate'),
    'fresh_fps_found':         (0,  'settled false positives the search finds at the NASA period (reported only)'),
    'fresh_fps_pass':          (-1, 'settled false positives found AND passing every quality gate (let through)'),
    'fresh_null_false_alarms': (-1, 'upside-down light curves: signals passing every gate (false alarms)'),
    'fresh_fakes_found':       (+1, 'realistic fake planets planted in real light curves that the search finds'),
    'fresh_fakes_pass':        (+1, 'realistic fakes found AND passing every gate'),
}
# Pre-registered comparisons (docs/FRESH_SCORECARD.md): fresh line -> fixed baseline line and its number of trials.
COMPARE = {'fresh_planets_pass': ('deep_toi_pass', 24), 'fresh_null_false_alarms': ('deep_null_false_alarms', 100),
           'fresh_fakes_found': ('deep_phys_inject_found', 40), 'fresh_fakes_pass': ('deep_phys_inject_pass', 40)}


def tally(sample, results, fakes):
    """Totals from per-star results. sample: rows of fresh_sample.csv; results: {(role, tic): deep-job result};
    fakes: {tic: inject kwargs}. A star that could not be measured counts in `unmeasured`, never as a find or a pass."""
    from scorecard import _match
    m = {k: 0 for k in METRICS}
    n = dict(planet=0, false_positive=0, upside_down=0, fake_host=0)
    um = dict(planet=0, false_positive=0, upside_down=0, fake_host=0)
    not_planted = 0
    for s in sample:
        role, tic = s['role'], int(s['tic'])
        r = results.get((role, tic))
        if role == 'fake_host' and tic not in fakes:    # no place with >= 3 crossings: no fake, so no trial
            not_planted += 1; continue
        n[role] += 1
        if r is None or 'error' in r:
            um[role] += 1; continue
        sig = r['signals']
        if role == 'upside_down':
            m['fresh_null_false_alarms'] += sum(bool(x['ok']) and x.get('dup_of') is None for x in sig)
            continue
        P = float(fakes[tic]['P']) if role == 'fake_host' else float(s['P'])
        hits = [x for x in sig if _match(x['P'], P)]
        key = dict(planet='fresh_planets', false_positive='fresh_fps', fake_host='fresh_fakes')[role]
        m[key + '_found'] += bool(hits)
        m[key + '_pass'] += any(x['ok'] for x in hits)
    measured = {k: n[k] - um[k] for k in n}
    return m, dict(trials=n, unmeasured=um, measured=measured, fakes_not_planted=not_planted)


def compare(m, counts, baseline):
    """Each pre-registered comparison: fresh rate and 95% range vs the fixed line's rate and range. `warning` is
    True when the fresh stars do worse and the two ranges don't overlap (beyond chance)."""
    from scorecard import wilson, METRICS as BM
    denom = dict(fresh_planets_pass=counts['measured']['planet'], fresh_null_false_alarms=counts['measured']['upside_down'],
                 fresh_fakes_found=counts['measured']['fake_host'], fresh_fakes_pass=counts['measured']['fake_host'])
    rows = []
    for k, (bk, bn) in COMPARE.items():
        d = BM[bk][1]
        c, n = m[k], denom[k]
        b = baseline.get(bk)
        if b is None or not n:
            rows.append(dict(line=k, baseline_line=bk, fresh=c, fresh_n=n, fixed=b, fixed_n=bn, warning=None,
                             note='not measured')); continue
        fl, fh = wilson(min(c, n), n)
        bl, bh = wilson(min(b, bn), bn)
        worse = (c / n - b / bn) * d < 0
        apart = fh < bl if d > 0 else fl > bh
        rows.append(dict(line=k, baseline_line=bk, fresh=c, fresh_n=n, fresh_range=[round(fl, 3), round(fh, 3)],
                         fixed=b, fixed_n=bn, fixed_range=[round(bl, 3), round(bh, 3)], warning=bool(worse and apart)))
    return rows


def flips(start, end):
    """Stars whose result changed between two scorings of the same set: {line: [n pass->fail, n fail->pass]}."""
    out = {}
    for k in start:
        a, b = start[k], end.get(k, {})
        out[k] = [sum(1 for s in a if a[s] and b.get(s) is False), sum(1 for s in a if not a[s] and b.get(s))]
    return out


def score(folder, label, procs=4, resume_dir=None, write_verdicts=True, model=MODEL):
    import scorecard as sc
    from transit import pipeline  # noqa: F401  (checks the toolkit and numba import before a long run)
    rules = rules_of(os.path.join(folder, PREREG))
    sample = list(csv.DictReader(open(os.path.join(folder, SAMPLE))))
    seed = seed_of(os.path.join(folder, PREREG))
    fk = os.path.join(folder, 'data', 'fakes.json')
    if os.path.exists(fk):                                 # the same fakes at every scoring of a set
        fakes = {int(k): v for k, v in json.load(open(fk)).items()}
    else:
        from transit import data
        hosts = [int(s['tic']) for s in sample if s['role'] == 'fake_host']
        fakes = {}
        for tic in hosts:                                  # one fake per host, in host order, seeded per host
            try:                                           # an outage must not be saved as "no fake fits here"
                data.star(tic); data.load(tic)
            except Exception as e:
                raise SystemExit(f'TIC {tic}: light curve or star data could not be loaded ({e!r:.200}); nothing '
                                 'saved, the scoring is unmeasured. Re-run later.')
            got = sc.physical_injections([tic], 1, seed=(seed + tic) % 2 ** 32)
            if got:
                fakes[tic] = got[0][1]
        json.dump({str(k): v for k, v in fakes.items()}, open(fk, 'w'), indent=1, default=float)
    jobs, keys = [], []
    for s in sample:
        tic = int(s['tic'])
        if s['role'] == 'fake_host':
            if tic not in fakes:
                continue
            jobs.append((tic, False, fakes[tic]))
        else:
            jobs.append((tic, s['role'] == 'upside_down', None))
        keys.append((s['role'], tic))
    t0 = time.time()
    res = sc._map_resumable(jobs, procs, resume_dir)
    results = dict(zip(keys, res))
    m, counts = tally(sample, results, fakes)
    base = sc.load_baseline()
    cmp_rows = compare(m, counts, base['metrics'])
    git = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    cal = sc.current_periodic_cal()
    per_star = {}
    for (role, tic), r in results.items():
        if role in ('planet', 'fake_host') and 'error' not in r:
            P = float(fakes[tic]['P']) if role == 'fake_host' else next(float(s['P']) for s in sample if int(s['tic']) == tic and s['role'] == role)
            per_star.setdefault(role, {})[str(tic)] = any(x['ok'] for x in r['signals'] if sc._match(x['P'], P))
    out = dict(set=rules['set'], label=label, utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), method_commit=git,
               calibration=f"periodic_gates_v{cal['version']}", baseline_updated=base.get('updated'), metrics=m,
               counts=counts, comparisons=cmp_rows, warnings=[r['line'] for r in cmp_rows if r['warning']],
               seconds=round(time.time() - t0), model=model)
    res_dir = os.path.join(folder, 'results', label)
    os.makedirs(res_dir, exist_ok=True)
    json.dump(out, open(os.path.join(res_dir, 'score.json'), 'w'), indent=1, default=float)
    # Per-star pass/fail stays out of the repo while the set is active (docs/FRESH_SCORECARD.md): project folder only.
    priv = os.path.join('/mnt/project-files/fresh-scorecard', rules['set'])
    try:
        os.makedirs(priv, exist_ok=True)
        json.dump(dict(per_star=per_star, results={f'{a}:{b}': r for (a, b), r in results.items()}),
                  open(os.path.join(priv, f'{label}_per_star.json'), 'w'), default=float)
    except OSError:
        pass
    if write_verdicts:
        _verdicts(rules['set'], results, git, model)
    _provenance(res_dir, inputs=[os.path.join(folder, SAMPLE), os.path.join(folder, PREREG), fk],
                calibration=[cal['_path']] if '_path' in cal else [], model=model,
                     extra=dict(set=rules['set'], label=label, unmeasured=sum(counts['unmeasured'].values())))
    print(json.dumps(dict(metrics=m, counts=counts, warnings=out['warnings']), indent=1))
    return out


def _provenance(out_dir, inputs=(), calibration=(), **kw):
    """provenance.write with repository-relative paths, so the record reads the same on any machine."""
    import provenance
    here = os.getcwd()
    os.chdir(ROOT)
    try:
        return provenance.write(os.path.relpath(out_dir, ROOT), inputs=[os.path.relpath(p, ROOT) for p in inputs],
                                calibration=[os.path.relpath(p, ROOT) for p in calibration], **kw)
    finally:
        os.chdir(here)


def _verdicts(set_name, results, git, model):
    sys.path.insert(0, '/mnt/project-files/shared-data')
    import verdicts as vd
    kinds = dict(planet='control', false_positive='control', upside_down='inverted', fake_host='injected')
    for role, kind in kinds.items():
        run = vd.Run(sample=f'scorecard-fresh-{set_name}-{role}', data_kind=kind,
                     code_version=f'tools/fresh_scorecard.py@{git[:7]};model={model}', threshold_version='periodic_gates (current)')
        for (r_, tic), r in results.items():
            if r_ != role:
                continue
            if 'error' in r:
                run.add(tic, 'search.screened', 'unmeasured', reason=r['error'][:200])
            else:
                run.add(tic, 'search.screened', 'info', value=len(r['signals']), reason=f'fresh scorecard {set_name}')
        run.flush()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('draw'); d.add_argument('folder'); d.add_argument('--dry-run', action='store_true')
    d.add_argument('--spoc-cache', help='folder to keep the TESS-SPOC target lists in (scratch, not the repo)')
    s = sub.add_parser('score'); s.add_argument('folder'); s.add_argument('--label', required=True, choices=['start', 'end', 'extra'])
    s.add_argument('--procs', type=int, default=4); s.add_argument('--resume-dir')
    s.add_argument('--no-verdicts', action='store_true'); s.add_argument('--model', default=MODEL)
    a = ap.parse_args(argv)
    if a.cmd == 'draw':
        draw(os.path.abspath(a.folder), dry_run=a.dry_run, spoc_cache=a.spoc_cache)
    else:
        score(os.path.abspath(a.folder), a.label, a.procs, a.resume_dir, not a.no_verdicts, a.model)
    return 0


if __name__ == '__main__':
    sys.exit(main())
