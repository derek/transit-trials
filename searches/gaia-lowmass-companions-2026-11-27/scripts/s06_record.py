"""Write the verdicts rows (shared table) and data/numbers.json from the raw run files.
   cd data && TT_MODEL=... python3 ../scripts/s06_record.py [--record]"""
import sys, os, json, glob, collections
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
import numpy as np, pandas as pd
from transit import record
from transit.outcome import Check
MODEL = os.environ.get('TT_MODEL')
SAMPLE = 'gaia-dr3-lowmass-companions'
R = {}
for f in sorted(glob.glob('run/search_*.jsonl')):
    for l in open(f):
        r = json.loads(l); R[r['tic']] = r
SG = [json.loads(l) for l in open('run/single_gated.jsonl')]
WT = [json.loads(l) for l in open('run/window_triage.jsonl')]
_best = {}
for w in WT:                     # one signal per star and sign: the strongest window peak (first jobs vetted all 3)
    k = (w['tic'], w['invert'])
    if 'peak' in w and (k not in _best or w['peak']['power'] > _best[k]['peak']['power']):
        _best[k] = w
WT = list(_best.values()) + [w for w in WT if 'peak' not in w]
C = pd.read_csv('coverage.csv')
N = {}
N['stars'] = len(R); N['with_tess_spoc'] = sum('dip' in r for r in R.values())
N['unmeasured_no_lc'] = sum('unmeasured' in r for r in R.values())
N['window_searched'] = sum(r.get('per') is not None for r in R.values())
# single dips: null cutoff per duration class (max SES of upside-down events passing every gate but SES)
cls = lambda d: 'long_6h_plus' if d >= 6 else 'short_2_to_4h'
frozen = {'short_2_to_4h': 30.93, 'long_6h_plus': 11.03}
nullmax = {k: 0.0 for k in frozen}
for g in SG:
    if g['sign'] == -1 and g['pass_all_but_ses']:
        k = cls(g['event'][1]); nullmax[k] = max(nullmax[k], g['event'][3])
N['single'] = dict(events_ses_gt7_real=sum(g['sign'] == 1 for g in SG), events_ses_gt7_null=sum(g['sign'] == -1 for g in SG),
                   null_pass_all_but_ses=sum(g['sign'] == -1 and g['pass_all_but_ses'] for g in SG),
                   null_max_ses=nullmax, frozen_cut=frozen, cut_used={k: max(frozen[k], nullmax[k]) for k in frozen},
                   real_first_fail=dict(collections.Counter(g['first_fail'] or 'SES' for g in SG if g['sign'] == 1)),
                   real_pass_all_but_ses=[dict(tic=g['tic'], t=g['event'][0], dur_h=g['event'][1], ses=g['event'][3],
                                               depth_ppm=g['event'][2] * 1e6) for g in SG if g['sign'] == 1 and g['pass_all_but_ses']])
N['single']['real_pass_all'] = [x for x in N['single']['real_pass_all_but_ses']
                                if x['ses'] > N['single']['cut_used'][cls(x['dur_h'])]]
# window search: every gate result per peak
first = lambda w: next((o[0] for o in w.get('outcomes', []) if o[1] != 'pass'), None)
for inv in (False, True):
    rows = [w for w in WT if w.get('invert') == inv]
    key = 'window_null' if inv else 'window_real'
    N[key] = dict(peaks=len(rows), verdicts=dict(collections.Counter(w.get('verdict') for w in rows)),
                  first_fail=dict(collections.Counter(first(w) for w in rows)))
    # signals whose only failures are gates a transiting brown dwarf must fail (size > 8 Re, < 3 transits, search SDE)
    soft = {'G3_size', 'G2_ntr', 'G0_stat', 'G0b_tce'}
    N[key]['fail_only_bd_gates'] = [dict(tic=w['tic'], P=w['peak']['P'], depth_ppm=w['peak']['depth'] * 1e6,
                                         fails=[o[0] for o in w['outcomes'] if o[1] != 'pass'])
                                    for w in rows if w.get('outcomes') and all(o[1] == 'pass' or o[0] in soft for o in w['outcomes'])]
    for x, w in zip(N[key]['fail_only_bd_gates'], [w for w in rows if w.get('outcomes') and all(o[1] == 'pass' or o[0] in soft for o in w['outcomes'])]):
        x['power'] = w['peak']['power']; x['snr'] = w['vet'].get('snr'); x['dup_of'] = w.get('dup_of')
N['window_power_floor'] = float(np.percentile([max(p['power'] for p in r['per_inv']) for r in R.values() if r.get('per_inv')], 90))
nb = [x['power'] for x in N['window_null']['fail_only_bd_gates']]
N['window_null_cut'] = max(nb) if nb else N['window_power_floor']
N['window_real_above_cut'] = [x for x in N['window_real']['fail_only_bd_gates'] if x['power'] > N['window_null_cut']]
m = C[C.measured]
N['coverage'] = dict(expected_transiting_isotropic=round(float(C.p_transit.sum()), 3),
                     expected_caught_by_tess=round(float((m.p_transit * m.coverage).sum()), 3),
                     prob_zero_caught=round(float(np.exp(-(m.p_transit * m.coverage).sum())), 3),
                     median_coverage=round(float(m.coverage.median()), 3))
json.dump(N, open('numbers.json', 'w'), indent=1, default=float)
print(json.dumps({k: N[k] for k in ('stars', 'with_tess_spoc', 'unmeasured_no_lc', 'coverage')}, default=float))
print(json.dumps(N['single'], default=float)[:1500])
print('window cut', N['window_null_cut'], 'real above', N['window_real_above_cut'])
for k in ('window_real', 'window_null'):
    print(k, json.dumps(N[k], default=float)[:1500])

if '--record' in sys.argv:
    tv = 'single_transit_gates_v2;periodic_gates_v6'
    real = record.Recorder(SAMPLE, tv, MODEL, source='searches/gaia-lowmass-companions-2026-11-27')
    null = record.Recorder(SAMPLE, tv, MODEL, data_kind='inverted', source='searches/gaia-lowmass-companions-2026-11-27')
    for t, r in R.items():
        if 'unmeasured' in r:
            real.unmeasured(t, 'search.screened', f"no TESS-SPOC light curve ({r['unmeasured']})")
        else:
            real.screened(t, len([e for e in r['dip'] if e[3] > 7]) + len(r.get('per') or []), max([e[3] for e in r['dip']] or [0]))
    for g in SG:
        rec = real if g['sign'] == 1 else null
        sid = f"t={g['event'][0]:.3f}"
        ch = [Check(**c) for c in g['checks']]
        rec.checks(g['tic'], sid, ch)
        bad = next((c for c in ch if c.outcome != 'pass'), None)
        rec.verdict(g['tic'], sid, bad.outcome if bad else 'pass', f'{bad.test} {bad.reason}'.strip() if bad else 'passed all single-dip gates')
    for w in WT:
        if 'peak' not in w:
            continue
        rec = null if w['invert'] else real
        sid = f"P={w['peak']['P']:.4f}d"
        class Res: pass
        res = Res(); res.outcomes = [tuple(o) for o in w['outcomes']]
        rec.periodic(w['tic'], sid, res)
        bad = next((o for o in w['outcomes'] if o[1] != 'pass'), None)
        rec.verdict(w['tic'], sid, bad[1] if bad else 'pass', f'Gaia-window search: {w["verdict"]}')
    print('flushed', real.flush(), null.flush())
