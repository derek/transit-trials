"""Write the shared verdicts rows for the three passes (docs/verdicts.md): one 'search.screened' and one
'cbp.corrected_clock' row per star and pass. Run once, after summarize.py.

    TT_MODEL=<model id> python3 record_verdicts.py [--dry]
"""
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
import summarize as S

N = json.load(open(os.path.join(S.OUT, 'numbers.json')))
CUT = {int(k): v for k, v in N['cut'].items()}
MODEL = os.environ['TT_MODEL']
sha = hashlib.sha1(open(os.path.join(HERE, '..', '..', '..', 'tools', 'transit', 'circumbinary.py'), 'rb').read()).hexdigest()[:10]
CODE = f'tools/transit/circumbinary.py@sha1:{sha};model={MODEL}'
DRY = '--dry' in sys.argv
count = {}
for mode in ('real', 'inverted', 'injected'):
    run = vd.Run(sample='circumbinary-cvz-ebs-corrected-clock', threshold_version='circumbinary_gates_v1',
                 code_version=CODE, data_kind=mode, source='searches/circumbinary-method-2026-11-26')
    for r in S.rows(mode):
        tic = r['tic']
        if 'error' in r:
            run.add(tic, 'search.screened', 'unmeasured', reason=r['error'])
            run.add(tic, 'cbp.corrected_clock', 'unmeasured', reason=r['error'])
            continue
        run.add(tic, 'search.screened', 'info', value=len(r['peaks']), reason=f"{r['n_sectors']} sectors, periods {r['pmin']:.1f}-{r['pmax']:.0f} d")
        q = [p for p in r['peaks'] if S.quality(p)]
        if mode == 'injected':
            inj = r['injection']; rec = S.recovered(r, CUT)
            run.add(tic, 'cbp.corrected_clock', 'pass' if rec else 'fail', value=rec['snr'] if rec else None,
                    threshold='null cut %.2f (3-4 passages) / %.2f (5+)' % (CUT[3], CUT[5]),
                    reason='planted P=%.2f d, depth %.0f ppm, %d crossings on data; %s' % (
                        inj['P'], inj['depth'] * 1e6, inj.get('n_in_data', 0), 'recovered' if rec else 'not recovered'))
            continue
        if not q:
            ff = sorted({p.get('first_fail_quality') for p in r['peaks']} - {None})
            run.add(tic, 'cbp.corrected_clock', 'fail', reason='no signal passed the per-signal gates (first failures: %s)' % ', '.join(ff))
            continue
        best = max(q, key=lambda p: p['snr'] - CUT[S.cls(p)])
        up = S.above(best, CUT)
        known = mode == 'real' and best.get('gates', {}).get('K0') != 'pass'
        run.add(tic, 'cbp.corrected_clock', 'pass' if up else 'fail', value=best['snr'], threshold='> %.2f' % CUT[S.cls(best)],
                signal_id='P=%.3fd' % best['P'],
                reason='%d passages, swing %+.2f d%s' % (best['ntr'], best['A'], '; star is already a TOI/CTOI host (K0)' if known else ''))
    count[mode] = len(run.rows)
    if not DRY:
        run.flush()
print(count, 'dry run' if DRY else 'written')
