"""Gate the s02 events the same way for the real and upside-down runs with the frozen single-dip data-quality gates
of calibration/single_transit_gates_v4.yaml (C0, C2-C10; as TTS-0153), set the strength cutoff from the
upside-down run (sgates.ses_cutoffs: max of own null and the v4 floor), then mark which events fall in a predicted
DR4 conjunction window (tc +- (3 sigma + duration)). Same window rule for real and upside-down events.
Not applied (planet/catalogue-specific): K0, K1, C1, P1, P2. Writes events.csv and numbers.json."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s02_search import data, single, flip, OUT
from transit import sgates, outcome
cal = sgates.load(4)
USE = {'C0', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C10', 'C9'}
TOP = 10
def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (round(max(0, c-h), 3), round(min(1, c+h), 3))

R = [json.loads(l) for l in open(f'{OUT}/search.jsonl')]
rows = []
for r in R:
    if 'error' in r: continue
    L = data.load(r['tic'])
    for kind, LL in (('real', L), ('null', flip(L))):
        for ev in r[kind][:TOP]:
            m = single.metrics(LL, ev[0], ev[1])
            ch = sgates.evaluate(m, ev, {}, None, {}, None, cal, disabled=())
            fails = [c.test for c in ch if c.test in USE and c.outcome != outcome.PASS]
            inw = [w for w in r['windows'] if abs(ev[0] - w['tc']) < w['half_d']]
            best = min(inw, key=lambda w: abs(ev[0] - w['tc'])) if inw else None
            rows.append(dict(tic=r['tic'], kind=kind, t=ev[0], dur_h=ev[1], amp=ev[2], ses=ev[3], sector=ev[4],
                             first_fail=fails[0] if fails else '', n_fail=len(fails), in_window=bool(inw),
                             window_conj=best['conj'] if best else '', window_dt_d=(ev[0] - best['tc']) if best else None,
                             window_half_d=best['half_d'] if best else None))
E = pd.DataFrame(rows); E.to_csv(f'{OUT}/events.csv', index=False)
ok = E[E.first_fail == '']; nstars = sum('error' not in r for r in R)
null_ses = {'short': ok[(ok.kind == 'null') & (ok.dur_h < 6)].ses.tolist(), 'long': ok[(ok.kind == 'null') & (ok.dur_h >= 6)].ses.tolist()}
cc = sgates.ses_cutoffs(cal, nstars, null_ses)
cut = {'short_lt6h': float(cc['short']), 'long_6h_plus': float(cc['long'])}
above = lambda x: x.ses > np.where(x.dur_h < 6, cut['short_lt6h'], cut['long_6h_plus'])
S = pd.read_csv(f'{OUT}/sample_all_solutions.csv')
ok_r = [r for r in R if 'error' not in r]
# window coverage: windows narrow enough to mean something (3 sigma + duration < P/4) and with data at the centre
Sx = S.drop_duplicates('tic').set_index('tic')
narrow_core = [w for r in ok_r for w in r['windows'] if w['half_d'] < Sx.loc[r['tic'], 'P'] / 4 and w['n_core'] > 0]
N = {'stars_in_slice': int(S.tic.nunique()),
     'dr4_match': S.drop_duplicates('tic').match.value_counts().to_dict(),
     'stars_with_dr4_windows': int(len({r['tic'] for r in ok_r if r['windows']})),
     'stars_searched_qlp': nstars, 'unmeasured': {k: v for k, v in pd.Series([r['error'][:60] for r in R if 'error' in r]).value_counts().items()},
     'qlp_sectors': int(sum(r['n_sectors'] for r in ok_r)),
     'cutoffs_from_null': cut,
     'events_real': int((E.kind == 'real').sum()), 'events_null': int((E.kind == 'null').sum()),
     'real_pass_quality_gates': int(((E.kind == 'real') & (E.first_fail == '')).sum()),
     'null_pass_quality_gates': int(((E.kind == 'null') & (E.first_fail == '')).sum()),
     'real_first_fail_counts': E[(E.kind == 'real') & (E.first_fail != '')].first_fail.value_counts().to_dict(),
     'real_in_window_pass_gates': ok[(ok.kind == 'real') & ok.in_window][['tic', 't', 'dur_h', 'amp', 'ses', 'window_conj', 'window_dt_d', 'window_half_d']].to_dict('records'),
     'null_in_window_pass_gates': int(((ok.kind == 'null') & ok.in_window).sum()),
     'real_above_cutoff': ok[(ok.kind == 'real') & above(ok)][['tic', 't', 'dur_h', 'amp', 'ses', 'in_window']].to_dict('records'),
     'null_above_cutoff': int(((ok.kind == 'null') & above(ok)).sum()),
     'windows_narrow_with_data_at_centre': len(narrow_core),
     'stars_with_narrow_window_data_at_centre': len({r['tic'] for r in ok_r for w in r['windows'] if w['half_d'] < Sx.loc[r['tic'], 'P'] / 4 and w['n_core'] > 0}),
     'stars_with_any_data_at_a_predicted_centre': len({r['tic'] for r in ok_r for w in r['windows'] if w['n_core'] > 0})}
path = f'{OUT}/inject.jsonl'
if os.path.exists(path):
    I = pd.DataFrame([json.loads(l) for l in open(path)]); I = I[I['size'].notna()]
    inj = {}
    for s_, g in I.groupby('size'):
        d_ = g.ev_dur_h.fillna(g.dur_h); c = np.where(d_ < 6, cut['short_lt6h'], cut['long_6h_plus'])
        k = int(((g.ses > c) & (g.first_fail == '')).sum()); n = len(g)
        inj[s_] = {'found': k, 'planted': n, 'wilson95': wilson(k, n), 'found_before_gates': int((g.ses > c).sum()),
                   'first_fail': g[g.first_fail != ''].first_fail.value_counts().to_dict(), 'depth_pct_median': float(g.depth.median() * 100)}
    N['fakes'] = inj
json.dump(outcome.jsonable(N), open(f'{OUT}/numbers.json', 'w'), indent=1)
print(json.dumps(outcome.jsonable(N), indent=1))
