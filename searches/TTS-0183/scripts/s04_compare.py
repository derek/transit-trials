"""Compare our from-scratch fit with Jitter's three-star timing model (cases/TTC-0004) and Gaia's own orbit; light share of the
third star implied by the loop size. Writes data/results.json."""
import json, numpy as np
D = '/home/user/transit-trials/searches/TTS-0183/data/'
C = '/home/user/transit-trials/cases/TTC-0004/orbit-model/data/'
b = json.load(open(D+'boot_ccd_errors_only.json')); fe = json.load(open(D+'fit_ccd_errors_only.json')); f = fe['free']
fc = json.load(open(C+'forecast.json')); bf = json.load(open(C+'best_fit_named.json'))
ours = dict(P_d=f['period'], P_range=b['boot_P_d'], e=f['e'], e_range=b['boot_e'], a0=f['a0'], a0_range=b['boot_a0_mas'],
            incl=f['elements']['incl_deg'], incl_range=b['boot_incl_deg'], plx=f['plx'])
gaia = dict(P_d=903.8, P_err=2.5, e=0.525, e_err=0.024, a0=0.980, a0_err=0.015, incl=115.9, incl_err=0.8)   # case.yaml P4 outcome
model = dict(P2=fc['P2'], e2=fc['e2'], loop_with_3_to_8pct_light=fc['alpha'], loop_no_third_light=fc['alpha_star_only'], i2=fc['i2'],
             mutual=fc['mutual'], m3=fc['m3'], m1=bf['m1'], m2=bf['m2'], i1=bf['i1'])
rng = np.random.default_rng(1); N = 20000
a0 = rng.normal(f['a0'], (b['boot_a0_mas'][2]-b['boot_a0_mas'][0])/3.92, N)
plx = rng.normal(f['plx'], 0.0076, N)                       # Gaia DR4 parallax error for this star (cases/TTC-0004/gaia_dr4/t_gaia_source.csv)
m3 = rng.normal(fc['m3'][1], (fc['m3'][2]-fc['m3'][0])/3.92, N)
mp = rng.normal(bf['m1']+bf['m2'], 0.1, N)                  # F star 1.45 (Triaud+2017) assumed +-0.1 here; red dwarf 0.432
P = rng.normal(f['period'], (b['boot_P_d'][2]-b['boot_P_d'][0])/3.92, N)/365.25; M = m3+mp
arel = (M*P**2)**(1/3); B = m3/M
beta = B - (a0/plx)/arel
pct = lambda x: [float(np.percentile(x, q)) for q in (2.5, 50, 97.5)]
out = dict(ours=ours, gaia=gaia, model=model, parallax_mas=f['plx'], beta_range=pct(beta), note='beta = third star light share implied by loop; model masses; F star mass +-0.1 assumed')
json.dump(out, open(D+'results.json', 'w'), indent=1); print(json.dumps(out, indent=1))
