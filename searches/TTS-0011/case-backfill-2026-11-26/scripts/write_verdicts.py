"""Append this run's results to the shared verdicts table (one row per star x test)."""
import sys, os, json, subprocess
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'results.json')))
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=HERE).stdout.strip()
MAP = {'gaia_eb_neighbour': ('gaia.eb_neighbour', 'no match', 'vetting_gates_v1'),
       'gaia_rv_scatter': ('gaia.rv_epoch_scatter', '<= 8.4157 km/s', 'vetting_gates_v1'),
       'rotation': ('vet.rotation_alias', 'not within 1% of P, 2P, P/2', 'periodic_gates_v4'),
       'seasons': ('vet.season_snr', '>= 2 seasons, each > 2', 'periodic_gates_v4')}
run = vd.Run(sample='case-backfill-2026-11-26', threshold_version='vetting_gates_v1+periodic_gates_v4',
             code_version=f'searches/TTS-0011/case-backfill-2026-11-26/scripts/run.py@{sha};model=claude-opus-5-5')
for tic, s in D['stars'].items():
    sig = f"P={s['P']:.6f}d" if s.get('P') else 'single dip'
    for k, r in s['tests'].items():
        test, thr, _ = MAP[k]
        v = r['value']; v = min(v) if isinstance(v, list) and v else (None if isinstance(v, list) else v)
        run.add(int(tic), test, r['outcome'], value=v, threshold=thr, reason=str(r.get('detail'))[:300], signal_id=sig)
print(run.flush())
