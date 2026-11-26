"""Rebuild tests/expected_values.json from the project's raw run files (run once; output is committed).

Known answers come from what actually happened, not from this code:
- run-2 stars: the first failed gate recorded in candidate2/data/gate_log.csv by the original gatelib.py;
- TIC 38699429: the run-1 vetting record of the planet candidate, which passed triage;
- TOI 409.01 / TOI 284.01: catalogued false positives that run 3 found at 5x / 4x their period.
SPOC TCE periods come from the shared cache (lccache.tce_tables()).
"""
import json, sys
import pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc

PL = '/mnt/project-files/discovery-tess-planets'
log = pd.read_csv(f'{PL}/candidate2/data/gate_log.csv')
vet = {}
for f in [f'{PL}/candidate2/data/vet10.jsonl', f'{PL}/data/vet2.jsonl', f'{PL}/data/vet1.jsonl']:
    for line in open(f):
        r = json.loads(line); vet.setdefault((f.endswith('vet10.jsonl'), r['tic']), r)
stars = pd.concat([pd.read_csv(f'{PL}/candidate2/data/targets_M10.csv'), pd.read_csv(f'{PL}/data/targets_M.csv')]).drop_duplicates('ID').set_index('ID')
tce = lc.tce_tables()
fetched = tce.attrs.get('fetched_utc', '')

KEEP = ['P', 't0', 'dur_h', 'depth', 'snr', 'odd', 'odd_e', 'even', 'even_e', 'sec05', 'sec05_e', 'ntr',
        'max_ev_frac', 'season_snr', 'oot_chi2', 'rotP', 'rotPow']
def rec(tic, run2):
    V = {k: vet[(run2, tic)][k] for k in KEEP if k in vet[(run2, tic)]}
    s = stars.loc[tic]
    return V, {'rad': float(s.rad), 'mass': float(s.mass)}, sorted(float(p) for p in tce[tce.ticid == tic].tce_period.dropna())

cases = []
picked = log[log.tic == 278139343]
for fail, grp in log[log.fail != 'fail'].groupby('fail'):
    picked = pd.concat([picked, grp.head(2)])
for _, r in picked.drop_duplicates('tic').iterrows():
    tic = int(r.tic)
    if (True, tic) not in vet:
        continue
    V, st, tp = rec(tic, True); V['sde'] = float(r.sde)
    cases.append(dict(name=f'TIC {tic} (run 2)', tic=tic, vet=V, star=st, tce_periods=tp, known_periods=[],
                      expect={'periodic_gates_v1': r.fail}, source='candidate2/data/gate_log.csv (original gatelib.py)'))
V, st, tp = rec(38699429, False)
cases.append(dict(name='TIC 38699429.01 (run 1 planet candidate)', tic=38699429, vet=V, star=st, tce_periods=tp,
                  known_periods=[], expect={'periodic_gates_v1': 'PASS', 'periodic_gates_v2': {'gate': 'G0_stat', 'outcome': 'unmeasured'}},
                  source='data/vet1.jsonl or vet2.jsonl; passed triage in run 1. Run-1 records lack the v2 inputs, so v2 must say unmeasured, never PASS'))
# run 3 harmonic bug: the search locked onto 5x / 4x the catalogued period of known false positives
good = dict(V); good.update(P=8.499)
cases.append(dict(name='TOI 409.01 found at 5x its period (run 3 bug)', vet=good, star=st, tce_periods=[], known_periods=[1.6998],
                  expect={'periodic_gates_v1': 'PASS', 'periodic_gates_v2': {'gate': 'G0b_known', 'outcome': 'fail'}},
                  source='candidate3/PROCESS_NOTES.md; v1 lets it through, v2 must catch it'))
good = dict(V); good.update(P=5.236)
cases.append(dict(name='TOI 284.01 found at 4x its period (run 3 bug)', vet=good, star=st, tce_periods=[], known_periods=[1.3091],
                  expect={'periodic_gates_v1': 'PASS', 'periodic_gates_v2': {'gate': 'G0b_known', 'outcome': 'fail'}},
                  source='candidate3/PROCESS_NOTES.md'))
json.dump(dict(note='Known answers for tools/gates.py. Regenerate with tests/build_known_answers.py; never hand-edit expectations.',
               tce_list_fetched_utc=str(fetched), cases=cases), open('tests/expected_values.json', 'w'), indent=1)
print(len(cases), 'cases')
