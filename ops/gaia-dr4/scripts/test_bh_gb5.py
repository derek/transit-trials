"""Self-test of GB5 (bh_gb5.py) on fake data, 2026-11-28, before DR4. Go-red rule: GB5 must PASS a planted
BH1-like orbit and must FAIL (a) the same star with its time stamps shuffled and (b) a single star with no orbit.
Look times: real ESA GOST forecast for one star (searches/TTS-0062/data/gost_transits.csv.gz), cut at the DR4 end.
Scan angles and parallax factors are synthetic. Run: python3 -I test_bh_gb5.py <out.json>  (~6 min on 4 cores)"""
import sys, json, time, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts')
import bh_gb5 as G, bh_gates as B
GOST = '/home/user/transit-trials/searches/TTS-0062/data/gost_transits.csv.gz'

def case(d, P_dpac, label):
    t0 = time.time(); rf = G.refit(d, n_shuffle=B.V1['n_shuffle'])
    s = dict(period=P_dpac, period_error=0.5, refit=rf)
    st = {g: (x, v) for g, x, v in B.gates(s)}['GB5 own refit holds']
    print(f"{label}: GB5 {st[0]} | P {rf['period']:.2f}+-{rf['period_err']:.2f} fM_lo {rf['fM_lo2s']:.2f} "
          f"dchi2 {rf['dchi2']:.1f} vs shuffled max {rf['shuffle_max_dchi2']:.1f} jackknife min fM_lo {rf['jackknife_min_fM_lo2s']:.2f} "
          f"({time.time()-t0:.0f} s)", flush=True)
    return dict(label=label, gb5=st[0], **{k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in rf.items()})

if __name__ == '__main__':
    g = pd.read_csv(GOST); sid = int(g.source_id.iloc[0]); t = g[g.source_id == sid].t.values; t = t[t < G.DR4_END]
    print('look times from GOST star', sid, 'n =', len(t))
    bh, truth = G.fake_star(t, seed=0)
    res = [case(bh, truth['P'], 'planted BH1-like orbit (must pass)')]
    res.append(case(G.shuffled_copy(bh, np.random.default_rng(7)), truth['P'], 'same star, time stamps shuffled (must fail)'))
    single, _ = G.fake_star(t, orbit=False, seed=3)
    res.append(case(single, truth['P'], 'single star, no orbit (must fail)'))
    ok = res[0]['gb5'] == 'pass' and res[1]['gb5'] == 'fail' and res[2]['gb5'] == 'fail'
    print('SELF-TEST', 'OK' if ok else 'FAILED')
    json.dump(dict(ok=ok, gost_star=sid, n_transits=len(t), truth={k: float(v) for k, v in truth.items()}, cases=res),
              open(sys.argv[1], 'w'), indent=1)
    sys.exit(0 if ok else 1)
