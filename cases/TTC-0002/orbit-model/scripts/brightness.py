"""Does the pair alone account for the system's brightness? Absolute Gaia G magnitude of the pair from the
fitted radii (best_fit.json) and temperatures, compared with the observed G and parallax. Any excess is light
from the third star. Rough: bolometric corrections and extinction are approximate (see numbers below).
Output: ../data/brightness_check.json"""
from common import *
p = json.load(open(BEST))
G, PLX, E_PLX = 9.546209, 3.473408, 0.021855      # Gaia DR3 G; parallax from the acceleration solution (accounts for the curved path)
AG = 0.08                                          # E(BP-RP) ~0.04-0.06 at b = -36 deg, 288 pc; A_G ~ 2 E(BP-RP)
def bc_g(T): return 0.06-1.0e-4*(T-6500)          # Andrae et al. 2018 BC_G is +0.06 near 6500 K and falls slowly with T (rough)
rows = []
for T1 in (6400, 6650, 6900):
    # star 2 temperature from the TESS surface-brightness ratio (Planck at 800 nm)
    sb = p['fr']*p['R1']**2/p['R2']**2; lo, hi = 4000., 9000.
    for _ in range(60):
        mid = 0.5*(lo+hi)
        if planck(mid)/planck(T1) > sb: hi = mid
        else: lo = mid
    T2 = 0.5*(lo+hi)
    Mbol = [4.74-2.5*np.log10(R**2*(T/5772)**4) for R, T in ((p['R1'], T1), (p['R2'], T2))]
    MG = [mb-bc_g(T) for mb, T in zip(Mbol, (T1, T2))]
    MGpair = -2.5*np.log10(sum(10**(-0.4*x) for x in MG))
    MGobs = G-5*np.log10(100/PLX)-AG
    excess = 1-10**(-0.4*(MGpair-MGobs))
    rows.append(dict(T1=T1, T2=round(T2), MG_pair=MGpair, MG_observed=MGobs, pair_short_by_mag=MGpair-MGobs, third_light_share_G=excess))
out = dict(made_by='cases/TTC-0002/orbit-model/scripts/brightness.py', G=G, parallax=PLX, A_G=AG, R1=p['R1'], R2=p['R2'], rows=rows,
           ms_star_share_TESS_for_fitted_m3=l3_model(p),
           note='third_light_share_G = fraction of the system light in Gaia G that the pair cannot supply; the eclipse fit itself puts the third light near 0 (fit_l3.json)')
json.dump(out, open(os.path.join(DATA, 'brightness_check.json'), 'w'), indent=1)
for r in rows: print({k: round(v, 3) for k, v in r.items()})
print('MS 1.05-Sun star share (TESS):', round(out['ms_star_share_TESS_for_fitted_m3'], 3))
