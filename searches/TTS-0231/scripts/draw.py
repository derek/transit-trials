"""Draw fresh blind set E (never-used plus lightly touched stars) and seal its answer key
(rules: prereg/PREREGISTRATION.md).

    python3 draw.py draw [--dry-run]

Reads the frozen inputs in the project folder (blind-test/FBS-E/inputs/, made by build_inputs.py) and refuses any
whose SHA-256 differs from the one written in the preregistration. Writes data/sample.csv
(no labels, no strata) and data/draw.json into this search folder, and the answer key into the project folder only.
Prints counts and hashes, never the mapping from blind id to label.
"""
import argparse, hashlib, json, os, secrets, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(FOLDER, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import fresh_scorecard as fs

PREREG = os.path.join(FOLDER, 'prereg', 'PREREGISTRATION.md')
BASE = '/mnt/project-files/blind-test/FBS-E'
INPUTS, SEALED = os.path.join(BASE, 'inputs'), os.path.join(BASE, 'sealed')


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def eligible(R, check_hashes=True):
    """Eligible TOIs (one row per TOI, several TOIs per star allowed here), and the funnel."""
    if check_hashes:
        for f, want in R['inputs'].items():
            if sha(os.path.join(INPUTS, f)) != want:
                sys.exit(f'input {f} does not match the hash in the preregistration: draw nothing')
    live = pd.read_pickle(os.path.join(INPUTS, 'toi.pkl'))
    use = json.load(open(os.path.join(INPUTS, 'star_use.json')))       # tools/blind_use.classify, frozen
    used, light = set(use['used']), set(use['light'])
    sec = json.load(open(os.path.join(INPUTS, 'sectors.json')))
    spoc = {int(t): len(v) for t, v in sec['spoc'].items()}
    key = pd.read_csv(fs.ANSWER_KEY)
    T = R['toi_pool']
    # The same steps as fresh_scorecard.toi_pools (sets A and B), without its "one TOI on the star" step: multi-TOI
    # stars are allowed in this set and are made one-TOI-per-star at the draw.
    disp = live.set_index('TOI')['TFOPWG Disposition']
    halves = ['holdout'] + (['dev'] if R.get('dev_half', {}).get('include') else [])
    a = key[key.split.isin(halves)][['TOI', 'tic', 'TFOPWG Disposition', 'P', 't0_btjd', 'dur_h', 'depth_ppm_toi', 'split']].copy()
    a['source'] = np.where(a.split == 'dev', 'dev_half', 'fresh')   # 'fresh' becomes 'light' below for lightly touched stars
    a['rp'] = a.TOI.map(live.set_index('TOI')['Planet Radius (R_Earth)'])
    new = live[~live.TOI.isin(key.TOI) & live['TFOPWG Disposition'].isin(T['planet'] + T['false_positive'])]
    b = pd.DataFrame(dict(TOI=new.TOI, tic=new['TIC ID'].astype(np.int64), **{'TFOPWG Disposition': new['TFOPWG Disposition']},
                          P=new['Period (days)'], t0_btjd=new['Epoch (BJD)'] - 2457000.0, dur_h=new['Duration (hours)'],
                          depth_ppm_toi=new['Depth (ppm)'], rp=new['Planet Radius (R_Earth)'], source='fresh'))
    k = pd.concat([a, b], ignore_index=True)
    lo, hi = T['period_days']
    nmin = R['star_pool']['spoc_ffi_sectors_min']
    hmin = R['star_pool'].get('any_sectors_min', 0)
    nany = {}
    for kind in sec:
        for t, v in sec[kind].items():
            nany.setdefault(int(t), set()).update(v)
    steps = [(f'settled TOIs in the pools ({", ".join(halves)} half of the answer key, settled after it)', np.ones(len(k), bool)),
             ('planet or false positive disposition', k['TFOPWG Disposition'].isin(T['planet'] + T['false_positive'])),
             ('same disposition in the live list', k.TOI.map(disp) == k['TFOPWG Disposition']),
             (f'period {lo}-{hi} d, epoch and duration given', k.P.between(lo, hi) & k.t0_btjd.notna() & (k.dur_h > 0)),
             (f'listed size under {T["radius_earth_max"]} Earth radii', k.rp < T['radius_earth_max']),
             (f'>= {nmin} TESS-SPOC full-frame sectors and >= {hmin} sectors of any TESS light curve',
              (k.tic.map(lambda t: spoc.get(int(t), 0)) >= nmin) & (k.tic.map(lambda t: len(nany.get(int(t), ()))) >= hmin)),
             ('not used (never named, or only lightly touched: tools/blind_use.py)', ~k.tic.isin(used))]
    m = np.ones(len(k), bool)
    funnel = []
    for name, st in steps:
        m &= np.asarray(st, bool)
        sub = k[m]
        funnel.append([name, int(sub['TFOPWG Disposition'].isin(T['planet']).sum()),
                       int(sub['TFOPWG Disposition'].isin(T['false_positive']).sum())])
    e = k[m].sort_values(['tic', 'TOI'])
    P = e[e['TFOPWG Disposition'].isin(T['planet'])].reset_index(drop=True)
    F = e[e['TFOPWG Disposition'].isin(T['false_positive'])].reset_index(drop=True)
    ps = pd.read_csv(os.path.join(INPUTS, 'pscomppars.csv'))
    ps['tic'] = pd.to_numeric(ps.tic_id.astype(str).str.extract(r'(\d+)')[0], errors='coerce')
    by = ps.groupby('tic').pl_orbper.apply(list).to_dict()
    tol = T['planet_archive_period_tol']
    P = P[[any(abs(q / r.P - 1) < tol for q in by.get(r.tic, []) if q == q) for r in P.itertuples()]]
    funnel.append(['planet confirmed in the NASA Exoplanet Archive at the TOI period', len(P), len(F)])
    P, F = P.assign(label='planet'), F.assign(label='false_positive')
    E = pd.concat([P, F], ignore_index=True)
    # source: development half first (reported apart, as in sets C and D), then lightly touched, then never used
    E['light'] = E.tic.isin(light)
    E['source'] = np.where(E.source == 'dev_half', 'dev_half', np.where(E.light, 'light', 'fresh'))
    if 'dev' in halves:      # the development half adds only the classes the rules name
        E = E[(E.source != 'dev_half') | E.label.isin(R['dev_half']['classes'])].reset_index(drop=True)
        funnel.append([f'development-half rows kept only for {R["dev_half"]["classes"]}',
                       int((E.label == 'planet').sum()), int((E.label == 'false_positive').sum())])
    info = live.set_index('TOI')
    E['rs'] = E.TOI.map(info['Stellar Radius (R_Sun)'])
    E['logg'] = E.TOI.map(info['Stellar log(g) (cm/s^2)'])
    n_on_star = live.groupby('TIC ID').size()
    E['n_toi_on_star'] = E.tic.map(n_on_star).fillna(1).astype(int)
    # transiting signals on the star that are not settled false alarms: what a multi-signal fix (Peel) has to deal with
    notfp = live[~live['TFOPWG Disposition'].isin(['FP', 'FA'])]
    E['n_signals_on_star'] = E.tic.map(notfp.groupby('TIC ID').size()).fillna(0).astype(int)
    E['n_confirmed_on_star'] = E.tic.map(live[live['TFOPWG Disposition'].isin(['CP', 'KP'])].groupby('TIC ID').size()).fillna(0).astype(int)
    E['deepest_on_star'] = [bool(r.depth_ppm_toi >= notfp[notfp['TIC ID'] == r.tic]['Depth (ppm)'].max())
                            if r.n_signals_on_star > 1 else True for r in E.itertuples()]
    E['n_ffi'] = E.tic.map(lambda t: len(sec['spoc'].get(str(int(t)), [])))
    return E, funnel, live


def stratum_of(r, S):
    """Size groups by the TOI's listed planet size; planets on stars with 2+ live signals go to `multi` first."""
    if r.label == 'planet' and r.n_signals_on_star >= S['multi']['signals_on_star_min']:
        st = 'multi'
    elif r.rp < S['small']['radius_earth_max']:
        st = 'small'
    elif r.rp < S['mid']['radius_earth_max']:
        st = 'mid'
    elif r.rp < S['giant']['radius_earth_max']:
        st = 'giant'
    else:
        st = 'oversize'
    return st + {'dev_half': '_dev', 'light': '_light'}.get(r.source, '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('step', choices=['draw'])
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    R = fs.rules_of(PREREG)
    seed, h = fs.seed_of(PREREG), sha(PREREG)
    print('prereg sha256', h, 'seed', seed)
    E, funnel, live = eligible(R)
    fetched = live.attrs.get('fetched_utc', 'unknown')
    rng = np.random.default_rng(seed)
    S = R['strata']

    # one TOI per star. On a star with several eligible TOIs, a seeded choice among those that are not the deepest
    # signal on the star (the weaker signal is what a multi-signal fix must find), else among all.
    E = E.sort_values(['tic', 'TOI']).reset_index(drop=True)
    keep = []
    for tic, g in E.groupby('tic', sort=True):
        c = g[~g.deepest_on_star] if (~g.deepest_on_star).any() else g
        keep.append(c.index[rng.integers(len(c))] if len(c) > 1 else c.index[0])
    E = E.loc[sorted(keep)].reset_index(drop=True)
    funnel.append(['one eligible TOI per star (seeded; weaker signal preferred on multi-signal stars)',
                   int((E.label == 'planet').sum()), int((E.label == 'false_positive').sum())])
    E['stratum'] = [stratum_of(r, S) for r in E.itertuples()]
    E['size_group'] = [stratum_of(r._replace(label='x'), S).replace('_dev', '').replace('_light', '') for r in E.itertuples()]
    E['big_star'] = ((E.rs >= 1.5) | (E.logg < 4.1)).fillna(False)
    E['long_transit'] = E.dur_h >= 5
    for r in funnel:
        print('  %-90s %4d / %4d' % tuple(r))
    avail = {c: E[E.label == c].stratum.value_counts().to_dict() for c in ('planet', 'false_positive')}
    print('eligible by stratum', avail)
    print('multi-signal planets by size group', E[(E.label == 'planet') & E.stratum.str.startswith('multi')].size_group.value_counts().to_dict())
    print('multi planets that are not the deepest on their star', int(((E.label == 'planet') & E.stratum.str.startswith('multi') & ~E.deepest_on_star).sum()))
    print('false positives on multi-signal stars', int(((E.label == 'false_positive') & (E.n_signals_on_star > 1)).sum()))
    if a.dry_run:
        return

    out_csv = os.path.join(FOLDER, 'data', 'sample.csv')
    kp = os.path.join(SEALED, 'answer_key.json')
    if os.path.exists(out_csv) or os.path.exists(kp):
        sys.exit('the set is drawn once and never redrawn')
    picks, short = [], {}
    for cls in ('planet', 'false_positive'):
        for s in R['strata_order']:
            n = R['quotas'][cls].get(s, 0)
            e = E[(E.label == cls) & (E.stratum == s)].sort_values(['tic', 'TOI']).reset_index(drop=True)
            take = len(e) if n == 'all' else min(n, len(e))
            if n != 'all' and take < n:
                short[f'{cls}/{s}'] = dict(wanted=n, eligible=len(e))
            idx = np.sort(rng.choice(len(e), take, replace=False)) if take else []
            picks.append(e.iloc[idx].copy())
    pick = pd.concat(picks, ignore_index=True)
    pick = pick.iloc[rng.permutation(len(pick))].reset_index(drop=True)
    pick['blind_id'] = [f'FB5-{i + 1:03d}' for i in range(len(pick))]
    sample = pick[['blind_id', 'tic', 'P', 't0_btjd', 'dur_h', 'depth_ppm_toi']].rename(columns={'depth_ppm_toi': 'depth_ppm'})
    sample.to_csv(out_csv, index=False)

    os.makedirs(SEALED, exist_ok=True)
    notfp = live[~live['TFOPWG Disposition'].isin(['FP', 'FA'])]
    def others(r):      # every other live signal on the star, for grading a multi-signal fix
        g = live[(live['TIC ID'] == r.tic) & (live.TOI != r.TOI)]
        return [dict(toi=float(o.TOI), disposition=o['TFOPWG Disposition'], period=float(o['Period (days)']),
                     depth_ppm=float(o['Depth (ppm)']) if o['Depth (ppm)'] == o['Depth (ppm)'] else None)
                for _, o in g.sort_values('TOI').iterrows()]
    rows = [dict(blind_id=r.blind_id, tic=int(r.tic), toi=float(r.TOI), disposition=r['TFOPWG Disposition'],
                 label=r.label, stratum=r.stratum, size_group=r.size_group, source=r.source, lightly_touched=bool(r.light),
                 rp_re=float(r.rp), depth_ppm=float(r.depth_ppm_toi) if r.depth_ppm_toi == r.depth_ppm_toi else None,
                 n_toi_on_star=int(r.n_toi_on_star), n_signals_on_star=int(r.n_signals_on_star),
                 n_confirmed_on_star=int(r.n_confirmed_on_star), deepest_on_star=bool(r.deepest_on_star),
                 other_signals=others(r), n_ffi=int(r.n_ffi), big_star=bool(r.big_star),
                 long_transit=bool(r.long_transit)) for _, r in pick.iterrows()]
    doc = dict(salt=secrets.token_hex(32), prereg_sha256=h, seed=seed, toi_list_fetched_utc=fetched, stars=rows)
    with open(kp, 'w') as fh:
        json.dump(doc, fh, indent=1)
    os.chmod(kp, 0o444)
    left = {c: {s: max(0, int(((E.label == c) & (E.stratum == s)).sum()) - int(((pick.label == c) & (pick.stratum == s)).sum()))
                for s in R['strata_order']} for c in ('planet', 'false_positive')}
    su = json.load(open(os.path.join(INPUTS, 'star_use.json')))
    summary = dict(set='FBS-E', prereg_sha256=h, seed=seed, toi_list_fetched_utc=fetched,
                   used_stars=len(su['used']), lightly_touched_stars=len(su['light']),
                   funnel_planets_fps=funnel, eligible_by_stratum=avail,
                   drawn_by_stratum={f'{k[0]}/{k[1]}': int(v) for k, v in pick.groupby(['label', 'stratum']).size().items()},
                   left_after_draw=left, shortfalls=short, sample_sha256=sha(out_csv), answer_key_sha256=sha(kp),
                   n_stars=len(pick))
    json.dump(summary, open(os.path.join(FOLDER, 'data', 'draw.json'), 'w'), indent=1, default=str)
    print('sample.csv sha256      ', summary['sample_sha256'])
    print('answer_key.json sha256 ', summary['answer_key_sha256'])
    print('drawn', len(pick), 'shortfalls', short, 'left', left)


if __name__ == '__main__':
    main()
