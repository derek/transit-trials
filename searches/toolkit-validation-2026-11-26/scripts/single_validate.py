"""Single-dip validation of the toolkit (v2 gates) against the single-transit run (v1 gates).

  python3 single_validate.py events OUT.csv    # real dips + upside-down null, SES >= 15, gates without A1/SES
  python3 single_validate.py events_long OUT.csv  # long dips (>= 6 h), 10 <= SES < 15: for the long-dip cutoff
  python3 single_validate.py inject OUT.csv    # 600 planted single dips in 300 random sample stars

The camera-wide common-mode table (gate C1) needs every star's events; it is rebuilt from the
single-transit run's events.jsonl.gz (same search code), since only part of the 12,820-star sample
is re-downloaded here. v1 metrics/gates are the original gatelib.py, imported read-only.
"""
import gzip, json, os, sys
import numpy as np, pandas as pd
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from transit import data, single, sgates, known, inject  # noqa: E402
sys.path.insert(0, '/mnt/project-files/discovery-tess-planets/single-transit/scripts')
import gatelib as V1  # noqa: E402

CASE = os.path.join(ROOT, 'cases/TIC193980106/data')
D = [json.loads(l) for l in gzip.open(os.path.join(CASE, 'events.jsonl.gz'))]
CAMS = {int(d['tic']): {int(s): c for s, c in d['cam'].items()} for d in D}
EVS = {int(d['tic']): [tuple(e) for k in ('dip', 'inv') for e in d[k]] for d in D}
TABLE = single.camera_events(EVS, CAMS)
TG = pd.read_csv(os.path.join(CASE, 'targets.csv')).set_index('ID')
CAL = sgates.load(2)
SAMPLES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/single_samples.json')))
SES_MIN = 15.0
METRIC_KEYS = ['cov_in', 'cov_L', 'cov_R', 'edge_d', 'n_badflag', 'bkg_z', 'cen_z', 'asym_z', 'flare_n', 'dep_z',
               'depth', 'var_ratio', 'tc', 'bump_max']


def gate_both(L, tic, e, sign, kn):
    st = dict(rad=float(TG.loc[tic].rad), mass=float(TG.loc[tic].mass))
    cam = CAMS.get(tic, {}).get(e[4])
    p = single.common_mode_p(TABLE, tic, e[0], e[4], cam)
    knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]) if sign > 0 else False)
    if sign < 0:
        knd['host'] = False                      # the null can't match real catalogues
    m2 = single.metrics(L, e[0], e[1], sign)
    ch = sgates.evaluate(m2, e, st, p, knd, None, CAL, disabled=('A1', 'SES'))
    f2 = next((c.test for c in ch if c.outcome != 'pass'), 'PASS')
    try:
        m1 = V1.metrics(L, e[0], e[1], sign)
    except Exception:
        m1 = {'ok': False}
    f1, _ = V1.evaluate(m1, e, st, p, dict(toi=bool(knd['host']), tce_epoch=bool(knd['tce_epoch'])))
    row = dict(tic=tic, run='dip' if sign > 0 else 'inv', t=e[0], dur_h=e[1], depth_box=e[2], ses=e[3], sector=e[4],
               cm_p=p, fail_v2=f2, fail_v1=f1.split(' ')[0])
    row.update({f'v2_{k}': m2.get(k) for k in METRIC_KEYS})
    return row


SES_RANGE = (SES_MIN, 1e9)
MIN_DUR = 0.0


def one_star(tic):
    out = []
    try:
        L = data.load(tic)
    except data.Unavailable as ex:
        return [dict(tic=tic, run='ERR', fail_v2=f'unavailable: {ex}')]
    kn = known.for_star(tic)
    for sign in (1, -1):
        for e in single.search(L, sign, thr=5.0):
            if SES_RANGE[0] <= e[3] < SES_RANGE[1] and e[1] >= MIN_DUR:
                out.append(gate_both(L, tic, e, sign, kn))
    return out


def one_inj(args):
    tic, seed = args
    r = np.random.default_rng(seed)
    try:
        L = data.load(tic)
    except data.Unavailable as ex:
        return dict(tic=tic, found=False, fail_v2='unavailable', fail_v1='unavailable')
    tc = inject.random_good_time(L, r); dur = r.uniform(3, 12); dep = 10 ** r.uniform(np.log10(5e-4), np.log10(1e-2))
    L2 = inject.single(L, tc, dur, dep)
    ev = single.search(L2, 1, thr=5.0)
    hit = [e for e in ev if abs(e[0] - tc) < dur / 48 + 0.1]
    base = dict(tic=tic, tc=tc, dur=dur, dep=dep)
    if not hit:
        return dict(base, found=False, ses=np.nan, fail_v2='not found', fail_v1='not found')
    kn = dict(host=False, tce_epochs=[])        # planted dips are new by construction
    row = gate_both(L2, tic, hit[0], 1, kn)
    return dict(base, found=True, ses=hit[0][3], ev_dur=hit[0][1], fail_v2=row['fail_v2'], fail_v1=row['fail_v1'],
                **{k: row[k] for k in row if k.startswith('v2_')})


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    if mode == 'events_long':
        SES_RANGE, MIN_DUR = (10.0, 15.0), 6.0
    with Pool(3) as pool:
        if mode == 'events':
            tics = sorted(set(SAMPLES['null']) | set(SAMPLES['dip']) | {193980106})
            rows = [r for rs in pool.imap_unordered(one_star, tics, chunksize=4) for r in rs]
        elif mode == 'events_long':      # long dips (>= 6 h) with 10 <= SES < 15, both runs
            tics = sorted({int(d['tic']) for d in D for k in ('dip', 'inv') for e in d[k] if 10 <= e[3] < 15 and e[1] >= 6})
            rows = [r for rs in pool.imap_unordered(one_star, tics, chunksize=4) for r in rs]
        else:
            args = [(int(t), 1000 + i) for i, t in enumerate(SAMPLES['inj'] + SAMPLES['inj'])]
            rows = list(pool.imap_unordered(one_inj, args, chunksize=4))
    pd.DataFrame(rows).to_csv(out, index=False)
    print('done', len(rows))
