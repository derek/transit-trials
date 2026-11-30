"""TTS-0086 step 7: one verdicts row per star and test (real and upside-down)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd, pandas as pd
cuts = json.load(open('cutoffs.json'))['cuts']
sig = pd.read_csv('signals.csv')
WHY = {420114772: "0.3382 d and the other passing periods (0.3865, 0.4349, 0.5315, 0.6281 d) are 7/5, 8/5, 9/5, 11/5 and 13/5 of 0.24159 d, which NASA's SPOC pipeline already lists 26 times as TCEs (0.2415-0.2416 d); the star is a ~7,000 K pulsating star (Fetherolf+2023 sinusoid 0.0483 d; Dholakia+2025 phase-modulation binary catalogue). Not a new period; whether 0.2416 d is pulsation or a second pair is not settled in this run"}
for kind, f in (('real', 'search_real.jsonl'), ('inverted', 'search_null.jsonl')):
    R = vd.Run(sample='doubly-eclipsing-north-cvz-s1', code_version='TTS-0086 claude-opus-5-5', threshold_version='periodic_gates_v6 + TTS-0086 null',
               data_kind=kind, source='searches/TTS-0086/README.md')
    for l in open(f):
        r = json.loads(l); tic = r['tic']
        if 'error' in r:
            R.add(tic, 'search.screened', 'unmeasured', reason=r['error'])
            R.add(tic, 'deb.second_period', 'unmeasured', reason=r['error']); continue
        R.add(tic, 'search.screened', 'info', value=len(r['peaks']), reason='peaks in residual light curve, 0.3-40 d')
        if kind == 'real':
            s = sig[sig.tic == tic]; ok = s[s.gates_pass & s.above_cut]
            if len(ok):
                R.add(tic, 'deb.second_period', 'fail', value=float(ok.sde.max()), threshold=json.dumps(cuts), signal_id=f'P={ok.sort_values("sde").P.iloc[-1]:.5f}d', reason=WHY[tic])
            else:
                R.add(tic, 'deb.second_period', 'fail', value=float(s.sde.max()) if len(s) else None, threshold=json.dumps(cuts),
                      reason='no second period passed the gates and the upside-down cutoff')
    R.flush(); print(kind, R.run_id)
