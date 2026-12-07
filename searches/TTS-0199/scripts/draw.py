"""Draw fresh blind set B and seal its answer key (rules: prereg/PREREGISTRATION.md).

    python3 draw.py [--dry-run]

Reads the frozen inputs in the project folder (blind-test/FBS-B/inputs/, made by build_inputs.py) and refuses any whose
SHA-256 differs from the one written in the preregistration. Writes data/sample.csv (no labels, no strata) and
data/draw.json into this search folder, and the answer key into the project folder only. Prints counts and hashes,
never the mapping from blind id to label.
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
BASE = '/mnt/project-files/blind-test/FBS-B'
INPUTS, SEALED = os.path.join(BASE, 'inputs'), os.path.join(BASE, 'sealed')


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def tags(d, sec, info):
    """Label-free facts about each star's data, from the archives' target lists and the TOI list's star columns."""
    d = d.copy()
    get = lambda k, t: sorted(sec[k].get(str(int(t)), []))
    d['n_ffi'] = d.tic.map(lambda t: len(get('spoc', t)))
    d['n_2min'] = d.tic.map(lambda t: len(get('twomin', t)))
    d['n_qlp'] = d.tic.map(lambda t: len(get('qlp', t)))
    d['n_any'] = d.tic.map(lambda t: len(set(get('spoc', t)) | set(get('twomin', t)) | set(get('qlp', t))))
    d['ffi_14_26'] = d.tic.map(lambda t: any(14 <= s <= 26 for s in get('spoc', t)))
    d['ffi_span'] = d.tic.map(lambda t: (get('spoc', t)[-1] - get('spoc', t)[0]) if get('spoc', t) else 0)
    rs, lg = d.TOI.map(info['Stellar Radius (R_Sun)']), d.TOI.map(info['Stellar log(g) (cm/s^2)'])
    d['big_star'] = ((rs >= 1.5) | (lg < 4.1)).fillna(False)
    return d


def stratum(d, R):
    S = R['strata']
    ffi = d.n_ffi >= S['north_y2']['ffi_sectors_min']
    out = np.where(~ffi, 'other_lc',
                   np.where(d.ffi_14_26, 'north_y2',
                            np.where(d.ffi_span >= S['gap_year']['ffi_span_sectors_min'], 'gap_year', 'short_span')))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    R = fs.rules_of(PREREG)
    seed, h = fs.seed_of(PREREG), sha(PREREG)
    for f, want in R['inputs'].items():
        if sha(os.path.join(INPUTS, f)) != want:
            sys.exit(f'input {f} does not match the hash in the preregistration: draw nothing')
    print('prereg sha256', h, 'seed', seed)
    live = pd.read_pickle(os.path.join(INPUTS, 'toi.pkl'))
    fetched = live.attrs.get('fetched_utc', 'unknown')
    used_by = {k: set(v) for k, v in json.load(open(os.path.join(INPUTS, 'used.json'))).items()}
    used = fs.union(used_by)
    sec = json.load(open(os.path.join(INPUTS, 'sectors.json')))
    spoc = {int(t): len(v) for t, v in sec['spoc'].items()}
    key = pd.read_csv(fs.ANSWER_KEY)
    rules = dict(toi_pool=R['toi_pool'], star_pool=dict(spoc_ffi_sectors_min=0))
    P, F, funnel = fs.toi_pools(key, live, rules, used, spoc)
    funnel = [r for r in funnel if 'TESS-SPOC' not in r[0]]          # the data rule of this set is applied below

    # planets: also in the NASA Exoplanet Archive confirmed table, same star, period within 1%
    ps = pd.read_csv(os.path.join(INPUTS, 'pscomppars.csv'))
    ps['tic'] = pd.to_numeric(ps.tic_id.astype(str).str.extract(r'(\d+)')[0], errors='coerce')
    tol = R['toi_pool']['planet_archive_period_tol']
    by = ps.groupby('tic').pl_orbper.apply(list).to_dict()
    P = P[[any(abs(q / r.P - 1) < tol for q in by.get(r.tic, []) if q == q) for r in P.itertuples()]]
    funnel.append(['planet confirmed in the NASA Exoplanet Archive at the TOI period', len(P), len(F)])

    info = live.set_index('TOI')
    P, F = tags(P, sec, info), tags(F, sec, info)
    nmin = R['star_pool']['sectors_any_min']
    P, F = P[P.n_any >= nmin], F[F.n_any >= nmin]
    funnel.append([f'>= {nmin} sectors of TESS-SPOC full-frame, 2-minute or QLP light curves', len(P), len(F)])
    P['stratum'], F['stratum'] = stratum(P, R), stratum(F, R)
    for r in funnel:
        print('  %-70s %4d / %4d' % tuple(r))
    avail = {'planets': P.stratum.value_counts().to_dict(), 'false_positives': F.stratum.value_counts().to_dict()}
    print('eligible by stratum', avail)
    if a.dry_run:
        return

    out_csv = os.path.join(FOLDER, 'data', 'sample.csv')
    kp = os.path.join(SEALED, 'answer_key.json')
    if os.path.exists(out_csv) or os.path.exists(kp):
        sys.exit('the set is drawn once and never redrawn')
    rng = np.random.default_rng(seed)
    picks, short = [], {}
    for cls, pool in (('planets', P), ('false_positives', F)):
        for s in R['strata_order']:
            n = R['quotas'][cls][s]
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
    pick['blind_id'] = [f'FB2-{i + 1:03d}' for i in range(len(pick))]
    sample = pick[['blind_id', 'tic', 'P', 't0_btjd', 'dur_h', 'depth_ppm_toi']].rename(columns={'depth_ppm_toi': 'depth_ppm'})
    sample.to_csv(out_csv, index=False)

    os.makedirs(SEALED, exist_ok=True)
    rows = [dict(blind_id=r.blind_id, tic=int(r.tic), toi=float(r.TOI), disposition=r['TFOPWG Disposition'],
                 label=r.label, stratum=r.stratum, n_ffi=int(r.n_ffi), n_2min=int(r.n_2min), n_qlp=int(r.n_qlp),
                 ffi_14_26=bool(r.ffi_14_26), ffi_span=int(r.ffi_span), big_star=bool(r.big_star))
            for _, r in pick.iterrows()]
    doc = dict(salt=secrets.token_hex(32), prereg_sha256=h, seed=seed, toi_list_fetched_utc=fetched, stars=rows)
    with open(kp, 'w') as fh:
        json.dump(doc, fh, indent=1)
    os.chmod(kp, 0o444)
    left = {cls: {s: max(0, int((pool.stratum == s).sum()) - R['quotas'][cls][s]) for s in R['strata_order']}
            for cls, pool in (('planets', P), ('false_positives', F))}
    summary = dict(set='FBS-B', prereg_sha256=h, seed=seed, toi_list_fetched_utc=fetched, used_stars=len(used),
                   used_by_source_top={k: len(v) for k, v in sorted(used_by.items(), key=lambda kv: -len(kv[1]))[:12]},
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
