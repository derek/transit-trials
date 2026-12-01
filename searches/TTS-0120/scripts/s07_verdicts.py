"""TTS-0120 step 7: one verdicts row per star and test (real and upside-down)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd, pandas as pd
cuts = json.load(open('cutoffs.json'))['cuts']
sig = pd.read_csv('signals.csv')
WHY = {420114776: "0.33823 d and 0.38654 d are 7/5 and 8/5 of the star's 0.24159 d wave that NASA's SPOC pipeline already lists (25 TCEs); the upside-down copy passes at 0.3382 d too (it sets the cutoff), so this is a brightness wave, not a second pair",
       467181063: "0.52324 d is already a SPOC TCE period for this star (0.5231-0.5232 d), and the upside-down copy passes at the same period (0.5232 d): a smooth wave, not new dips",
       229503517: "1.98691 d is half the pair's 3.97575 d period after refinement (SPOC TCEs list 1.9869 d too): the pair's own eclipses"}
for kind, f in (('real', 'search_real.jsonl'), ('inverted', 'search_null.jsonl')):
    R = vd.Run(sample='doubly-eclipsing-north-cvz-s3', code_version='TTS-0120 claude-opus-5-5', threshold_version='periodic_gates_v6 + TTS-0120 null',
               data_kind=kind, source='searches/TTS-0120/README.md')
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
