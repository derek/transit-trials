"""Draw fresh blind set F (Kepler) and seal its answer key (rules: prereg/PREREGISTRATION.md).

    python3 draw.py [--dry-run]

Refuses inputs whose SHA-256 differs from the preregistration. Writes data/sample.csv (blind ids, no labels, no strata)
and data/draw.json into this folder, the open development half into the project folder (blind-test/FBS-F/dev/) and the
answer key into the project folder only (blind-test/FBS-F/sealed/). Prints counts and hashes, never the mapping from
blind id to label.
"""
import hashlib, json, os, re, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
PREREG = os.path.join(FOLDER, 'prereg', 'PREREGISTRATION.md')
BASE = '/mnt/project-files/blind-test/FBS-F'
INPUTS, SEALED, DEV = BASE + '/inputs', BASE + '/sealed', BASE + '/dev'
BINS = [('small', 0, 4), ('mid', 4, 8), ('giant', 8, 22.4), ('oversize', 22.4, 1e9)]
DEVQ = {'planet': dict(multi=25, small=25, mid=20, giant=5), 'false_positive': dict(small=25, mid=15, giant=20, oversize=20)}
SEALQ = {'planet': dict(multi=60, small=70, mid=50, giant=40), 'false_positive': dict(small=60, mid=40, giant=60, oversize=40)}
GROUP = dict(giant='giant', oversize='giant', small='small', mid='small', multi='multi')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def pool():
    want = dict(re.findall(r'^  (\S+\.(?:csv|json)): ([0-9a-f]{64})$', open(PREREG).read(), re.M))
    for f, h in want.items():
        if sha(os.path.join(INPUTS, f)) != h:
            sys.exit(f'input {f} does not match the preregistration: draw nothing')
    k = pd.read_csv(INPUTS + '/koi.csv')
    ex = set(json.load(open(INPUTS + '/excluded.json'))['excluded_kepid'])
    k = k[~k.kepid.isin(ex) & k.koi_disposition.isin(['CONFIRMED', 'FALSE POSITIVE']) & k.koi_period.between(.5, 400)
          & (k.koi_model_snr >= 10) & k.koi_duration.notna() & k.koi_time0bk.notna()].copy()
    k['label'] = np.where(k.koi_disposition == 'CONFIRMED', 'planet', 'false_positive')
    both = set(k[k.label == 'planet'].kepid) & set(k[k.label == 'false_positive'].kepid)
    k = k[~k.kepid.isin(both)]
    k = k.sort_values(['kepid', 'koi_model_snr']).drop_duplicates('kepid', keep='first')     # weakest signal per star
    def stratum(r):
        if r.label == 'planet' and r.koi_count >= 2:
            return 'multi'
        for n, lo, hi in BINS:
            if lo <= (r.koi_prad if r.koi_prad == r.koi_prad else 0) < hi:
                return n
        return 'small'
    k['stratum'] = k.apply(stratum, axis=1)
    k['fp_reason'] = np.where(k.label == 'planet', '', np.where((k.koi_fpflag_ss == 1) | (k.koi_fpflag_ec == 1), 'eclipse',
                                                                np.where(k.koi_fpflag_co == 1, 'centroid', 'not_transit_like')))
    return k.reset_index(drop=True), len(ex), len(both)


def take(k, quota, rng, short):
    out = []
    for lab, q in quota.items():
        for s, n in q.items():
            c = k[(k.label == lab) & (k.stratum == s)]
            m = min(n, len(c))
            if m < n:
                short[f'{lab}/{s}'] = [n, m]
            out.append(c.iloc[rng.choice(len(c), m, replace=False)] if m else c.iloc[:0])
    return pd.concat(out)


def main():
    dry = '--dry-run' in sys.argv
    seed = int(sha(PREREG)[:16], 16)
    rng = np.random.default_rng(seed)
    k, nex, nboth = pool()
    avail = k.groupby(['label', 'stratum']).size().to_dict()
    short = {}
    dev = take(k, DEVQ, rng, short)
    rest = k[~k.kepid.isin(dev.kepid)]
    seal = take(rest, SEALQ, rng, short)
    reserve = rest[~rest.kepid.isin(seal.kepid)]
    seal = seal.sample(frac=1, random_state=int(seed % 2**31)).reset_index(drop=True)
    seal['blind_id'] = [f'FB6-{i + 1:03d}' for i in range(len(seal))]
    summary = dict(set='FBS-F', prereg_sha256=sha(PREREG), seed=seed, kepler_stars_excluded=nex, stars_in_both_classes_dropped=nboth,
                   pool={f'{a}/{b}': int(v) for (a, b), v in avail.items()},
                   dev_drawn={f'{a}/{b}': int(v) for (a, b), v in dev.groupby(['label', 'stratum']).size().items()},
                   sealed_drawn={f'{a}/{b}': int(v) for (a, b), v in seal.groupby(['label', 'stratum']).size().items()},
                   reserve={f'{a}/{b}': int(v) for (a, b), v in reserve.groupby(['label', 'stratum']).size().items()},
                   shortfalls=short, n_stars=len(seal), n_dev=len(dev))
    if dry:
        print(json.dumps(summary, indent=1)); return
    os.makedirs(SEALED, exist_ok=True); os.makedirs(DEV, exist_ok=True)
    kp = SEALED + '/answer_key.json'
    if os.path.exists(kp):
        sys.exit('answer key already exists: never redraw')
    cols = ['label', 'stratum', 'fp_reason', 'kepoi_name', 'koi_model_snr', 'koi_prad', 'koi_count']
    key = {r.blind_id: dict(kepid=int(r.kepid), group=GROUP[r.stratum], **{c: (r[c] if isinstance(r[c], str) else float(r[c])) for c in cols})
           for _, r in seal.iterrows()}
    json.dump(key, open(kp, 'w'), indent=1)
    dev.assign(group=dev.stratum.map(GROUP))[['kepid', 'kepoi_name', 'label', 'stratum', 'group', 'fp_reason', 'koi_period', 'koi_time0bk',
                                               'koi_duration', 'koi_depth', 'koi_prad', 'koi_model_snr', 'koi_count']].to_csv(DEV + '/dev_half.csv', index=False)
    sm = pd.DataFrame(dict(blind_id=seal.blind_id, kepid=seal.kepid, P=seal.koi_period.round(7), t0_bkjd=seal.koi_time0bk.round(5),
                           dur_h=seal.koi_duration.round(4), depth_ppm=seal.koi_depth))
    sm.to_csv(os.path.join(FOLDER, 'data', 'sample.csv'), index=False)
    summary['sample_sha256'] = sha(os.path.join(FOLDER, 'data', 'sample.csv')); summary['answer_key_sha256'] = sha(kp)
    summary['dev_half_sha256'] = sha(DEV + '/dev_half.csv')
    json.dump(summary, open(os.path.join(FOLDER, 'data', 'draw.json'), 'w'), indent=1)
    print(json.dumps({k2: v for k2, v in summary.items() if k2 not in ('pool',)}, indent=1))


if __name__ == '__main__':
    main()
