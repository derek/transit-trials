"""Injection-recovery and known-TOI recovery for the crumbling-planet search.
eval_inj_D.py cal.yaml targets.csv null.jsonl inj.jsonl inj.csv out.csv"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/work/exo'); sys.path.insert(0, '/home/user/transit-trial/tools')
import cometgates as CG, single_share as SS
cal = CG.load(sys.argv[1]); T = pd.read_csv(sys.argv[2]).set_index('ID')
N = {r['tic']: r for r in (json.loads(l) for l in open(sys.argv[3]))}
R = {r['tic']: r for r in (json.loads(l) for l in open(sys.argv[4]))}
I = pd.read_csv(sys.argv[5]); out = []
ORDER = ['G0_ratio', 'G0b_known', 'G1_secondary', 'G1_oot', 'G2_count', 'G3_depth', 'G4_duration', 'G1_single']
for inj in I.itertuples():
    r = R.get(inj.tic); n = N.get(inj.tic); rec = dict(inj._asdict()); rec['result'] = 'not found'
    if r is None or r.get('err') or n is None or n.get('err') or not n['Smax'] > 0:
        rec['result'] = 'unmeasured'; out.append(rec); continue
    hits = [p for p in r['peaks'] if min(abs(p['P'] / inj.P * k - 1) for k in (1, 2, 0.5)) < 0.002]
    if hits:
        p = max(hits, key=lambda p: p['S']); ratio = p['S'] / n['Smax']
        g = CG.crumble_gates(p, ratio, False, cal, T.loc[inj.tic, 'rho'], None)
        ff = CG.first_fail(g, ORDER)
        if ff == 'G1_single':
            sh = SS.shares(pd.DataFrame([dict(tic=inj.tic, rank=0, P=p['P'], t0=p['t0'], dur=p['dur'])]), 1, I[I.tic == inj.tic])
            g['G1_single'] = CG._cmp(sh.single_share.iloc[0], lambda x: x < cal['crumble']['single_share_max'])
            ff = CG.first_fail(g, ORDER)
        rec.update(ratio=ratio, cls=CG.crumble_class(p, cal), result=ff or 'PASS')
    out.append(rec)
D = pd.DataFrame(out); D.to_csv(sys.argv[6], index=False)
D['bin'] = pd.cut(D.depth_mean, [5e-4, 1e-3, 2e-3, 5e-3, 1e-2])
print(D.groupby('bin', observed=True).result.apply(lambda x: f'{(x == "PASS").sum()}/{len(x)}'))
print(D.result.value_counts().to_dict()); print('classified variable among PASS:', (D[D.result == 'PASS'].cls == 'variable').sum())
