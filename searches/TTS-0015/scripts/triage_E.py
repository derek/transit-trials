"""Apply the exocomet gates to search output. Usage: triage_E.py cal.yaml real.jsonl null.jsonl out_prefix
Writes <prefix>_events.csv (every event with SES >= metric threshold, all gate results, first failed gate)."""
import sys, json, numpy as np, pandas as pd
from scipy.stats import poisson
sys.path.insert(0, '/home/user/work/exo'); import cometgates as CG

cal = CG.load(sys.argv[1])
ORDER = ['C0_metrics', 'C1_common_mode', 'C2_coverage', 'C3_edge', 'C4_flags', 'C5_background',
         'C6_centroid', 'C7_sap', 'C8_flare', 'P1_depth', 'S1_asymmetry', 'R1_repeats']


def read(fn):
    ev, secs, errs = [], [], []
    for l in open(fn):
        r = json.loads(l)
        if r.get('err'):
            errs.append(r); continue
        ev += r['ev']
        for s in r['secs']:
            secs.append(dict(s, tic=r['tic']))
    return pd.DataFrame(ev), pd.DataFrame(secs), errs


def common_mode(E, win):
    """Poisson p of seeing >= k other stars' events (SES >= 5) within +-win d on the same sector+camera."""
    p = np.ones(len(E))
    for (s, cam), grp in E.groupby(['s', 'cam']):
        t = grp.t0.values; tic = grp.tic.values
        span = max(t.max() - t.min(), 20.0)
        nstar = len(set(tic))
        lam_per = (len(t) / span) * 2 * win          # expected events from all stars in the window
        for i, idx in enumerate(grp.index):
            m = (np.abs(t - t[i]) <= win) & (tic != tic[i])
            k = len(set(tic[m]))
            lam = lam_per * (nstar - 1) / max(nstar, 1)
            p[E.index.get_loc(idx)] = poisson.sf(k - 1, lam) if k > 0 else 1.0
    return p


def triage(fn, kind):
    E, S, errs = read(fn)
    E['kind'] = kind
    E['cm_p'] = common_mode(E, cal['comet']['common_mode_win_d'])
    M = E[E.ses >= cal['comet']['metrics_ses_min']].copy()
    byst = {k: v for k, v in E.groupby('tic')}
    rows = []
    for e in M.to_dict('records'):
        o = byst[e['tic']]
        e['n_repeat'] = int(((o.ti == e['ti']) & (o.te == e['te']) & (o.ses >= cal['comet']['repeat_ses_frac'] * e['ses'])
                             & (np.abs(o.t0 - e['t0']) > 1.5)).sum())
        g = CG.comet_gates(e, e['cm_p'], cal, e['n_repeat'])
        e.update(g); e['first_fail'] = CG.first_fail(g, ORDER)
        rows.append(e)
    return pd.DataFrame(rows).assign(kind=kind), E, S, errs


if __name__ == '__main__':
    out = sys.argv[4]
    R, Er, Sr, er = triage(sys.argv[2], 'real')
    N, En, Sn, en = triage(sys.argv[3], 'inverted')
    A = pd.concat([R, N]); A.to_csv(out + '_events.csv', index=False)
    for k, D in (('real', R), ('inverted', N)):
        ok = D[D.first_fail.isna()]
        print(k, 'events', len(D), 'pass all gates', len(ok), 'stars', ok.tic.nunique(),
              'max SES passing', round(ok.ses.max(), 2) if len(ok) else None)
        print('  first failed gate:', D.first_fail.fillna('PASS').value_counts().to_dict())
    print('errors real/null', len(er), len(en))
