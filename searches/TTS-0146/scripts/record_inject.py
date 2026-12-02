"""Fake planets (inject_run.py) -> summary JSON and verdict rows (data_kind='injected').
  TT_MODEL=<id> python3 record_inject.py RUN_DIR OUT_JSON [--record]
found = a peak within 1% of the planted period (or 1/2, 2x) above this sample's cutoff (semi 12.0 / coherent 14.86,
read from numbers.json: the frozen v8 values unless this sample's upside-down run set them higher); passed = also every cheap gate."""
import sys, os, glob, json, subprocess
from collections import Counter
import numpy as np
RUN, OUT = sys.argv[1:3]
CUT = json.load(open(os.environ.get('NUMBERS','out/numbers.json')))['cutoffs']
R = [json.loads(l) for f in sorted(glob.glob(f'{RUN}/inject_*.jsonl')) for l in open(f)]
for r in R:
    r['recovered'] = bool(r.get('matched')) and r.get('sde', 0) > CUT.get(r.get('mode'), 1e9)
    r['passed'] = r['recovered'] and bool(r.get('gates_pass'))
ok = [r for r in R if 'error' not in r]
def wilson(k, n, z=1.96):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 2), round(min(1, c + h), 2)]
def cell(rs):
    n = len(rs); f = sum(r['recovered'] for r in rs); p = sum(r['passed'] for r in rs)
    return dict(n=n, found=f, found_95=wilson(f, n), passed=p, passed_95=wilson(p, n))
bins = {}
for lo, hi in ((0.7, 1.25), (1.25, 2), (2, 3.01)):
    for plo, phi in ((0.2, 0.5), (0.5, 1.01)):
        bins[f'{lo}-{round(hi,2)} Re, {plo}-{round(phi,2)} d'] = cell([r for r in ok if lo <= r['rp'] < hi and plo <= r['P'] < phi])
rec = [r for r in ok if r['recovered']]
summ = dict(injections=len(R), errors=len(R) - len(ok), all=cell(ok), by_size_period=bins,
            matched_below_cut=sum(1 for r in ok if r.get('matched') and not r['recovered']),
            failed_gates_first=dict(Counter(r['first_fail'] for r in rec if not r['passed'])),
            detail=[dict(tic=r['tic'], P=round(r['P'], 2) if 'P' in r else None, rp=round(r['rp'], 2) if 'rp' in r else None, depth_ppm=round(r.get('depth', 0) * 1e6),
                         sde=round(r['sde'], 1) if r.get('sde') else None, mode=r.get('mode'), found=r['recovered'],
                         passed=r['passed'], first_fail=r.get('first_fail'), error=r.get('error')) for r in R])
json.dump(summ, open(OUT, 'w'), indent=1); print(json.dumps({k: v for k, v in summ.items() if k != 'detail'}, indent=1))
if '--record' in sys.argv:
    sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
    import transit
    sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
    run = vd.Run(sample='usp-kmdwarfs-s12', code_version=f"transit-trials@{sha} diplo=={transit.__version__} model={os.environ['TT_MODEL']}",
                 threshold_version='periodic_gates_v8', data_kind='injected', source='searches/TTS-0146')
    for r in R:
        sid = f"inj P={r['P']:.4f}d Rp={r['rp']:.2f}Re" if 'P' in r else 'inj (no light curve)'
        if 'error' in r:
            run.add(r['tic'], 'search.injection_recovery', 'unmeasured', reason=r['error'][:200], signal_id=sid); continue
        if not r['recovered']:
            run.add(r['tic'], 'search.injection_recovery', 'fail', value=float(r['sde']) if r.get('sde') else 0.0,
                    threshold=f"SDE>{CUT.get('semi')} semi / {CUT.get('coherent')} coherent", reason='not found above cutoff', signal_id=sid)
        else:
            run.add(r['tic'], 'search.injection_recovery', 'pass' if r['passed'] else 'fail', value=float(r['sde']),
                    threshold='SDE>cutoff and all cheap v8 gates', reason='found; ' + ('passed gates' if r['passed'] else 'failed ' + ','.join(r['fails'])), signal_id=sid)
    print(run.flush())
