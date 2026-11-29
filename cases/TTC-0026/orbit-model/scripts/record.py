"""Step 11: one verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts).
Every value is read from data/headline.json, period_check.json, holdout.json and gaia_forecast.json.
Usage: record.py waltz|beacon [--dry]"""
from common import *
import subprocess
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd

s = star(sys.argv[1]); dry = '--dry' in sys.argv
rel = os.path.relpath(s['data'], ROOT)
H = json.load(open(os.path.join(s['data'], 'headline.json')))
PC = json.load(open(os.path.join(s['data'], 'period_check.json')))
HO = json.load(open(os.path.join(s['data'], 'holdout.json')))
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()
cv = f'cases/TTC-0026/orbit-model/scripts@{sha};model=claude-opus-5-5'
run = vd.Run(sample=f"{s['name'].lower()}-orbit-model", code_version=cv)
tic = s['tic']; gid = STARS[sys.argv[1]]['gaia']
rows = []
def add(test, outcome, value=None, threshold=None, reason='', source=''):
    rows.append((test, outcome, value, threshold, reason, source))
    if not dry: run.add(tic, test, outcome, value=value, threshold=threshold, reason=reason, source=source, gaia_dr3=gid)

oe = PC['odd_even']
add('etv.period_check', 'pass' if oe['sigma'] < 5 else 'fail', round(oe['sigma'], 2), '< 5 sigma or < 10%',
    f"odd {oe['depth_odd']:.4f} vs even {oe['depth_even']:.4f}; second eclipse at phase {PC['second_phase']:.3f}", f'{rel}/period_check.json')
P2 = H['P2_days']; e = H['e']
add('etv.ltte_fit', 'info', round(H['chi2'] / H['dof'], 3), None,
    f"light-travel orbit to {H['n_eclipses']} eclipse times: P2 {P2[1]:.0f} d ({P2[0]:.0f}-{P2[2]:.0f}), e {e[1]:.3f}, "
    f"A {H['A_min'][1]:.2f} min, extra error {H['jitter_min'][2]:.2f} min; straight schedule chi2 {H['chi2_straight']:.0f}", f'{rel}/fit_full.json')
worst = max(abs(r['observed_min'] - r['forecast_min']) for r in HO['sectors'])
add('etv.holdout_forecast', 'fail' if HO['fraction_inside_95'] < 1 else 'pass', round(worst, 2), 'all inside own 95% range',
    f"fit from scratch before BTJD {HO['cut_btjd']:.0f}: P2 {HO['holdout_P2_days'][2]:.0f} d against {HO['full_P2_days'][2]:.0f} with all data; "
    f"{HO['sectors_inside']} later sectors inside the forecast's 95% range, rms miss {HO['rms_forecast_minus_observed_min']:.1f} min", f'{rel}/holdout.json')
G = H['gaia']; best = max(G, key=lambda c: G[c]['mean_match'])
ok = G[best]['mean_match'] > 0.01
add('etv.gaia_dr3_backcheck', 'pass' if ok else 'fail', round(G[best]['mean_match'], 4), 'share of timing-orbit draws matching DR3 within 15% > 1%',
    ('; '.join(f"{c}: match {G[c]['mean_match']:.3f}" for c in G)) + ('' if ok else ' (timing orbit and Gaia DR3 disagree; see gaia_dr3_period_scan.csv)'),
    f'{rel}/gaia_forecast.json')
for r in rows: print(r)
if not dry: run.flush(); print('written', run.run_id)
