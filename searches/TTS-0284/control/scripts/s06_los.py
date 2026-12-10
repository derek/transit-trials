"""Item 2: redo the line-of-sight half of the 3D speed test from our own fit of the per-visit radial velocities.
Pre-declared rules (before results were read):
 - each star's systemic speed = weighted constant fitted together with a sinusoid at every companion period that item 1 called 'seen' (so the orbit does not bias it); error = larger of the formal error and weighted scatter / sqrt(n).
 - the neighbour's light blends the two stars' velocities toward each other in the visits Gaia had to deblend (fractions f_A, f_B from TTS-0258 pair_tests). The true line-of-sight gap is therefore at least the measured one and at most measured / (1 - f_A - f_B) (only defined when f_A + f_B < 0.9, else 'unsettled').
 - 3D gap = sqrt(sideways^2 + line-of-sight^2); lower end uses the measured gap, upper end the corrected one, both with +1 sigma.
 - verdict: 'bound' if the upper end is below the escape speed; 'not bound' if the lower end (minus 1 sigma) is above it; otherwise 'unsettled'. Missing values are 'unmeasured'."""
import json, csv, os, math, numpy as np
cat = json.load(open('searches/TTS-0284/control/data/swarm_catalog.json')); fits = json.load(open('searches/TTS-0284/control/data/rv_fits.json'))
def gamma(sid):
    p = f'searches/TTS-0284/control/data/rv/{sid}.csv'
    if not os.path.exists(p): return None
    rows = [r for r in csv.DictReader(open(p)) if r['rv_validity_flag'] == 'True' and r['outlier_status'] == '0' and r['radial_velocity'] not in ('None', 'nan')]
    if len(rows) < 12: return None
    t = np.array([float(r['obs_time_rv']) for r in rows]); v = np.array([float(r['radial_velocity']) for r in rows]); e = np.array([float(r['radial_velocity_error']) for r in rows]); w = 1 / e ** 2
    cols = [np.ones_like(t)]
    for c in fits.get(sid, {}).get('companions', []):
        if c['verdict'] == 'seen':
            f = 1 / c['best_period']; cols += [np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)]
    X = np.column_stack(cols); cov = np.linalg.inv(X.T @ (w[:, None] * X)); beta = cov @ (X.T @ (w * v)); res = v - X @ beta
    formal = math.sqrt(cov[0, 0]); scat = math.sqrt((w * res ** 2).sum() / w.sum() / len(t)) if len(t) else 0
    return float(beta[0]), max(formal, scat), len(t), len(cols) - 1
out = {}
for g in cat:
    n = g['pair_numbers']; a, b = g['star_a'], g['star_b']; ga, gb = gamma(a), gamma(b)
    r = dict(old_bound_3d=g['pair_tests'].get('bound_3d'))
    if not n.get('dv_tan') or not n.get('v_esc') or ga is None or gb is None:
        r.update(verdict='unmeasured', why='no sideways numbers' if not n.get('dv_tan') else 'fewer than 12 valid RV visits on a star'); out[g['id']] = r; continue
    d = abs(ga[0] - gb[0]); sig = math.hypot(ga[1], gb[1]); fr = n.get('deblended') or []
    fsum = sum(fr) if len(fr) == 2 else None
    lo = math.hypot(n['dv_tan'], max(0, d - sig))
    if fsum is None or fsum >= 0.9: hi = None
    else: hi = math.hypot(n['dv_tan'], d / (1 - fsum) + sig)
    ves = n['v_esc']
    verdict = 'unsettled' if hi is None else ('bound' if hi < ves else ('not bound' if lo > ves else 'unsettled'))
    if hi is None and lo > ves: verdict = 'not bound'
    r.update(gamma_a=round(ga[0], 2), gamma_b=round(gb[0], 2), err_a=round(ga[1], 2), err_b=round(gb[1], 2), n_a=ga[2], n_b=gb[2], dv_los=round(d, 2), dv_los_corrected_max=None if hi is None else round(d / (1 - fsum), 2),
             dv3_low=round(lo, 2), dv3_high=None if hi is None else round(hi, 2), v_esc=ves, deblended=fr, verdict=verdict)
    out[g['id']] = r
json.dump(out, open('searches/TTS-0284/control/data/los_recheck.json', 'w'), indent=1)
import collections
print(collections.Counter(v['verdict'] for v in out.values()))
for k, v in out.items():
    if v['verdict'] != 'unmeasured': print(k, v['old_bound_3d'], v['verdict'], v['dv3_low'], v['dv3_high'], v['v_esc'], v['deblended'])
