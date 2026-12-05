"""Draw fresh blind set A and seal its answer key (rules: prereg/PREREGISTRATION.md).

    python3 draw.py --used used_tics.json --toi toi.pkl --spoc spoc_counts.json --wander wander.csv [--dry-run]

Writes data/sample.csv (no labels) and data/draw.json into this search folder, and the answer key into the project
folder only. Prints counts and hashes, never the mapping from blind id to label.
"""
import argparse, hashlib, json, os, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(FOLDER, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import fresh_scorecard as fs

PREREG = os.path.join(FOLDER, 'prereg', 'PREREGISTRATION.md')
SEALED = '/mnt/project-files/blind-test/FBS-A/sealed'
ORDER = ['big_star', 'long_transit', 'restless', 'ordinary']


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def classify(d, wander):
    """Add `stratum`. big_star, then long_transit, then (restless | ordinary) by the top third of wander."""
    d = d.copy()
    d['wander_ppm'] = d.tic.map(wander)
    big = (d.rs >= 1.5) | (d.logg < 4.1)
    long_ = ~big & (d.dur_h >= 5)
    d['stratum'] = np.where(big, 'big_star', np.where(long_, 'long_transit', 'rest'))
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--used', required=True, help='json {source: [tic, ...]} of every used star')
    ap.add_argument('--toi', required=True, help='pickle of lccache.toi_table()')
    ap.add_argument('--spoc', required=True, help='json {tic: sectors}')
    ap.add_argument('--wander', required=True, help='csv from wander.py')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    rules = fs.rules_of(PREREG)
    seed = fs.seed_of(PREREG)
    h = sha(PREREG)
    print('prereg sha256', h, 'seed', seed)
    live = pd.read_pickle(a.toi)
    fetched = live.attrs.get('fetched_utc', 'unknown')
    used_by = {k: set(v) for k, v in json.load(open(a.used)).items()}
    used = fs.union(used_by)
    spoc = {int(k): v for k, v in json.load(open(a.spoc)).items()}
    key = pd.read_csv(fs.ANSWER_KEY)
    planets, fps, funnel = fs.toi_pools(key, live, rules, used, spoc)
    for r in funnel:
        print('  %-48s %4d / %4d' % tuple(r))

    info = live.set_index('TOI')
    for d in (planets, fps):
        d['rs'] = d.TOI.map(info['Stellar Radius (R_Sun)'])
        d['logg'] = d.TOI.map(info['Stellar log(g) (cm/s^2)'])
    wd = pd.read_csv(a.wander)
    wander = dict(zip(wd.tic, wd.wander_ppm))
    planets, fps = classify(planets, wander), classify(fps, wander)

    # restless = top third by wander among eligible non-big, non-long stars of both classes together
    rest = pd.concat([planets[planets.stratum == 'rest'], fps[fps.stratum == 'rest']])
    measured = rest[rest.wander_ppm.notna()]
    cut = float(np.quantile(measured.wander_ppm, 1 - rules['strata']['restless']['wander_top_fraction']))
    unmeasured = int(rest.wander_ppm.isna().sum())
    for d in (planets, fps):
        r = d.stratum == 'rest'
        d.loc[r & d.wander_ppm.ge(cut), 'stratum'] = 'restless'
        d.loc[r & d.wander_ppm.lt(cut), 'stratum'] = 'ordinary'
    planets = planets[planets.stratum != 'rest']          # unmeasured wander: left out
    fps = fps[fps.stratum != 'rest']
    avail = {'planets': planets.stratum.value_counts().to_dict(), 'false_positives': fps.stratum.value_counts().to_dict()}
    print('wander cutoff (ppm)', round(cut, 1), 'unplaceable (no light curve)', unmeasured)
    print('eligible by stratum', avail)
    if a.dry_run:
        return

    out_csv = os.path.join(FOLDER, 'data', 'sample.csv')
    kp = os.path.join(SEALED, 'answer_key.json')
    if os.path.exists(out_csv) or os.path.exists(kp):
        sys.exit('the set is drawn once and never redrawn')
    rng = np.random.default_rng(seed)
    picks, short = [], {}
    for cls, pool in (('planets', planets), ('false_positives', fps)):
        for s in ORDER:
            n = rules['quotas'][cls][s]
            e = pool[pool.stratum == s].sort_values(['tic', 'TOI']).reset_index(drop=True)
            take = min(n, len(e))
            if take < n:
                short[f'{cls}/{s}'] = dict(wanted=n, eligible=len(e))
            idx = np.sort(rng.choice(len(e), take, replace=False)) if take else []
            sub = e.iloc[idx].copy()
            sub['label'] = 'planet' if cls == 'planets' else 'false_positive'
            picks.append(sub)
    pick = pd.concat(picks, ignore_index=True)
    pick = pick.iloc[rng.permutation(len(pick))].reset_index(drop=True)
    pick['blind_id'] = [f'FB-{i + 1:03d}' for i in range(len(pick))]

    sample = pick[['blind_id', 'tic', 'P', 't0_btjd', 'dur_h', 'depth_ppm_toi']].rename(columns={'depth_ppm_toi': 'depth_ppm'})
    sample.to_csv(out_csv, index=False)

    os.makedirs(SEALED, exist_ok=True)
    import secrets
    rows = [dict(blind_id=r.blind_id, tic=int(r.tic), toi=float(r.TOI), disposition=r['TFOPWG Disposition'],
                 label=r.label, stratum=r.stratum) for _, r in pick.iterrows()]
    doc = dict(salt=secrets.token_hex(32), prereg_sha256=h, seed=seed, toi_list_fetched_utc=fetched, stars=rows)
    with open(kp, 'w') as fh:
        json.dump(doc, fh, indent=1)
    os.chmod(kp, 0o444)
    summary = dict(set='FBS-A', prereg_sha256=h, seed=seed, toi_list_fetched_utc=fetched,
                   used_stars=len(used), used_by_source_top={k: len(v) for k, v in sorted(used_by.items(), key=lambda kv: -len(kv[1]))[:12]},
                   funnel_planets_fps=funnel, wander_cutoff_ppm=round(cut, 1), restless_unplaceable_no_light_curve=unmeasured,
                   eligible_by_stratum=avail, drawn_by_stratum={f'{k[0]}/{k[1]}': int(v) for k, v in pick.groupby(['label', 'stratum']).size().items()},
                   shortfalls=short, sample_sha256=sha(out_csv), answer_key_sha256=sha(kp), n_stars=len(pick))
    json.dump(summary, open(os.path.join(FOLDER, 'data', 'draw.json'), 'w'), indent=1, default=str)
    print('sample.csv sha256      ', summary['sample_sha256'])
    print('answer_key.json sha256 ', summary['answer_key_sha256'])
    print('drawn', len(pick), 'shortfalls', short)


if __name__ == '__main__':
    main()
