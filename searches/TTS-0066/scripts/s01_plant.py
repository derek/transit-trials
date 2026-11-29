"""TTS-0066 (Gaia focus A6c, 2026-11-28): more GB5 planted orbits, to tighten TTS-0065's 9/12.
Copy of searches/TTS-0065/scripts/s01_plant.py with a NEW seed (2026112866) and the 12 GOST stars TTS-0065 used
excluded, so the two runs are independent draws from the same distribution and can be pooled.
(Original note follows.) GB5 planted-orbit recovery RATE for the DR4 black hole search.
Plants black-hole-like wobble orbits on real ESA GOST look times (searches/TTS-0062/data/gost_transits.csv.gz,
one different GOST star per orbit, cut at the DR4 end) and runs the frozen GB5 refit
(discovery-gaia-dr4/scripts/bh_gb5.py, unchanged; gate rule bh_gates.V1, unchanged) with n_shuffle 200.
Draws (seed 2026112866 here): P log-uniform 100-2000 d; true fM log-uniform 3-30 Msun; G uniform 12-17;
parallax uniform 0.5-2.0 mas (0.5-2 kpc); e uniform 0-0.6; isotropic inclination; Omega, omega, periastron uniform.
Per-transit along-scan error (APPROXIMATE stand-in, not a Gaia product): 0.06 mas at G<=13, x10^(0.2 (G-13)) fainter
(0.15 mas at G 15, 0.38 at G 17). Scan angles and parallax factors synthetic as in bh_gb5.fake_star.
DPAC's period stand-in = true period, error max(0.5 d, 0.5% of P).
Writes one JSON line per orbit as it finishes (a hard stop keeps partial output).
Run: python3 -I s01_plant.py <out.jsonl> <n_orbits>"""
import sys, json, time, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts')
import bh_gb5 as G, bh_gates as B
GOST = '/home/user/transit-trials/searches/TTS-0062/data/gost_transits.csv.gz'
YR = G.YR
PREV = '/home/user/transit-trials/searches/TTS-0065/data/planted.jsonl.gz'

def sigma_al(g):
    return 0.06 * 10 ** (0.2 * max(g - 13.0, 0.0))

def plant(t, P, fM, plx, e, inc, W, w, tp, sig, rng):
    n = len(t); psi = rng.uniform(0, 2 * np.pi, n)
    lam = 2 * np.pi * (t - 80) / YR
    f_al = np.sin(lam) * np.sin(psi) + 0.6 * np.cos(lam) * np.cos(psi)
    d = dict(t=t, psi=psi, f_al=f_al, sig=np.full(n, sig))
    a0 = plx * (fM * (P / YR) ** 2) ** (1 / 3)          # photocentre = star's orbit for a dark companion
    A = a0 * (np.cos(w) * np.cos(W) - np.sin(w) * np.sin(W) * np.cos(inc))
    Bt = a0 * (np.cos(w) * np.sin(W) + np.sin(w) * np.cos(W) * np.cos(inc))
    F = -a0 * (np.sin(w) * np.cos(W) + np.cos(w) * np.sin(W) * np.cos(inc))
    Gt = -a0 * (np.sin(w) * np.sin(W) - np.cos(w) * np.cos(W) * np.cos(inc))
    t_ref = float(np.mean(t))
    pars = np.array([0.3, -0.2, -7.7 / YR, -25.8 / YR, plx, A, Bt, F, Gt])
    d['w'] = G.design(d, P, e, tp, t_ref) @ pars + rng.normal(0, sig, n)
    return d, a0, G.fM_from(A, Bt, F, Gt, plx, P)[0]

if __name__ == '__main__':
    out, n = sys.argv[1], int(sys.argv[2])
    g = pd.read_csv(GOST)
    import gzip
    used = {json.loads(l)['gost_star'] for l in gzip.open(PREV, 'rt')}
    sids = np.array([s for s in g.source_id.unique() if int(s) not in used])
    rng = np.random.default_rng(2026112866)
    order = rng.permutation(len(sids))
    with open(out, 'a') as fh:
        for k in range(n):
            sid = int(sids[order[k]]); t = np.sort(g[g.source_id == sid].t.values); t = t[t < G.DR4_END]
            P = float(np.exp(rng.uniform(np.log(100), np.log(2000)))); fM = float(np.exp(rng.uniform(np.log(3), np.log(30))))
            gmag = float(rng.uniform(12, 17)); plx = float(rng.uniform(0.5, 2.0)); e = float(rng.uniform(0, 0.6))
            inc = float(np.arccos(rng.uniform(-1, 1))); W, w = rng.uniform(0, 2 * np.pi, 2); tp = float(rng.uniform(0, P))
            sig = sigma_al(gmag)
            d, a0, fM_chk = plant(t, P, fM, plx, e, inc, W, w, tp, sig, rng)
            t0 = time.time(); rf = G.refit(d, n_shuffle=B.V1['n_shuffle'])
            perr = max(0.5, 0.005 * P)
            s = dict(period=P, period_error=perr, refit=rf)
            st = {gname: (x, v) for gname, x, v in B.gates(s)}['GB5 own refit holds']
            dP = abs(rf['period'] - P) / np.hypot(rf['period_err'], perr) if np.isfinite(rf['period_err']) else np.nan
            row = dict(k=k, gost_star=sid, n_transits=int(len(t)), P=P, fM_true=fM, fM_check=float(fM_chk), G=gmag, plx=plx,
                       e=e, inc_deg=float(np.degrees(inc)), a0_mas=float(a0), sig_al_mas=sig, a0_over_sig=float(a0 / sig),
                       dpac_period_error=perr, gb5=st[0], dP_sigma=float(dP),
                       ok_period=bool(dP <= B.V1['refit_nsig']), ok_fM=bool(rf['fM_lo2s'] > B.V1['fM_bh']),
                       ok_shuffle=bool(rf['dchi2'] > rf['shuffle_max_dchi2']),
                       ok_jackknife=bool(rf['jackknife_min_fM_lo2s'] > B.V1['fM_bh']),
                       secs=round(time.time() - t0, 1),
                       **{f'fit_{a}': (float(b) if isinstance(b, (int, float, np.floating)) else b) for a, b in rf.items()})
            fh.write(json.dumps(row) + '\n'); fh.flush()
            print(k, st[0], f"P {P:.0f} fM {fM:.1f} G {gmag:.1f} a0/sig {a0/sig:.1f} -> P {rf['period']:.0f} fM_lo {rf['fM_lo2s']:.2f} "
                  f"jk {rf['jackknife_min_fM_lo2s']:.2f} dchi2 {rf['dchi2']:.0f}/{rf['shuffle_max_dchi2']:.0f} ({row['secs']} s)", flush=True)
