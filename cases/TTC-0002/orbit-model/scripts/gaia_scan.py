"""Gaia DR3 back-check with Gaia's real viewing pattern, and the DR4 forecast that follows from it.
Gaia measures positions along one direction per look (its scan direction). With the predicted look times and scan
angles from ESA's Gaia Observation Forecast Tool (docs/gaia_dr4_n6_windows/gost_2026-11-28.csv, 87 looks in DR4's
span; checked against real DR3 snapshot times in that folder), the model's light-centre motion is projected
along-scan at each DR3 look and fitted with Gaia's 'Acceleration9' model (position, parallax, motion, acceleration,
jerk), exactly the solution Gaia DR3 published for this star.
Unknowns the eclipses cannot give: the orbit's turn on the sky (phi, 0-360 deg), its mirror image, and the third
star's share of Gaia's light (beta). These are scanned; the match to Gaia's four numbers (acceleration and jerk,
east and north) is a chi2 with 4 data and 3 unknowns. A match pins the turn and beta, and so predicts DR4.
Usage: gaia_scan.py <param json | posterior csv> [n samples].  Output: ../data/gaia_scan.json"""
from common import *
import pandas as pd, gaia as GA
GO = pd.read_csv(os.path.join(HERE, '..', '..', '..', '..', 'docs', 'gaia_dr4_n6_windows', 'gost_2026-11-28.csv'), skipinitialspace=True)
GO.columns = [c.strip() for c in GO.columns]; GO = GO[GO.Target == 'TTC-0002']
tb = GO['ObservationTimeAtBarycentre[BarycentricJulianDateInTCB]'].values-2457000-18.6/86400
psi = GO['scanAngle[rad]'].values; pf = GO['parallaxFactorAlongScan'].values
DR3 = (tb >= -136.5) & (tb <= 901.5); DR4 = (tb >= -136.5) & (tb <= 1868.5)
OBSV = np.array([1.0067625, 1.5726073, -7.4186581, -12.8965415]); OBSE = np.array([0.0713688, 0.0812161, 0.3498395, 0.3582354])
def design(t, s, c, pfx):
    y = (t-389.0)/365.25
    return np.vstack([s, c, pfx, s*y, c*y, s*y**2/2, c*y**2/2, s*y**3/6, c*y**3/6]).T
A3 = design(tb[DR3], np.sin(psi[DR3]), np.cos(psi[DR3]), pf[DR3])
def tracks(p):
    t = tb[DR4]; r = GA.track(p, t)    # pair centre (x,y) and third star (x,y), AU, sky plane
    return t, r
def acc9(r, beta, phi, mirror):
    X = ((1-beta)*r[:, 0]+beta*r[:, 2])*GA.PLX; Y = ((1-beta)*r[:, 1]+beta*r[:, 3])*GA.PLX
    if mirror: X = -X
    E = X*np.cos(phi)-Y*np.sin(phi); Nn = X*np.sin(phi)+Y*np.cos(phi)      # east, north (mas)
    w = np.sin(psi[DR4])*E+np.cos(psi[DR4])*Nn
    c, *_ = np.linalg.lstsq(A3, w[DR3[DR4]], rcond=None)
    return c[5:9], E, Nn
