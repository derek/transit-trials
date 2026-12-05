"""Verdict rows for TTS-0179: per star search.screened and search.ses (best gated event vs the null cutoff),
for the real run and the upside-down run separately; stars with no TESScut light curve are unmeasured.
Usage: python3 s05_verdicts.py <out folder>"""
import sys, os, json, subprocess, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')  # shared verdicts table
import verdicts as vd
OUT = sys.argv[1]
N = json.load(open(f'{OUT}/numbers.json')); cut = N['cutoffs_from_null']
E = pd.read_csv(f'{OUT}/events.csv', keep_default_na=False)
R = [json.loads(l) for l in open(f'{OUT}/search.jsonl')]
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd='/home/user/transit-trials').stdout.strip()
CV = f'TTS-0179 s02_search+s04_analyse@{sha};diplo=0.5.0;model=' + os.environ.get('TT_MODEL', 'claude-sonnet-5-5')
TV = 'single_transit_gates_v4 (quality gates C0,C2-C10) + SES cutoff max(own null, v4 floor); TESScut aperture light curves (TTS-0179 s01)'
for dk, kind in (('real', 'real'), ('inverted', 'null')):
    run = vd.Run(sample='gaia-dr4-lowmass-companions-tesscut-s2', code_version=CV, threshold_version=TV, data_kind=dk,
                 source='searches/TTS-0179')
    for r in R:
        tic = r['tic']
        if 'error' in r:
            run.add(tic, 'search.screened', 'unmeasured', reason=r['error'][:120]); continue
        e = E[(E.tic == tic) & (E.kind == kind)]
        run.add(tic, 'search.screened', 'pass', value=len(e), reason='single-dip search, TESScut' + (' (upside-down copy)' if kind == 'null' else ''))
        g = e[e.first_fail == '']
        if not len(g):
            run.add(tic, 'search.ses', 'fail', value=0.0, threshold='no event passed the quality gates'); continue
        x = g.sort_values('ses').iloc[-1]; c = cut['short_lt6h'] if x.dur_h < 6 else cut['long_6h_plus']
        run.add(tic, 'search.ses', 'pass' if x.ses > c else 'fail', value=round(float(x.ses), 2),
                threshold=f'> {c:.2f} (null max after gates)', signal_id=f't={x.t:.4f}')
    run.flush(); print(dk, run.run_id)
