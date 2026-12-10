"""Gate the events of s02 the same way for the real (brightening) and upside-down (dip) runs, set the cutoff
from the upside-down run, and summarise the fakes. Gates: the frozen single-dip data-quality gates of
calibration/single_transit_gates_v4.yaml (current frozen version) (C0, C2-C10), measured on the light curve in the orientation searched.
Not used (planet- or catalogue-specific, recorded as not applied): K0, K1, C1 (camera common-mode table), P1, P2;
A1 (asteroids) only for real events above the cutoff. Writes numbers.json and data/events.csv.
Usage: python3 scripts/s04_analyse.py [--verdicts]"""
import sys, os, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
from transit import data, single, sgates, outcome
from s02_search import flip
cal = sgates.load(4)
USE = {'C0', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C10', 'C9'}
TOP = 5
def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (round(max(0, c-h), 3), round(min(1, c+h), 3))

def gate_events(R):
    rows = []
    for r in R:
        if 'error' in r: continue
        L = data.load(r['tic'])
        for kind, LL in (('real', flip(L)), ('null', L)):
            for ev in r[kind][:TOP]:
                m = single.metrics(LL, ev[0], ev[1])
                ch = sgates.evaluate(m, ev, {}, None, {}, None, cal, disabled=())
                fails = [c.test for c in ch if c.test in USE and c.outcome != outcome.PASS]
                rows.append(dict(tic=r['tic'], kind=kind, t=ev[0], dur_h=ev[1], amp=ev[2], ses=ev[3], sector=ev[4],
                                 first_fail=fails[0] if fails else '', n_fail=len(fails)))
    return pd.DataFrame(rows)

if __name__ == '__main__':
    R = [json.loads(l) for l in open(os.path.join(HERE, '../data/search.jsonl'))]
    E = gate_events(R); E.to_csv(os.path.join(HERE, '../data/events.csv'), index=False)
    ok = E[E.first_fail == '']
    nstars = sum('error' not in r for r in R)
    null_ses = {'short': ok[(ok.kind == 'null') & (ok.dur_h < 6)].ses.tolist(), 'long': ok[(ok.kind == 'null') & (ok.dur_h >= 6)].ses.tolist()}
    cc = sgates.ses_cutoffs(cal, nstars, null_ses)
    cut = {'short_lt6h': float(cc['short']), 'long_6h_plus': float(cc['long'])}
    def above(x): return x.ses > np.where(x.dur_h < 6, cut['short_lt6h'], cut['long_6h_plus'])
    real_surv = ok[(ok.kind == 'real') & above(ok)]
    null_surv = ok[(ok.kind == 'null') & above(ok)]   # empty by construction (cutoff = null max)
    N = {'stars_in_sample': len(pd.read_csv(os.path.join(HERE, '../data/sample.csv'))), 'stars_searched': sum('error' not in r for r in R), 'unmeasured': sum('error' in r for r in R),
         'cutoffs_from_null': cut, 'events_real': int((E.kind == 'real').sum()), 'events_null': int((E.kind == 'null').sum()),
         'real_pass_quality_gates': int(((E.kind == 'real') & (E.first_fail == '')).sum()),
         'null_pass_quality_gates': int(((E.kind == 'null') & (E.first_fail == '')).sum()),
         'real_first_fail_counts': E[(E.kind == 'real') & (E.first_fail != '')].first_fail.value_counts().to_dict(),
         'real_above_cutoff': real_surv[['tic', 't', 'dur_h', 'amp', 'ses']].to_dict('records')}
    ok_r = [r for r in R if 'error' not in r]
    amp = np.array([r['amp_pred'] for r in ok_r]); dur = np.array([r['dur_pred_h'] for r in ok_r])
    span = np.array([r['span_d'] for r in ok_r]); sd = np.array([r['sd30'] or np.nan for r in ok_r])
    N['predicted'] = {'amp_pct_median': float(np.median(amp) * 100), 'amp_pct_10_90': [float(x*100) for x in np.percentile(amp, [10, 90])],
                      'dur_h_median': float(np.median(dur)), 'dur_h_10_90': [float(x) for x in np.percentile(dur, [10, 90])]}
    # chance a pulse falls in the data: sectors * ~25 d of data / period (capped at 1); edge-on chance R*/a
    P = pd.read_csv(os.path.join(HERE, '../data/sample.csv')).set_index('tic')
    cover = np.array([min(1, r['n_sectors'] * 25 / P.loc[r['tic'], 'period']) for r in ok_r])
    pedge = np.array([min(1, r['rad'] / r['a_rsun']) for r in ok_r])
    N['expected_pulses_in_data_if_all_edge_on'] = float(cover.sum())
    N['expected_lensing_stars_seen'] = float((cover * pedge / np.sin(np.radians(10))).sum())  # inclination already cut to 80-100 deg
    path = os.path.join(HERE, '../data/inject.jsonl')
    if os.path.exists(path):
        I = pd.DataFrame([json.loads(l) for l in open(path)]); I = I[I.get('amp').notna()] if 'amp' in I else I
        inj = {}
        for a, g in I.groupby('amp'):
            d_ = g.ev_dur_h.fillna(g.dur_h)
            c = np.where(d_ < 6, cut['short_lt6h'], cut['long_6h_plus'])
            k = int(((g.ses > c) & (g.first_fail == '')).sum()); n = len(g)
            inj[f'{a*100:g}%'] = {'found': k, 'planted': n, 'wilson95': wilson(k, n), 'found_any_ses5': int((g.ses > 5).sum()), 'found_before_gates': int((g.ses > c).sum()),
                                 'first_fail': g[g.first_fail != ''].first_fail.value_counts().to_dict()}
        N['fakes'] = inj
    json.dump(outcome.jsonable(N), open(os.path.join(HERE, '../numbers.json'), 'w'), indent=1)
    print(json.dumps(outcome.jsonable(N), indent=1))
