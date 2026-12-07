"""Verdict rows for TTS-0229: per star search.screened and search.ses (best event passing every other gate vs the cutoff),
for the real (dip) run and the upside-down (bump) run separately. Adapted from TTS-0084 s06_verdicts.py.
   TT_MODEL=<model id> python searches/TTS-0229/scripts/s16_verdicts.py"""
import sys, os, json, gzip, subprocess, pandas as pd
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = json.load(open(os.path.join(HERE, 'numbers.json'))); cut = N['cutoffs_used']
E = pd.read_csv(os.path.join(HERE, 'data', 'events.csv'), keep_default_na=False, na_values={'ses': ['']})
R = [json.loads(l) for l in gzip.open(os.path.join(HERE, 'data', 'run', 'search_all.jsonl.gz'), 'rt')]
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()
CV = f'TTS-0229 s03_search+s04_gates+s07_analyse@{sha};diplo=0.11.2;model=' + os.environ.get('TT_MODEL', 'claude-fable-5-2')
TV = 'single_transit_gates_v5 (all gates incl. K0-K1, C1-C10, P1-P2, S1, A1) + sgates.ses_cutoffs for 1,426 stars'
for dk, kind in (('real', 'real'), ('inverted', 'null')):
    run = vd.Run(sample='gaia-dr4-wobble-single-dips', code_version=CV, threshold_version=TV, data_kind=dk, source='searches/TTS-0229')
    for r in R:
        tic = r['tic']
        if 'dip' not in r:
            run.add(tic, 'search.screened', 'unmeasured', reason=(r.get('unmeasured') or r.get('error'))[:120]); continue
        e = E[(E.tic == tic) & (E.kind == kind)]
        run.add(tic, 'search.screened', 'pass', value=len(e), reason='single-dip search, events SES > 7' if kind == 'real' else 'upside-down copy: bump search')
        g = e[e.pass_all_but_ses.astype(str) == 'True']
        if not len(g):
            run.add(tic, 'search.ses', 'fail', value=0.0, threshold='no event passed the other gates'); continue
        x = g.sort_values('ses').iloc[-1]; c = cut['long'] if x.dur_h >= 6 else cut['short']
        run.add(tic, 'search.ses', 'pass' if x.ses > c else 'fail', value=round(float(x.ses), 2), threshold=f'> {c:.2f} (v5 floor for 1,426 stars, above own null)', signal_id=f't={x.t:.4f}')
    run.flush(); print(dk, run.run_id)
