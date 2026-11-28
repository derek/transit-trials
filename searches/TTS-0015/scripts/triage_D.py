"""Apply crumbling-planet gates. Usage: triage_D.py cal.yaml targets.csv real.jsonl null.jsonl out_prefix
Detection statistic (as run 3): dip/bump ratio = S(peak) in the real run / max S of the same star's
upside-down run. Null: S_max(upside-down) / S_max(real) for each star; the cutoff is the null maximum."""
import sys, json, math, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/work/exo'); sys.path.insert(0, '/home/user/transit-trial/tools')
sys.path.insert(0, '/mnt/project-files/shared-data')
import cometgates as CG, gates as PG, lccache as lc, single_share as SS

cal = CG.load(sys.argv[1]); pcal = PG.load('periodic_gates', 3)
T = pd.read_csv(sys.argv[2]).set_index('ID')
ORDER = ['G0_ratio', 'G0b_known', 'G1_secondary', 'G1_oot', 'G2_count', 'G3_depth', 'G4_duration', 'G1_single']


def read(fn):
    return {r['tic']: r for r in (json.loads(l) for l in open(fn))}


def known_periods():
    toi = lc.toi_table(); ctoi = lc.ctoi_table(); tce = lc.tce_tables()
    K = {}
    for df, tc, pc in ((toi, 'TIC ID', 'Period (days)'), (ctoi, 'TIC ID', 'Period (days)'), (tce, 'ticid', 'tce_period')):
        for tic, P in zip(df[tc], df[pc]):
            try:
                K.setdefault(int(tic), []).append(float(P))
            except (TypeError, ValueError):
                pass
    dates = {'toi': toi.attrs.get('fetched_utc'), 'ctoi': ctoi.attrs.get('fetched_utc'),
             'tce': tce.attrs.get('fetched_utc') or 'shared spoc_tce_key.parquet (2026-11-26)'}
    return K, dates


if __name__ == '__main__':
    R = read(sys.argv[3]); N = read(sys.argv[4]); out = sys.argv[5]
    K, dates = known_periods()
    rows, nullr = [], []
    for tic, r in R.items():
        n = N.get(tic)
        if not (r.get('err') or n is None or n.get('err')) and r['Smax'] > 0 and n['Smax'] > 0:
            nullr.append({'tic': tic, 'null_ratio': n['Smax'] / r['Smax'], 'Pnull': n['peaks'][0]['P'] if n['peaks'] else np.nan})
    NR = pd.DataFrame(nullr)
    if cal['crumble']['ratio_min'] is None:
        cal['crumble']['ratio_min'] = float(NR.null_ratio.max())
        print('ratio_min not frozen yet: using the null maximum', cal['crumble']['ratio_min'])
    for tic, r in R.items():
        n = N.get(tic)
        if r.get('err') or n is None or n.get('err') or not (r['Smax'] > 0 and n['Smax'] > 0):
            rows.append({'tic': tic, 'first_fail': 'unmeasured', 'reason': (r.get('err') or (n or {}).get('err') or 'no null or empty search')})
            continue
        for rank, p in enumerate(r['peaks']):
            ratio = p['S'] / n['Smax']
            kn = PG.period_match(p['P'], K.get(tic, []), pcal)
            rho = T.loc[tic, 'rho'] if tic in T.index else None
            g = CG.crumble_gates(p, ratio, kn, cal, rho)
            d = {'tic': tic, 'rank': rank, 'ratio': ratio, 'known': kn, 'class': CG.crumble_class(p, cal), **g,
                 'first_fail': CG.first_fail(g, ORDER)}
            d.update({k: v for k, v in p.items() if k != 'sec_depths'})
            d['sec_depths'] = json.dumps(p.get('sec_depths'))
            rows.append(d)
    D = pd.DataFrame(rows)
    # G1_single needs the light curve again: measure it only where every other gate passed
    need = D[D.first_fail == 'G1_single']
    if len(need):
        sh = SS.shares(need).set_index(['tic', 'rank'])
        for i in need.index:
            v = sh.loc[(D.at[i, 'tic'], D.at[i, 'rank']), 'single_share']
            D.at[i, 'single_share'] = v
            D.at[i, 'G1_single'] = CG._cmp(v, lambda x: x < cal['crumble']['single_share_max'])
            D.at[i, 'first_fail'] = None if D.at[i, 'G1_single'] == 'pass' else 'G1_single'
    D.to_csv(out + '_peaks.csv', index=False); NR.to_csv(out + '_null.csv', index=False)
    print('lists:', dates)
    print('stars', len(R), 'null ratios: max', NR.null_ratio.max(), '99.9%', NR.null_ratio.quantile(0.999))
    print('first failed gate:', D.first_fail.fillna('PASS').value_counts().to_dict())
    ok = D[D.first_fail.isna()]
    print('pass all gates:', len(ok), ok['class'].value_counts().to_dict())
