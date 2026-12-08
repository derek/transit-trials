"""TTS-0257 s11: does star B's long orbit beat shuffled-time controls under each way of weighting the passes (our from-scratch fit,
bh_gb5.refit, period free 10-2800 d), and when would the next periastron fall for each candidate period?  Usage: python3 s11_B_shuffles.py"""
import sys, json, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import mo, s05_second_signal as s5
G = mo.G; out = {}
for lab, mode in (('B_ccd_errors', 'ccd'), ('B_3_passes_dropped', 'drop3'), ('B_jitter_0p8mas', 'jitter')):
    d = s5.load('B', mode); r = G.refit(d, n_shuffle=100, n_starts=12, jackknife=False, processes=4)
    out[lab] = {k: r[k] for k in ('period', 'period_err', 'e', 'a0', 'dchi2', 'chi2', 'n_shuffle', 'shuffle_max_dchi2')}; out[lab]['n'] = len(d['t'])
    print(lab, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in out[lab].items()})
# next periastron (JD) after 2026-12-08 for each candidate (fits of s04, tp relative to the mean pass time)
import datetime
JD0 = 2455197.5; now = 2461382.5   # 2026-12-08 JD (approx)
cands = {}
for lab, mode, P in (('1266 d (jitter)', 'jitter', 1266.26), ('1726 d (CCD)', 'ccd', 1725.86), ('2196 d (3 dropped)', 'drop3', 2195.85)):
    d = s5.load('B', mode); tr = float(np.mean(d['t'])); chi, e, tp, b = mo.fit_fixedP(d, P, tr); t0 = JD0 + tr + tp
    k = int(np.ceil((now - t0)/P)); nxt = t0 + k*P; date = datetime.date(2000, 1, 1) + datetime.timedelta(days=nxt - 2451544.5)
    cands[lab] = dict(P=P, e=e, last_periastron_JD=t0 + (k-1)*P, next_periastron_JD=nxt, next_periastron_date=str(date)); print(lab, cands[lab])
out['next_periastron'] = cands; json.dump(out, open('data/B_shuffles.json', 'w'), indent=1, default=float)
