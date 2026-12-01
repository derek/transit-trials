"""Verdict rows for TTS-0131: one row per event and gate (real and upside-down alike, signal_id t=...), a
search.screened row per data kind, and a final verdict row for the dip at BTJD 3434.61 the ledger line asked about.
   TT_MODEL=<model id> python3 searches/TTS-0131/scripts/s03_verdicts.py"""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
import transit
D = json.load(open(os.path.join(HERE, 'data', 'gated.json')))
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()
CV = f'TTS-0131 s01_star+s02_gates@{sha};transit@{transit.__version__};model=' + os.environ.get('TT_MODEL', 'claude-opus-5-5')
TV = f"single_transit_gates_v4; SES cutoffs {D['ses_cutoffs']} (ses_cutoffs, 16 stars, own null)"
TIC = 233683153
for dk, sign in (('real', 1), ('inverted', -1)):
    run = vd.Run(sample='single-dip-check-tic233683153', code_version=CV, threshold_version=TV, data_kind=dk,
                 source='searches/TTS-0131')
    rows = [r for r in D['rows'] if r['sign'] == sign]
    run.add(TIC, 'search.screened', 'pass', value=len(rows), reason='single-dip search, events SES > 7, all 40 sectors')
    for r in rows:
        sid = f"t={r['event'][0]:.4f}"
        for c in r['checks']:
            run.add(TIC, c['extra']['test'], c['outcome'], value=c['value'] if isinstance(c['value'], (int, float)) else None,
                    threshold=(str(c['cut']) if c['value'] is not None else None), reason=c.get('reason', '')[:120], signal_id=sid)
    if sign == 1:
        run.add(TIC, 'verdict', 'fail', signal_id='t=3434.6101',
                reason='start-of-sector glitch: first 5 h of sector 78 after scattered-light flags; flux ramps down from +14%, '
                       'star image drifts (centroid 12.6 sigma); fails edge, centroid, bump, quiet-star and SES gates')
    run.flush(); print(dk, run.run_id)
