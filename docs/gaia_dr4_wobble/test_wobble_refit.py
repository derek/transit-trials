"""Self-test of W6 (wobble_refit.py -> bh_gb5.refit, unchanged) on fake data, 2026-11-30, before DR4.
Go-red rule: W6 must PASS a planted giant-planet orbit (3 MJ, 700 d, 0.4 Msun M dwarf at 20 pc; a0 0.40 mas) with the
planet numbers, and a planted brown dwarf orbit (40 MJ, 500 d, Sun-like star at 50 pc; a0 0.92 mas) with the brown dwarf
numbers; it must FAIL the planet star with its time stamps shuffled and a single star with no orbit.
Look times: ESA GOST forecast for one star (as test_bh_gb5.py), cut at the DR4 end; per-transit error 0.10 mas.
Run: python3 -I test_wobble_refit.py <out.json>   (~12 min on 4 cores)"""
import sys, json, time, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts')
import bh_gb5 as G, wobble_gates as W, wobble_refit as R
GOST = '/home/user/transit-trials/searches/TTS-0062/data/gost_transits.csv.gz'


def case(d, P_true, m1, thr, label):
    t0 = time.time(); rf = R.refit(d, m1, n_shuffle=thr['n_shuffle'])
    s = dict(period=P_true, period_error=1.0, refit=rf)
    st = {g: (x, v) for g, x, v in W.gates(s, thr)}['W6 own refit holds']
    print(f"{label}: W6 {st[0]} | P {rf['period']:.1f}+-{rf['period_err']:.1f} M2 {rf['m2_med_mj']:.2f} MJ dchi2 {rf['dchi2']:.1f} "
          f"vs shuffled max {rf['shuffle_max_dchi2']:.1f}; jackknife min fM_lo/fM {rf['jackknife_min_fM_lo2s'] / rf['fM']:.3f} "
          f"({time.time() - t0:.0f} s)", flush=True)
    return dict(label=label, w6=st[0], **{k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in rf.items()})


if __name__ == '__main__':
    g = pd.read_csv(GOST); sid = int(g.source_id.iloc[0]); t = g[g.source_id == sid].t.values; t = t[t < G.DR4_END]
    print('look times from GOST star', sid, 'n =', len(t))
    pl, tp = G.fake_star(t, P=700.0, e=0.2, a0=0.404, plx=50.0, inc_deg=60.0, sig=0.10, seed=11)
    bd, tb = G.fake_star(t, P=500.0, e=0.3, a0=0.92, plx=20.0, inc_deg=45.0, sig=0.10, seed=12)
    res = [case(pl, 700.0, 0.4, W.V_GP, 'planted 3 MJ planet orbit (must pass, planet numbers)'),
           case(bd, 500.0, 1.0, W.V_BD, 'planted 40 MJ brown dwarf orbit (must pass, brown dwarf numbers)'),
           case(G.shuffled_copy(pl, np.random.default_rng(7)), 700.0, 0.4, W.V_GP, 'planet star, time stamps shuffled (must fail)')]
    single, _ = G.fake_star(t, orbit=False, plx=50.0, sig=0.10, seed=3)
    res.append(case(single, 700.0, 0.4, W.V_GP, 'single star, no orbit (must fail)'))
    want = ['pass', 'pass', 'fail', 'fail']
    ok = [r['w6'] for r in res] == want
    print('SELF-TEST', 'OK' if ok else 'FAILED')
    json.dump(dict(ok=ok, gost_star=sid, n_transits=len(t),
                   truth_planet_m2_mj=float(W.solve_m2(np.array([tp['fM']]), 0.4)[0] * W.MJ_PER_MSUN),
                   truth_bd_m2_mj=float(W.solve_m2(np.array([tb['fM']]), 1.0)[0] * W.MJ_PER_MSUN), cases=res),
              open(sys.argv[1], 'w'), indent=1)
    sys.exit(0 if ok else 1)
