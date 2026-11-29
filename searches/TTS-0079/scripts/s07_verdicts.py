"""TTS-0079 step 7: one verdicts row per star and test (real and upside-down)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd, pandas as pd
cuts = json.load(open('cutoffs.json'))['cuts']
sig = pd.read_csv('signals.csv')
WHY = {140760434: "only strong second period 31.8135 d = known TOI-1229.01 period (31.8132 d) and many SPOC TCEs; the catalogue eclipse period 30.977 d is not this star's signal, so this is the star's own known signal, not a second pair",
       349832824: "0.3455 d is close to one third of the pair's own period (1.04073/3 = 0.34691 d, just outside the 0.3% ratio window) and the upside-down copy of the same star has the same 0.3455 d signal: left-over eclipse shape, not a second pair"}
for kind, f in (('real', 'search_real.jsonl'), ('inverted', 'search_null.jsonl')):
    R = vd.Run(sample='doubly-eclipsing-south-cvz-s2', code_version='TTS-0079 claude-opus-5-5', threshold_version='periodic_gates_v6 + TTS-0079 null',
               data_kind=kind, source='searches/TTS-0079/README.md')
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
