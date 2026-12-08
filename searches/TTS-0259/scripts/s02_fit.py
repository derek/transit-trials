"""Item 1: do Gaia's per-visit radial velocities show each listed companion period?
Pre-declared rules (written before the results were read):
 - data: visits with rv_validity_flag true and outlier_status 0; error = radial_velocity_error.
 - model: constant + one sinusoid at the listed period (searched within +-3% of it); score = drop in chi-square.
 - null: 2000 shuffles of the RV values among the visit times (errors travel with their RV); same +-3% search each time; p = (1 + shuffles at least as good) / (1 + 2000).
 - needs at least 12 valid visits; a period longer than the RV span is 'unmeasured' (cannot be seen), never a pass or a fail.
 - verdict: p <= 0.01 'seen'; 0.01 < p <= 0.1 'weak'; p > 0.1 'not seen'.
Also a blind scan (1.5 d to the span) reports the strongest period, and its shuffled-null p."""
import sys, json, csv, glob, os, numpy as np
rng = np.random.default_rng(259)
cat = json.load(open('searches/TTS-0258/data/swarm_catalog.json'))
extra = {'5448465052078103040': [17.43, 504.8], '5448465052078627584': [],
         '2499706292378631040': [15.06, 1394.38], '2499706288084200832': [306.99]}
stars = {}
for g in cat:
    for k in 'ab':
        stars[g['star_' + k]] = [c['period'] for c in g[k]['companions']]
for s, p in extra.items(): stars.setdefault(s, p)
NS = 2000

def load(sid):
    p = f'searches/TTS-0259/data/rv/{sid}.csv'
    if not os.path.exists(p): return None
    rows = [r for r in csv.DictReader(open(p)) if r['rv_validity_flag'] == 'True' and r['outlier_status'] == '0' and r['radial_velocity'] not in ('None', 'nan')]
    t = np.array([float(r['obs_time_rv']) for r in rows]); v = np.array([float(r['radial_velocity']) for r in rows]); e = np.array([float(r['radial_velocity_error']) for r in rows])
    return t, v, e

def dchi(t, v, e, freqs):
    """drop in chi2 for constant+sinusoid at each frequency (weighted least squares)."""
    w = 1 / e ** 2; out = np.empty(len(freqs)); mu = (w * v).sum() / w.sum(); c0 = (w * (v - mu) ** 2).sum()
    for i, f in enumerate(freqs):
        X = np.column_stack([np.ones_like(t), np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)])
        A = X.T @ (w[:, None] * X); b = X.T @ (w * v)
        try: beta = np.linalg.solve(A, b)
        except np.linalg.LinAlgError: out[i] = 0; continue
        out[i] = c0 - (w * (v - X @ beta) ** 2).sum()
    return out

def amp(t, v, e, f):
    w = 1 / e ** 2; X = np.column_stack([np.ones_like(t), np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)])
    beta = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * v)); return float(np.hypot(beta[1], beta[2]))

res = {}
for sid, periods in sorted(stars.items()):
    d = load(sid)
    if d is None or len(d[0]) < 12:
        res[sid] = dict(status='unmeasured', why='no RV rows' if d is None else f'only {len(d[0])} valid visits', n=0 if d is None else len(d[0]), companions=[]); continue
    t, v, e = d; span = float(t.max() - t.min()); out = []
    for P in periods:
        if P > span:
            out.append(dict(period=P, verdict='unmeasured', why=f'period longer than the RV span ({span:.0f} d)')); continue
        fr = np.linspace(1 / (P * 1.03), 1 / (P * 0.97), 25)
        obs = dchi(t, v, e, fr); k = int(obs.argmax()); o = float(obs[k]); ge = 0
        for _ in range(NS):
            idx = rng.permutation(len(v)); ge += dchi(t, v[idx], e[idx], fr).max() >= o
        p = (1 + ge) / (1 + NS)
        out.append(dict(period=P, best_period=round(1 / fr[k], 3), dchi2=round(o, 1), k_kms=round(amp(t, v, e, fr[k]), 2), p=round(p, 4),
                        verdict='seen' if p <= 0.01 else ('weak' if p <= 0.1 else 'not seen')))
    # blind scan
    fr = np.exp(np.linspace(np.log(1 / span), np.log(1 / 1.5), 600)); ob = dchi(t, v, e, fr); k = int(ob.argmax()); o = float(ob[k]); ge = 0
    for _ in range(200):
        idx = rng.permutation(len(v)); ge += dchi(t, v[idx], e[idx], fr).max() >= o
    res[sid] = dict(status='measured', n=len(t), span_d=round(span), companions=out, blind=dict(best_period=round(1 / fr[k], 2), dchi2=round(o, 1), p=round((1 + ge) / 201, 3)))
    print(sid, len(t), [(c['period'], c['verdict']) for c in out], res[sid]['blind'], flush=True)
json.dump(res, open('searches/TTS-0259/data/rv_fits.json', 'w'), indent=1)
