"""Stacking check, exactly as written in STACK_RULE.md (committed b6fb0b1 before this ran)."""
import gzip, json, numpy as np, pandas as pd
D = '/home/user/transit-trials/searches/TTS-0171/data/'
S = pd.read_csv(D + 'stars.csv'); S = S[S.group != 'case']
key = {x['tic']: x for x in (json.loads(l) for l in gzip.open('/home/user/transit-trials/searches/TTS-0055/data/answer_key_small.jsonl.gz', 'rt'))}
rng = np.random.default_rng(2027)
def meas(g, P, t0, T14, shift=0.0):
    t = g.time.values; f = g.flux.values / np.median(g.flux.values)
    ph = ((t - 1802.5 - t0 - shift + P / 2) % P) - P / 2; i = np.abs(ph) < T14 / 48
    s = 1.4826 * np.median(np.abs(f - np.median(f))); k = (np.abs(f - np.median(f)) < 5 * s) | i
    f, i = f[k], i[k]
    if i.sum() < 1 or (~i).sum() < 5: return None
    mo = f[~i].mean(); so = 1.4826 * np.median(np.abs(f[~i] - np.median(f[~i]))) / mo
    return 1 - f[i].mean() / mo, so / np.sqrt(i.sum())
def star(r, shift=0.0):
    x = key[r.tic]; d = pd.read_csv(D + 'gaia/%d.csv' % r.tic); out = []
    for b in ('BP', 'RP'):
        m = meas(d[d.band == b], x['P'], x['t0'], r.T14_h, shift)
        if m is None or not np.isfinite(r.depth_ppm) or r.depth_ppm < 1: return None
        out.append((m[0] / (r.depth_ppm * 1e-6), m[1] / (r.depth_ppm * 1e-6)))
    return out
def stack(F):   # F: array n x 4 (f_bp, s_bp, f_rp, s_rp)
    w = 1 / (F[:, 1] ** 2 + F[:, 3] ** 2); return (w * F[:, 0]).sum() / w.sum(), (w * F[:, 2]).sum() / w.sum(), w
res = {}
for grp in ('key_planet', 'key_fp'):
    X = S[S.group == grp]; rows = []
    for r in X.itertuples():
        o = star(r)
        if o: rows.append([o[0][0], o[0][1], o[1][0], o[1][1]])
    F = np.array(rows); n = len(F)
    fb, fr, w = stack(F); R = fb / fr
    boot = [stack(F[rng.integers(0, n, n)]) for _ in range(2000)]; bb = np.array([(a, b, a / b) for a, b, _ in boot])
    nulls = []
    for _ in range(1000):
        rr = []
        for r in X.itertuples():
            o = star(r, rng.uniform(1.5 * r.T14_h / 24, key[r.tic]['P'] - 1.5 * r.T14_h / 24))
            if o: rr.append([o[0][0], o[0][1], o[1][0], o[1][1]])
        nulls.append(stack(np.array(rr))[:2]) if len(rr) > 5 else None
        if len(nulls) >= 200: break      # 200 random-phase stacks (time: each is a full pass over the stars)
    nulls = np.array(nulls)
    top5 = float(np.sort(w)[::-1][:5].sum() / w.sum())
    res[grp] = dict(n_stars=len(X), n_used=n, F_BP=fb, F_RP=fr, F_BP_boot_sd=float(bb[:, 0].std()), F_RP_boot_sd=float(bb[:, 1].std()),
                    null_sd_F_RP=float(nulls[:, 1].std()), null_sd_F_BP=float(nulls[:, 0].std()), n_null=len(nulls),
                    detected=bool(fr >= 3 * nulls[:, 1].std()), R=R, R_boot_sd=float(bb[:, 2].std()), top5_weight_share=top5)
a, b = res['key_planet'], res['key_fp']
res['difference'] = dict(dR=b['R'] - a['R'], sigma=float(np.hypot(a['R_boot_sd'], b['R_boot_sd'])))
json.dump(res, open(D + 'stack.json', 'w'), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
