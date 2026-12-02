"""Write the verdicts rows for TOI-2265.01 (TIC 310231275) into the shared verdicts table (docs/verdicts.md).
Usage: python record_verdicts.py   (from the repository root)"""
import json
from transit import record
from transit.outcome import Check
TIC = 310231275
R = json.load(open('cases/TTC-0038/data/forced_2min.json'))
sig = f"P={R['fixed_signal']['P']:.5f}d"
rec = record.Recorder(sample='toi-dr4-prep-TOI-2265', threshold_version='periodic_gates_v7;deep_tests_v8', model='claude-opus-5-5',
                      source='cases/TTC-0038/data/forced_2min.json')
rec.screened(TIC, 0, None)
rec.run.add(TIC, 'search.sde', 'unmeasured', signal_id='P=0.8294d',
            reason='DIPLO 0.2.0 search (10-min TESS-SPOC, S24/25/51) did not find a dip within 1% of 0.8294 d: not found, not a result about the signal (cases/TTC-0038/diplo-run/REPORT.md)')
outs = [tuple(o) for o in R['outcomes']]
class G: outcomes = outs
rec.periodic(TIC, sig, G)
deep = []
for c in R['deep']:
    reason = c['reason'] or ''
    if c['test'] == 'fpp.triceratops':      # degenerate: identical answers, every scenario 1/21; not a measurement
        deep.append(Check(c['test'], 'unmeasured', None, c['cut'] or '',
                          'not measured: 20 runs gave identical FPP 0.857 / NFPP 0.286 with all 21 scenarios equally likely '
                          '(the TIC lists no mass for this star); first attempt failed on an archive error'))
        continue
    deep.append(Check(c['test'], c['outcome'], c['value'], c['cut'] or '', reason, extra=c.get('extra') or {}))
rec.checks(TIC, sig, deep)
rec.verdict(TIC, sig, 'fail', 'ruled out as a planet on the target: star\'s strongest brightness cycle 1.656 d = 2x the dip period '
            '(G1_rot) and dip 0.20 of the expected length (G4_dur); most likely an eclipsing pair, probably the 0.58" companion. '
            'Tests forced at NASA\'s period on 2-min data because the toolkit search did not find the dip.')
print(rec.flush())
