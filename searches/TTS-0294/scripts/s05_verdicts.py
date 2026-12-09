"""Verdict rows for TTS-0294: per star search.screened and search.ses (best gated event vs the null cutoff),
for the real (brightening) run and the upside-down (dip) run separately."""
import sys, os, json, subprocess, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, '/mnt/project-files/shared-data')  # shared verdicts table
import verdicts as vd
N = json.load(open(os.path.join(HERE, '../numbers.json'))); cut = N['cutoffs_from_null']
E = pd.read_csv(os.path.join(HERE, '../data/events.csv'), keep_default_na=False)
R = [json.loads(l) for l in open(os.path.join(HERE, '../data/search.jsonl'))]
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()
CV = f'TTS-0294 s02_search+s04_analyse@{sha};model=' + os.environ.get('TT_MODEL', 'claude-opus-5-5')
TV = 'single_transit_gates_v4 (quality gates C0,C2-C10) + SES cutoff max(own null, v4 floor)'
for dk, kind in (('real', 'real'), ('inverted', 'null')):
    run = vd.Run(sample='self-lensing-gaia-dr4-dark-companions-s2', code_version=CV, threshold_version=TV, data_kind=dk,
                 source='searches/TTS-0294')
    for r in R:
        tic = r['tic']
        if 'error' in r:
            run.add(tic, 'search.screened', 'unmeasured', reason=r['error'][:120]); continue
        e = E[(E.tic == tic) & (E.kind == kind)]
        run.add(tic, 'search.screened', 'pass', value=len(e),
                reason='brightening search (flux flipped)' if kind == 'real' else 'upside-down copy: dip search')
        g = e[e.first_fail == '']
        if not len(g):
            run.add(tic, 'search.ses', 'fail', value=0.0, threshold='no event passed the quality gates'); continue
        x = g.sort_values('ses').iloc[-1]; c = cut['short_lt6h'] if x.dur_h < 6 else cut['long_6h_plus']
        run.add(tic, 'search.ses', 'pass' if x.ses > c else 'fail', value=round(float(x.ses), 2),
                threshold=f'> {c:.2f} (null max after gates)', signal_id=f't={x.t:.4f}')
    run.flush(); print(dk, run.run_id)
