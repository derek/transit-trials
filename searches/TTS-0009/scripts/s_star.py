# Own stellar parameters (Sun-like route of the process guide): Gaia DR3 G + parallax (zero-point +0.02 mas,
# +-0.01 systematic) + extinction + bolometric correction (Andrae et al. 2018) -> L; Teff (mean of TIC and
# Gaia GSP-Phot where both exist; error covers both, >= 120 K) -> R = sqrt(L)/T^2.
# Mass: dwarfs (R within 1.5x the Pecaut & Mamajek main-sequence radius at that Teff): PM table mass at that
# Teff, +-10%. Evolved stars: M = L^(1/3.5) clipped 0.8-2.5 with +-25% (a deliberately wide prior).
# Monte Carlo; density = M/R^3.
import sys, numpy as np
from common import *
tic = int(sys.argv[1]); tg = target(tic)
g = lc.gaia_for_tic(tic); ti = lc.tic_info([tic]).iloc[0]
rng = np.random.default_rng(0); N = 200000
G, plx, eplx = float(g['phot_g_mean_mag']), float(g['parallax']) + 0.02, float(np.hypot(g['parallax_error'], 0.01))
te = [x for x in [ti['Teff'], g.get('teff_gspphot')] if x is not None and np.isfinite(x)]
Tm = float(np.mean(te)); Te = float(max(120, (max(te) - min(te)) / 2 + 60))
ag = g.get('ag_gspphot'); ebv = float(ti['ebv']) if np.isfinite(ti['ebv']) else 0.05
AGc = 2.6 * ebv; AGm = float(np.mean([AGc, ag])) if ag is not None and np.isfinite(ag) else AGc
AGe = float(max(0.04, abs(AGc - (ag if ag is not None and np.isfinite(ag) else AGc)) / 2 + 0.03))
p = rng.normal(plx, eplx, N); gg = rng.normal(G, 0.003, N); AG = np.clip(rng.normal(AGm, AGe, N), 0, None); Teff = rng.normal(Tm, Te, N)
MG = gg + 5 * np.log10(p / 1000) + 5 - AG
dT = Teff - 5772; BC = 6.0e-02 + 6.731e-05 * dT - 6.647e-08 * dT ** 2 + 2.859e-11 * dT ** 3 - 7.197e-15 * dT ** 4
L = 10 ** ((4.74 - (MG + BC)) / 2.5); R = np.sqrt(L) / (Teff / 5772) ** 2
# Pecaut & Mamajek (2013, v2022) dwarf sequence: Teff, R, M
PM = np.array([[4600, .713, .75], [4800, .745, .79], [5000, .80, .85], [5300, .86, .91], [5500, .90, .95], [5700, .98, .99], [5800, 1.0, 1.01],
               [5900, 1.04, 1.04], [6050, 1.12, 1.10], [6250, 1.21, 1.18], [6500, 1.33, 1.29], [6750, 1.44, 1.40], [7000, 1.60, 1.53], [7300, 1.71, 1.66]])
Rms = np.interp(np.median(Teff), PM[:, 0], PM[:, 1]); evolved = bool(np.median(R) > 1.5 * Rms)
if evolved: M = np.clip(L ** (1 / 3.5), 0.8, 2.5) * rng.normal(1, 0.25, N)
else: M = np.interp(Teff, PM[:, 0], PM[:, 2]) * rng.normal(1, 0.10, N)
M = np.clip(M, 0.3, 3.0); rho = 1.41 * M / R ** 3
q = lambda a: [float(np.percentile(a, 16)), float(np.median(a)), float(np.percentile(a, 84))]
out = dict(M_G=q(MG), L_sun=q(L), R_sun=q(R), M_sun=q(M), rho_cgs=q(rho), logg=q(np.log10(27420 * M / R ** 2)), dist_pc=q(1000 / p),
           evolved=evolved, R_ms_at_Teff=float(Rms), bp_rp=float(g['bp_rp']),
           inputs=dict(G=G, plx_corr=plx, eplx=eplx, AG=f'{AGm:.3f}+-{AGe:.3f}', Teff=f'{Tm:.0f}+-{Te:.0f}', gaia_dr3=int(g['source_id']), gaia_match=str(g.get('_match'))),
           gaia=dict(ruwe=float(g['ruwe']), rv_err=g.get('radial_velocity_error'), rv_n=g.get('rv_nb_transits'), rv_method=g.get('rv_method_used'),
                     nss=int(g.get('non_single_star') or 0), ipd_frac_multi_peak=g.get('ipd_frac_multi_peak'), aen_sig=g.get('astrometric_excess_noise_sig'),
                     ipd_gof_harmonic_amplitude=g.get('ipd_gof_harmonic_amplitude'), bp_rp_excess=g.get('phot_bp_rp_excess_factor'),
                     rv_amplitude_robust=g.get('rv_amplitude_robust'), ra=float(g['ra']), dec=float(g['dec']), pmra=float(g['pmra']), pmdec=float(g['pmdec'])),
           tic_values={k: (float(ti[c]) if ti[c] is not None and np.isfinite(float(ti[c])) else None) for k, c in [('R','rad'),('M','mass'),('Teff','Teff'),('contratio','contratio')]})
print(tic, 'R', [round(x, 2) for x in out['R_sun']], 'M', [round(x, 2) for x in out['M_sun']], 'rho', [round(x, 3) for x in out['rho_cgs']], 'evolved', evolved, 'TIC R', out['tic_values']['R'])
save(tic, 'star.json', out)
