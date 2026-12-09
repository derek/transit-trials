"""TTS-0287 step 3 (Q-0130 pilot): blind radial-velocity period search on every neighbour, with a shuffled control on each.
Rules written before the results were read (same as TTS-0259, but with no period given):
 - visits: rv_validity_flag true, outlier_status 0, and the status word has bit 55 (reblended) and bit 56 (deblended) clear; error = radial_velocity_error.
 - needs at least 12 such visits, else 'unmeasured' (never a pass or a fail).
 - model: constant + one sinusoid; a uniform frequency grid from 1/span to 1/1.5 d in steps of 1/(5 x span) (a coarser log grid missed a 10-day test signal in testing); score = best share of the weighted variance explained (chi-square drop / constant-model chi-square; a plain chi-square drop is inflated when shuffling a strong signal, found in testing on 9 Dec 2026).
 - null: 300 shuffles of the RV values among the visit times (errors travel with their RV), same scan; p = (1 + shuffles at least as good) / 301.
 - verdict: p <= 0.01 'signal', else 'none'. A 'signal' is a lead for hidden-companion follow-up, not a detection; the same test runs on every shifted-sky neighbour.
Usage: s03_rv_search.py  (reads data/neigh_*.json and data/rv/*.csv; writes data/rv_search.json)"""
import json, csv, glob, os, numpy as np
NS = 300
def load(sid):
    p = f'searches/TTS-0287/data/rv/{sid}.csv'
    if not os.path.exists(p): return None
    rows = [r for r in csv.DictReader(open(p)) if r['rv_validity_flag'] == 'True' and r['outlier_status'] == '0' and r['radial_velocity'] not in ('None', 'nan')
            and not ((int(r['radial_velocity_status']) >> 55) & 1 or (int(r['radial_velocity_status']) >> 56) & 1)]
    return (np.array([float(r['obs_time_rv']) for r in rows]), np.array([float(r['radial_velocity']) for r in rows]), np.array([float(r['radial_velocity_error']) for r in rows]))
def dchi(t, v, e, fr):
    """Share of variance explained (chi-square drop over constant chi-square) for constant + one sinusoid at each frequency (weighted least squares, 3x3 normal equations per frequency)."""
    w = 1 / e ** 2; ph = 2 * np.pi * np.outer(fr, t); s_, c_ = np.sin(ph), np.cos(ph)
    sw, cw = s_ * w, c_ * w; F = len(fr); A = np.empty((F, 3, 3)); A[:, 0, 0] = w.sum()
    A[:, 0, 1] = A[:, 1, 0] = sw.sum(1); A[:, 0, 2] = A[:, 2, 0] = cw.sum(1)
    A[:, 1, 1] = (sw * s_).sum(1); A[:, 1, 2] = A[:, 2, 1] = (sw * c_).sum(1); A[:, 2, 2] = (cw * c_).sum(1)
    b = np.stack([np.full(F, (v * w).sum()), sw @ v, cw @ v], axis=1)
    beta = np.einsum('fij,fj->fi', np.linalg.pinv(A), b)
    mu = (v * w).sum() / w.sum(); c0 = (w * (v - mu) ** 2).sum()
    return (c0 - ((w * v ** 2).sum() - (beta * b).sum(1))) / max(c0, 1e-12)     # share of the variance the sinusoid explains
neigh = {}
for fn in sorted(glob.glob('searches/TTS-0287/data/neigh_*.json')):
    for p in json.load(open(fn))['pairs']: neigh.setdefault(p['n_id'], set()).add(json.load(open(fn))['sky'])
def one(sid):
    rng = np.random.default_rng(int(sid) % (2 ** 32))
    d = load(sid)
    if d is None or len(d[0]) < 12: return sid, dict(status='unmeasured', n=0 if d is None else len(d[0]))
    t, v, e = d; span = float(t.max() - t.min())
    fr = np.arange(1 / span, 1 / 1.5, 1 / (5 * span))
    idx = [np.arange(len(v))] + [rng.permutation(len(v)) for _ in range(NS)]       # errors travel with their RV
    obs = dchi(t, v, e, fr); k = int(obs.argmax()); scores = [float(obs.max())] + [float(dchi(t, v[ix], e[ix], fr).max()) for ix in idx[1:]]
    o = scores[0]; p = (1 + sum(x >= o for x in scores[1:])) / (1 + NS)
    return sid, dict(status='measured', n=len(t), span_d=round(span), best_period=round(float(1 / fr[k]), 3), explained=round(o, 3), p=round(p, 4), verdict='signal' if p <= 0.01 else 'none', skies=sorted(neigh[sid]))
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(int(os.environ.get('NPROC', '4'))) as pool:
        res = dict(pool.imap_unordered(one, sorted(neigh), chunksize=2))
    json.dump(res, open('searches/TTS-0287/data/rv_search.json', 'w'), indent=1)
    import collections
    print(collections.Counter((sky, r['status'] if r['status'] == 'unmeasured' else r['verdict']) for sid, r in res.items() for sky in neigh[sid]))
