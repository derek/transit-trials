"""Verdict rows for the v4 re-gate: per star search.ses under single_transit_gates_v4 (best event passing every other
gate vs the v4 cutoff), real and upside-down runs separately, per slice; then the slices' v2 search.ses rows are marked
superseded with vd.supersede() (never edited). search.screened rows are unchanged and stay.
   TT_MODEL=<model id> python3 searches/TTS-0117/scripts/s03_verdicts.py"""
import sys, os, json, gzip, subprocess, pandas as pd
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, '/mnt/project-files/shared-data')  # shared verdicts table
import verdicts as vd
N = json.load(open(os.path.join(HERE, 'numbers.json')))
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()
CV = f'TTS-0117 s01_regate+s02_analyse@{sha};diplo=0.2.0;model=' + os.environ.get('TT_MODEL', 'claude-opus-5-5')
TV = 'single_transit_gates_v4 (C10 < 5.0; SES > max(ses_floor(n_stars), own null after all other gates) per duration class)'
OLD = {'TTS-0093': ['2026-11-30_single-transit-k-dwarfs-s5_e6f2fd', '2026-11-30_single-transit-k-dwarfs-s5_4a0844'],
       'TTS-0094': ['2026-11-30_single-transit-k-dwarfs-s6_15eb45', '2026-11-30_single-transit-k-dwarfs-s6_198412'],
       'TTS-0095': ['2026-11-30_single-transit-k-dwarfs-s7_4cb106', '2026-11-30_single-transit-k-dwarfs-s7_edf913']}
new = {}
for s, v in N.items():
    cut = v['v4_cutoffs']
    E = pd.read_csv(os.path.join(HERE, 'data', f'events_v4_{s}.csv'), keep_default_na=False, na_values={'ses': ['']})
    E['pass_all_but_ses'] = E.pass_all_but_ses.astype(str) == 'True'
    R = [json.loads(l) for l in gzip.open(os.path.join(ROOT, 'searches', s, 'data', 'search.jsonl.gz'), 'rt')]
    for dk, kind in (('real', 'real'), ('inverted', 'null')):
        run = vd.Run(sample=v['sample'], code_version=CV, threshold_version=TV, data_kind=dk, source='searches/TTS-0117')
        for r in R:
            tic = r['tic']
            if 'dip' not in r:
                run.add(tic, 'search.ses', 'unmeasured', reason=(r.get('unmeasured') or r.get('error'))[:120]); continue
            e = E[(E.tic == tic) & (E.kind == kind)]
            if (e.first_fail == 'unmeasured').any():
                run.add(tic, 'search.ses', 'unmeasured', reason='an event could not be re-measured under v4'); continue
            g = e[e.pass_all_but_ses]
            if not len(g):
                run.add(tic, 'search.ses', 'fail', value=0.0, threshold='no event passed the other v4 gates'); continue
            x = g.sort_values('ses').iloc[-1]; c = cut['long'] if x.dur_h >= 6 else cut['short']
            run.add(tic, 'search.ses', 'pass' if x.ses > c else 'fail', value=round(float(x.ses), 2),
                    threshold=f'> {c:.2f} (v4: max of ses_floor(400) and own null after gates)', signal_id=f't={x.t:.4f}')
        run.flush(); new.setdefault(s, []).append(run.run_id); print(s, dk, run.run_id)
    for rid in OLD[s]:
        vd.supersede(f'replaced by the single_transit_gates_v4 re-gate in searches/TTS-0117 ({", ".join(new[s])})',
                     run_id=rid, test='search.ses', by='TTS-0117')
json.dump(new, open(os.path.join(HERE, 'data', 'verdict_runs.json'), 'w'), indent=1)