def scan(p, betas=np.linspace(0, 0.33, 34), phis=np.radians(np.arange(0, 360, 2.0))):
    t, r = tracks(p); best = None; grid = []
    for mi in (0, 1):
        for b in betas:
            for ph in phis:
                v, _, _ = acc9(r, b, ph, mi); c2 = float(np.sum(((v-OBSV)/OBSE)**2)); grid.append((mi, b, ph, c2))
                if best is None or c2 < best[3]: best = (mi, b, ph, c2, v)
    g = np.array(grid)
    # refine around the best
    from scipy.optimize import minimize
    mi = best[0]
    f = lambda x: float(np.sum(((acc9(r, x[0], x[1], mi)[0]-OBSV)/OBSE)**2))
    o = minimize(f, [best[1], best[2]], method='Nelder-Mead', options=dict(xatol=1e-5, fatol=1e-4))
    bb, ph = o.x; v, E, Nn = acc9(r, bb, ph, mi)
    # profile of chi2 against beta (best turn and mirror for each beta)
    prof = {round(float(b), 3): float(g[np.isclose(g[:, 1], b), 3].min()) for b in betas}
    # DR4 light-centre loop for this orientation: semi-major axis of the loop (mas), from the full DR4 track
    tt = np.linspace(-136.5, 1868.5, 2000); rr = GA.track(p, tt)
    X = ((1-bb)*rr[:, 0]+bb*rr[:, 2])*GA.PLX; Y = ((1-bb)*rr[:, 1]+bb*rr[:, 3])*GA.PLX
    if mi: X = -X
    Ee = X*np.cos(ph)-Y*np.sin(ph); Nn2 = X*np.sin(ph)+Y*np.cos(ph)
    loop = float(np.hypot(Ee[:, None]-Ee[None, ::5], Nn2[:, None]-Nn2[None, ::5]).max()/2)
    return dict(mirror=int(mi), beta=float(bb), phi_deg=float(np.degrees(ph) % 360), chi2=float(o.fun), model=[float(x) for x in v], observed=OBSV.tolist(), errors=OBSE.tolist(),
                chi2_vs_beta=prof, dr4_loop_semimajor_mas=loop, n_dr3_looks=int(DR3.sum()), n_dr4_looks=int(DR4.sum()))
if __name__ == '__main__':
    src = sys.argv[1]
    if src.endswith('.csv'):
        S = pd.read_csv(src); n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
        out = [scan(dict(zip(N, S.iloc[i][N].values))) for i in range(min(n, len(S)))]
        pct = lambda v: [float(x) for x in np.percentile(v, [2.5, 16, 50, 84, 97.5])]
        res = dict(made_by='cases/TTC-0002/orbit-model/scripts/gaia_scan.py', source=src, n=len(out), beta=pct([o['beta'] for o in out]), chi2=pct([o['chi2'] for o in out]),
                   phi_deg=pct([o['phi_deg'] for o in out]), mirror_share=float(np.mean([o['mirror'] for o in out])), dr4_loop_semimajor_mas=pct([o['dr4_loop_semimajor_mas'] for o in out]), runs=out)
        # beta range at the main fit: chi2 scaled so the best match counts as a fit (Gaia's formal errors are too small
        # for this star: its goodness-of-fit is 17.8), 1 parameter -> delta chi2 1 (68%) and 3.84 (95%)
        bf = scan(json.load(open(BEST)), betas=np.linspace(0, 0.30, 31)); prof = bf['chi2_vs_beta']; bb = np.array(sorted(prof)); cc = np.array([prof[b] for b in bb])
        sc = bf['chi2']; rng = lambda lev: [float(bb[cc-sc <= lev*sc].min()), float(bb[cc-sc <= lev*sc].max())]
        loops = GA.predict(json.load(open(BEST)), betas=tuple(bb))
        loop = lambda b: float(np.interp(b, bb, [loops[f'dr4_beta{x:.2f}']['loop_semimajor_mas'] for x in bb]))
        r68, r95 = rng(1.0), rng(3.84)
        res['main_fit'] = {k: v for k, v in bf.items() if k != 'chi2_vs_beta'} | dict(chi2_vs_beta=prof, beta_68=r68, beta_95=r95,
                          loop_mas_at_beta_95=[loop(r95[1]), loop(r95[0])], loop_mas_at_beta_68=[loop(r68[1]), loop(r68[0])],
                          loop_mas_dark=loop(0.0), loop_mas_beta_0p15=loop(0.15), loop_mas_beta_0p30=loop(0.30))
        json.dump(res, open(os.path.join(DATA, 'gaia_scan.json'), 'w'), indent=1); print({k: v for k, v in res.items() if k != 'runs'})
    else:
        o = json.load(open(src)); p = o.get('p', o.get('end', o)); r = scan(p); print(json.dumps({k: v for k, v in r.items() if k != 'chi2_vs_beta'}, indent=0)); print({k: round(v, 1) for k, v in r['chi2_vs_beta'].items()})
