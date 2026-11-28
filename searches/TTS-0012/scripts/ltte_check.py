"""For the timing-signal stars: (1) fit line + sinusoid (circular light-travel-time orbit) to the real times
and give the minimum third-body mass; (2) inject that same wobble into the star's own fake transits at
4 phases and see whether its period comes back (step 8 rule: if not, report only 'curvature')."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttvlib as T, run_ttv as R
from scipy.optimize import brentq
R.init()
tg = pd.read_csv(R.D + 'targets.csv')
MASS12 = {924.01: 1.3, 1425.01: 1.3}      # inner pair total mass (Msun), rough: TIC primary + Gaia/eclipse secondary
out = {}
for toi in [float(x) for x in sys.argv[1:]]:
    r = json.load(open(os.path.expanduser(f'~/ttv/results/{toi:.2f}.json')))
    row = tg[tg.TOI == toi].iloc[0]
    s = r['real']; tpl = r['template']
    amp_d, per = s['ttv_amp_min'] / 1440, s['ttv_period_d']
    asini_au = amp_d * 86400 / 499.005
    fm = asini_au ** 3 / (per / 365.25) ** 2
    m12 = MASS12.get(toi, 1.0)
    m3 = brentq(lambda m: m ** 3 / (m12 + m) ** 2 - fm, 1e-6, 100)
    L = T.load_star(int(row['TIC ID'])); R.INJ_EXP[0] = L['exp']
    d = pd.DataFrame(s['times'])
    om = np.zeros(len(L['t']), bool)
    for c in T.epochs_in_data(L['t'], s['P'], s['T0']):
        cc = s['T0'] + s['P'] * c; i0, i1 = np.searchsorted(L['t'], [cc - 2 * tpl['T14'], cc + 2 * tpl['T14']]); om[i0:i1] = True
    rec = []
    rng = np.random.default_rng(1)
    for ph in [0.2, 0.3, 0.7, 0.8]:
        inj = R.fake_injector(tpl, s['P'], s['T0'], ph, amp_d, per, float(rng.uniform(0, 2 * np.pi)))
        fs, _, st = R.series(L, s['P'], s['T0'] + ph * s['P'], row['Duration (hours)'] / 24, om, tpl['depth'], inject=inj)
        rec.append(dict(phase=ph, status=st, per=fs.get('ttv_period_d') if fs else None, amp=fs.get('ttv_amp_min') if fs else None,
                        dchi2=fs.get('dchi2_sin') if fs else None))
    rec = pd.DataFrame(rec)
    per_ok = (np.abs(rec.per / per - 1) < 0.2).sum()
    out[toi] = dict(tic=int(row['TIC ID']), fit_period_d=per, fit_amp_min=s['ttv_amp_min'], span_d=float(L['t'].max() - L['t'].min()),
                    asini_au=asini_au, mass_function_msun=fm, m12_assumed=m12, m3_min_msun=m3,
                    injected_period_recovered=f'{per_ok} of {len(rec)}', injections=rec.round(2).to_dict('records'))
    print(json.dumps(out[toi], indent=1, default=float))
json.dump(out, open(R.D + 'ltte_check.json', 'w'), indent=1, default=float)
