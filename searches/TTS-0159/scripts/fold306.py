"""Gaia B10: fold TIC 306247349's Gaia DR4 G snapshots at the TESS and Gaia DR3 periods; free period scan.
Usage: python3 fold306.py EPOCH_CSV OUT_JSON"""
import sys, json, numpy as np, pandas as pd
E = pd.read_csv(sys.argv[1]); E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)].copy()
TCB_TDB_S = 18.6
E['btjd'] = E.g_obs_time + 2455197.5 - TCB_TDB_S/86400 - 2457000
t = E.btjd.values; f = E.g_flux.values; e = E.g_flux_error.values
med = np.median(f); rel = f/med - 1; sig = 1.4826*np.median(np.abs(rel - np.median(rel)))
out = dict(n=int(len(t)), span_days=float(t.max()-t.min()), median_flux=float(med), robust_scatter=float(sig),
           median_err=float(np.median(e/f)))
low = rel < -5*sig
out['low_points'] = [dict(btjd=float(a), drop_pct=float(-b*100)) for a, b in zip(t[low], rel[low])]
P_T = 2*0.1430839; T0 = 2307.37309          # TESS (TTS-0049 data/tic306247349_bls.txt), primary eclipse
P_G3 = 0.239391                              # Gaia DR3 vari_eclipsing_binary / VSX
def phases(P, T0=T0): return ((t - T0)/P + 0.5) % 1 - 0.5
out['tess_period'] = dict(P=P_T, phase_of_low=[float(x) for x in phases(P_T)[low]])
out['dr3_period'] = dict(P=P_G3, phase_of_low=[float(x) for x in ((t[low]-t[low][0])/P_G3+0.5)%1-0.5])
# free scan: for each trial P, box statistic = how tightly the low points line up (any epoch)
Ps = 1/np.linspace(1/0.5, 1/0.1, 400000)
w_tess = 13/60/24
def score(P):
    ph = (t/P) % 1
    pl = ph[low]
    # best box of width = 15 min in phase covering low points; count normal points inside too
    wid = w_tess/P
    best = (0, 0)
    for c in pl:
        d = np.abs(((ph - c + 0.5) % 1) - 0.5) < wid/2
        nlow = int((d & low).sum()); nnorm = int((d & ~low).sum())
        if nlow - nnorm > best[0] - best[1]: best = (nlow, nnorm)
    return best
res = np.array([score(P) for P in Ps])
s = res[:, 0] - res[:, 1]
idx = np.argsort(-s)[:15]
out['scan'] = [dict(P=float(Ps[i]), low_in_box=int(res[i, 0]), normal_in_box=int(res[i, 1])) for i in idx]
for name, P in [('tess', P_T), ('tess_half', P_T/2), ('dr3', P_G3)]:
    out[f'score_{name}'] = dict(zip(['low_in_box', 'normal_in_box'], map(int, score(P))))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'scan'}, indent=1)); print(out['scan'][:8])
