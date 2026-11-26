"""Injection rows -> verdicts table (data_kind='injected') and a summary for numbers.json.
  TT_MODEL=<id> python3 record_inject.py RUN_DIR OUT_JSON [--record]"""
import sys, os, glob, json, subprocess
import numpy as np
RUN, OUT = sys.argv[1:3]
R = [json.loads(l) for f in sorted(glob.glob(f'{RUN}/inject_*.jsonl')) for l in open(f)]
ok = [r for r in R if 'error' not in r]
def frac(rs, k): return (sum(bool(r.get(k)) for r in rs), len(rs))
bins = {}
for lo, hi in ((1.5, 2.5), (2.5, 4), (4, 6)):
    for plo, phi in ((1, 10), (10, 60)):
        rs = [r for r in ok if lo <= r['rp'] < hi and plo <= r['P'] < phi]
        bins[f'{lo}-{hi} Re, {plo}-{phi} d'] = dict(n=len(rs), found=frac(rs, 'recovered')[0], passed_gates=frac(rs, 'gates_pass')[0])
from collections import Counter
rec = [r for r in ok if r['recovered']]
summ = dict(injections=len(R), errors=len(R) - len(ok), found_above_cut=frac(ok, 'recovered')[0],
            passed_cheap_gates=frac(ok, 'gates_pass')[0], by_size_period=bins,
            failed_gates_first=dict(Counter(r['first_fail'] for r in rec if not r['gates_pass'])),
            failed_gates_any=dict(Counter(g for r in rec for g in r.get('fails', []))),
            found_failing_only_oot=sum(1 for r in rec if r.get('fails') == ['G1_oot']),
            oot_chi2_median_found=float(np.median([r['oot_chi2'] for r in rec])) if rec else None,
            oot_chi2_red_median_found=float(np.nanmedian([r['oot_chi2_red'] for r in rec if r['oot_chi2_red'] is not None])) if rec else None)
json.dump(summ, open(OUT, 'w'), indent=1); print(json.dumps(summ, indent=1))
if '--record' in sys.argv:
    sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
    sha = subprocess.run(['git', '-C', '/home/user/transit-trial', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
    run = vd.Run(sample='gdwarfs-south-cvz', code_version=f"transit-trial@{sha} model={os.environ['TT_MODEL']}",
                 threshold_version='periodic_gates_v4', data_kind='injected', source='searches/gdwarf-south-cvz-s2-2026-11-26')
    for r in R:
        sid = f"inj P={r['P']:.4f}d Rp={r['rp']:.2f}Re"
        if 'error' in r:
            run.add(r['tic'], 'search.injection_recovery', 'unmeasured', reason=r['error'][:200], signal_id=sid); continue
        if not r['recovered']:
            run.add(r['tic'], 'search.injection_recovery', 'fail', value=0.0, threshold='SDE>12 semi / 14.86 coherent', reason='not found above cutoff', signal_id=sid)
        else:
            run.add(r['tic'], 'search.injection_recovery', 'pass' if r['gates_pass'] else 'fail', value=float(r['sde']),
                    threshold='SDE>cutoff and all cheap v4 gates', reason='found; ' + ('passed gates' if r['gates_pass'] else 'failed ' + ','.join(r['fails'])), signal_id=sid)
    print(run.flush())
