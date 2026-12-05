"""Compare our from-scratch fit with the eclipse-timing forecast (cases/TTC-0006/case.yaml P4) and Gaia's own orbit
(cases/TTC-0006/gaia_dr4/carousel_compare.txt), and work out the smallest speed swing Gaia's loop allows."""
import json, numpy as np
D = '/home/user/transit-trials/searches/TTS-0181/data/'
b = json.load(open(D+'boot_ccd_errors_only.json')); f = json.load(open(D+'fit_ccd_errors_only.json'))['free']
fe = json.load(open(D+'fit_ccd_errors_only.json'))
forecast = dict(P_yr=(5.79, 5.85), tilt=(108.0, 108.9), loop=(6.6, 7.5))
ours = dict(P_d=f['period'], P_yr=f['period']/365.25, P_yr_range=[x/365.25 for x in b['boot_P_d']], e=f['e'], e_range=b['boot_e'],
            a0=f['a0'], a0_range=b['boot_a0_mas'], incl=fe['free']['elements']['incl_deg'] if 'elements' in fe['free'] else None)
ours['incl'] = fe['free']['elements']['incl_deg']; ours['incl_range'] = b['boot_incl_deg']
# smallest speed swing for the bright star: photocentre loop a0 (mas) / parallax -> AU; x = a3 (l3 - l_p q), q = m3/m_pair >= 0
plx = f['plx']; a0_au = f['a0']/plx; i = np.radians(ours['incl']); e = f['e']; P = f['period']/365.25
K = lambda a3: 4.74047*2*np.pi*a3*np.sin(i)/(P*np.sqrt(1-e*e))
kmin = {}
for l3 in (0.855, 0.90, 0.95):
    kmin[str(l3)] = float(K(a0_au/l3))          # q = 0: the pair has no mass, the smallest possible swing
# model's own masses (m3 1.11, pair 1.31 Msun): q = m3/m_pair = 0.847
for l3 in (0.855,):
    kmin['model_masses_0.855'] = float(K(a0_au/(l3-(1-l3)*1.11/1.31)))
out = dict(ours=ours, forecast=forecast, parallax_mas=plx, a0_au=a0_au, K_min_kms=kmin,
           gaia=dict(P_pos_only_yr=(5.67, 0.15), loop_pos_only=(6.88, 0.29), incl_pos_only=(109.6, 0.4), incl_combined=(109.1, 0.2), K_gaia=(8.5, 0.6), K_forecast=(11.1, 11.9)))
json.dump(out, open(D+'results.json', 'w'), indent=1); print(json.dumps(out, indent=1))
