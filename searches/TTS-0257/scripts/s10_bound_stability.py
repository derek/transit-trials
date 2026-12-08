"""TTS-0257 s10: is the pair bound (3D velocity difference vs escape speed) and are the nested orbits stable (Mardling-Aarseth 2001)?
Inputs: Gaia rows (data/rows.json), our own astrometric fits (proper motion of the centre of mass, from data/passes_*.npz), RVs (data/rv_*.npy).
Usage: python3 s10_bound_stability.py"""
import sys, json, math, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import mo, s05_second_signal as s5
G_AU = 29.7847   # circular speed at 1 AU around 1 Msun, km/s
KMS = 4.740470
rows = json.load(open('data/rows.json')); gs = {r['source_id']: r for r in rows['gaia_source']}
tb = {(r['source_id'], r['solution_type']): r for r in rows['two_body']}
A, B = '1114978698362637312', '1114978702659123328'
# sky separation
ra1, de1, ra2, de2 = (float(x) for x in (gs[A]['ra'], gs[A]['dec'], gs[B]['ra'], gs[B]['dec']))
sep = 3600*math.hypot((ra1-ra2)*math.cos(math.radians((de1+de2)/2)), de1-de2); plx = 6.9947; dist = 1000/plx; r_au = sep*dist
# proper motion of the centre of mass from our own fits (mas/yr, columns 2,3 of beta = pma, pmd per day)
def pm_fit(name, mode, P):
    d = s5.load(name, mode); tr = float(np.mean(d['t'])); chi, e, tp, b = mo.fit_fixedP(d, P, tr); return b[2]*365.25*0 + b[2]*365.25, b[3]*365.25, b[4]
pm = {'A': pm_fit('A', 'ccd', 15.7047)}
for lab, mode, P in (('B_drop3_2196', 'drop3', 2195.85), ('B_jitter_1266', 'jitter', 1266.26), ('B_ccd_1726', 'ccd', 1725.86)):
    pm[lab] = pm_fit('B', mode, P)
pm['A_nss'] = (float(gs[A]['pmra']), float(gs[A]['pmdec']), float(gs[A]['parallax'])); pm['B_nss_orbital'] = (float(tb[(B, 'Orbital')]['pmra']), float(tb[(B, 'Orbital')]['pmdec']), float(tb[(B, 'Orbital')]['parallax']))
print('proper motions (pmra*, pmdec mas/yr; parallax):', {k: tuple(round(x, 3) for x in v) for k, v in pm.items()})
dvt = {k: KMS*math.hypot(v[0]-pm['A'][0], v[1]-pm['A'][1])/plx for k, v in pm.items() if k.startswith('B')}
dvt['B_nss_orbital_vs_A_nss'] = KMS*math.hypot(pm['B_nss_orbital'][0]-pm['A_nss'][0], pm['B_nss_orbital'][1]-pm['A_nss'][1])/plx
print('sideways speed difference km/s:', {k: round(v, 2) for k, v in dvt.items()})
# RV difference
tA, vA, eA = np.load('data/rv_A.npy'); tB, vB, eB = np.load('data/rv_B.npy')
gA = float(gs[A]['radial_velocity']); gB_epoch = float(np.average(vB, weights=1/eB**2)); gB_err = float(1/np.sqrt(np.sum(1/eB**2)))
gB_sb1 = float(tb[(B, 'SB1')]['center_of_mass_velocity']) if (B, 'SB1') in tb else None
print('RV: A centre-of-mass', gA, ' B epoch mean', round(gB_epoch, 2), '+-', round(gB_err, 2), ' B SB1 gamma', gB_sb1, ' B Gaia mean', gs[B]['radial_velocity'])
# masses (Gaia nss_masses; A: 0.93+0.59; B: 0.78 + 0.15..0.18 (+0.04 if the 16.5 d companion is real))
mA = 0.933+0.590; mB_lo = 0.73+0.15; mB_hi = 0.78+0.179+0.042
out = dict(sep_arcsec=sep, dist_pc=dist, projected_AU=r_au, dv_sideways_kms=dvt, rv_A=gA, rv_B_epoch_mean=gB_epoch, rv_B_epoch_err=gB_err, rv_B_sb1=gB_sb1, mass_total_range=[mA+mB_lo, mA+mB_hi])
rng = np.random.default_rng(3); res = {}
for label, sig_rv in (('RV error as measured (0.6 km/s)', 0.6), ('RV error with B own orbit (2.5 km/s)', 2.5)):
    for fac_label, fac in (('r3D = projected (most generous)', 1.0), ('r3D = 1.26 x projected (typical)', 1.26)):
        n = 100000; dv_t = rng.choice(list(dvt.values()), n) * 1.0 + rng.normal(0, 0.15, n)
        dv_t = np.abs(dv_t); drv = rng.normal(gB_epoch - gA, sig_rv, n); M = rng.uniform(mA+mB_lo, mA+mB_hi, n)
        vesc = G_AU*np.sqrt(2*M/(r_au*fac)); v3 = np.sqrt(dv_t**2 + drv**2)
        res[f'{label}; {fac_label}'] = dict(frac_bound=float(np.mean(v3 < vesc)), v3d_median=float(np.median(v3)), vesc_median=float(np.median(vesc)))
out['bound_mc'] = res
for k, v in res.items(): print(k, {a: round(b, 2) for a, b in v.items()})
# companion mass of B's outer orbit (dark companion): M2^3/(M1+M2)^2 = a1^3/P^2, a1 = a0/plx (AU), P in years; M1 = 0.78
from scipy.optimize import brentq
def m2_of(a0, P_d, m1=0.78):
    a1 = a0/plx; f = a1**3/(P_d/365.25)**2; return brentq(lambda m: m**3/(m1+m)**2 - f, 1e-4, 5)
# stability (Mardling & Aarseth 2001): a_out/a_in > 2.8 [(1+q)(1+e)/(1-e)^0.5]^0.4  (coplanar = strictest)
stab = []
for lab, P, e, a0 in (('B outer 1266 d (jitter-weighted)', 1266.26, 0.690, 2.422), ('B outer 1726 d (CCD errors)', 1725.86, 0.812, 2.881), ('B outer 2196 d (3 passes dropped)', 2195.85, 0.886, 3.752)):
    m2 = m2_of(a0, P); Min = 0.78+0.042; Pin = 16.52; a_in = (Min*(Pin/365.25)**2)**(1/3); a_out = ((Min+m2)*(P/365.25)**2)**(1/3)
    crit = 2.8*((1+m2/Min)*(1+e)/math.sqrt(1-e))**0.4
    stab.append(dict(case=lab, m2_dark=m2, a_in_AU=a_in, a_out_AU=a_out, peri_AU=a_out*(1-e), ratio=a_out/a_in, critical_ratio=crit, stable=bool(a_out/a_in > crit)))
    print(stab[-1])
out['stability_B_inner_outer'] = stab
# A: only one orbit (no inner/outer pair to test). Whole pair: tightest nested orbit vs separation
out['A_orbit_AU'] = (1.52*(15.7047/365.25)**2)**(1/3); out['B_outer_apastron_AU_max'] = max(s['a_out_AU']*(1+e) for s, e in zip(stab, (0.69, 0.812, 0.886)))
print('A orbit a (AU)', round(out['A_orbit_AU'], 3), 'B outer apastron max', round(out['B_outer_apastron_AU_max'], 1), 'vs projected separation', round(r_au))
json.dump(out, open('data/bound_stability.json', 'w'), indent=1, default=float)
