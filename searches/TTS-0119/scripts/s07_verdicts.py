"""TTS-0119 step 7: one verdicts row per star and test (real and upside-down)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd, pandas as pd
cuts = json.load(open('cutoffs.json'))['cuts']
sig = pd.read_csv('signals.csv')
WHY = {256516208: "39.293 d is 11 x the pair's 3.5725 d period (ratio 10.999), a multiple above the n/m <= 10 ratio filter: the pair's own eclipses, not a second pair",
       236714379: "0.37019 d is 2/11 of the pair's 2.03598 d period (ratio 1.00004 after scaling), a ratio above the n/m <= 10 filter: the pair's own signal",
       235718636: "0.75026 d is already a SPOC TCE period for this star (0.7502 d): NASA's pipeline detects it, so it is not new; which star it belongs to is not checked in this run",
       233120979: "2.98162 d is half the pair's 5.96309 d period after refinement, and 0.31384 d is 1/19 of it (ratio 1.00003): both are the pair's own eclipses",
       299091036: "0.97761 d is 0.57% from the pair's 0.97206 d period (V2276 Cyg, EA): leftover of the pair's own eclipses; the upside-down copy of the same star passes at 0.964-0.965 d too"}
for kind, f in (('real', 'search_real.jsonl'), ('inverted', 'search_null.jsonl')):
    R = vd.Run(sample='doubly-eclipsing-north-cvz-s2', code_version='TTS-0119 claude-opus-5-5', threshold_version='periodic_gates_v6 + TTS-0119 null',
               data_kind=kind, source='searches/TTS-0119/README.md')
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
