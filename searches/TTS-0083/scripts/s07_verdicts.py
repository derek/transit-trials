"""TTS-0083 step 7: one verdicts row per star and test (real and upside-down)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd, pandas as pd
cuts = json.load(open('cutoffs.json'))['cuts']
sig = pd.read_csv('signals.csv')
WHY = {278956474: "2.8372 d (1.6% deep) is already detected by NASA's SPOC pipeline (TCEs at 2.8365-2.8377 d and 5.674 d = twice it); not a new period here. Whether it is a published second pair is not settled in this run",
       364395234: "14.2543 d = known TESS candidate period 14.25456 d (TOI list) with many SPOC TCEs; the catalogue pair's 1.37575 d eclipses match Gaia DR3 eclipsing binary 5289147741358156928 13 arcsec away, so the pair is likely a neighbour's light: not a new second period"}
for kind, f in (('real', 'search_real.jsonl'), ('inverted', 'search_null.jsonl')):
    R = vd.Run(sample='doubly-eclipsing-south-cvz-s3', code_version='TTS-0083 claude-opus-5-5', threshold_version='periodic_gates_v6 + TTS-0083 null',
               data_kind=kind, source='searches/TTS-0083/README.md')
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
