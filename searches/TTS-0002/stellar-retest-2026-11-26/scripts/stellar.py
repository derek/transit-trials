"""Stellar parameters from Gaia DR3 + 2MASS (new in re-test), and consistency with the eclipse fit.
Teff from de-reddened Gaia BP-RP and 2MASS J-K (Mamajek dwarf sequence, v2022), luminosity from Gaia G + parallax +
bolometric correction (Andrae+2018 polynomial), masses from the same dwarf sequence. Then: eclipse-fit fractional radii
+ Kepler's law + masses -> R1, R2 -> predicted luminosity, compared with the observed one."""
import json, numpy as np, pandas as pd
# Mamajek dwarf sequence (Teff, BP-RP, J-K, Mass)
MJ = np.array([(6510,0.587,0.273,1.33),(6340,0.627,0.293,1.25),(6240,0.655,0.306,1.21),(6150,0.690,0.320,1.18),(6040,0.715,0.336,1.14),
               (5920,0.750,0.350,1.10),(5880,0.770,0.357,1.07),(5770,0.823,0.375,1.02),(5720,0.840,0.385,1.00),(5660,0.858,0.395,0.98),
               (5590,0.880,0.410,0.97),(5530,0.903,0.425,0.95),(5490,0.932,0.440,0.94),(5340,0.970,0.465,0.90),(5280,0.980,0.476,0.88)])
def teff_from(col, idx): o = np.argsort(MJ[:, idx]); return np.interp(col, MJ[o, idx], MJ[o, 0])
def mass_from(T): o = np.argsort(MJ[:, 0]); return np.interp(T, MJ[o, 0], MJ[o, 3])
def bc_g(T):
    a = [6.000e-2, 6.731e-5, -6.647e-8, 2.859e-11, -7.197e-15]; x = T - 5772
    return sum(c * x ** i for i, c in enumerate(a))
G = pd.read_csv('out/gaia_targets.csv').set_index('tic'); TIC = pd.read_csv('out/tic_targets.csv').set_index('ID')
GM = 2.959122e-4  # AU^3 / day^2 / Msun ; Rsun/AU = 0.0046505
out = {}
for tic in (53820968, 64143368):
    g = G.loc[tic]; tt = TIC.loc[tic]; ebv = tt.ebv
    bprp0 = g.bp_rp - 1.339 * ebv; jk0 = (tt.Jmag - tt.Kmag) - 0.53 * ebv
    T_bprp = teff_from(bprp0, 1); T_jk = teff_from(jk0, 2); T = np.mean([T_bprp, T_jk])
    d = 1000 / g.parallax; AG = 2.74 * ebv
    MG = g.phot_g_mean_mag - 5 * np.log10(d / 10) - AG
    L = 10 ** (-0.4 * (MG + bc_g(T) - 4.74))
    Req = np.sqrt(L) * (5772 / T) ** 2
    fit = json.load(open(f'out/ebfit_{tic}.json'))
    r1p2, k, J = fit['r1_plus_r2'][0], fit['k'][0], fit['J'][0]
    lo, hi = fit['r1_plus_r2_3sigma_range']
    # secondary temperature from surface-brightness ratio in the TESS band (Planck at 800 nm)
    lam = 0.8e-6; hc_k = 0.014388
    T2 = hc_k / lam / np.log(1 + (np.exp(hc_k / lam / T) - 1) / max(J, 1e-3))
    M1, M2 = mass_from(T), mass_from(T2)
    P = {53820968: 4.992027, 64143368: 6.620050}[tic]
    a_AU = (GM * (M1 + M2) * P ** 2 / (4 * np.pi ** 2)) ** (1 / 3); a_R = a_AU / 0.0046505
    R1 = r1p2 / (1 + k) * a_R; R2 = r1p2 * k / (1 + k) * a_R
    Lpred = R1 ** 2 * (T / 5772) ** 4 + R2 ** 2 * (T2 / 5772) ** 4
    Lrng = [(x / (1 + k) * a_R) ** 2 * (T / 5772) ** 4 + (x * k / (1 + k) * a_R) ** 2 * (T2 / 5772) ** 4 for x in (lo, hi)]
    out[tic] = dict(ebv=ebv, Teff_bprp=T_bprp, Teff_jk=T_jk, Teff=T, dist_pc=d, M_G=MG, L_obs=L, R_equiv_single=Req,
                    T2_from_J=T2, M1=M1, M2=M2, a_Rsun=a_R, R1=R1, R2=R2, L_pred=Lpred, L_pred_3sig=Lrng, L_ratio=Lpred / L,
                    density_note='r1+r2 3-sigma range %.3f-%.3f' % (lo, hi), fit=fit)
    print(tic, json.dumps({k_: (round(v, 3) if isinstance(v, float) else v) for k_, v in out[tic].items() if k_ != 'fit'}, default=float))
json.dump(out, open('out/stellar_eb.json', 'w'), indent=1, default=float)
