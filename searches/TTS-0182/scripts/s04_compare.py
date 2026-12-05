"""Compare our from-scratch fit with the Metronome three-star model (cases/TTC-0002) and Gaia's own orbit, and work out the
light share of the third star that the loop size implies. Writes data/results.json."""
import json, numpy as np
D = '/home/user/transit-trials/searches/TTS-0182/data/'
C = '/home/user/transit-trials/cases/TTC-0002/'
b = json.load(open(D+'boot_ccd_errors_only.json')); fe = json.load(open(D+'fit_ccd_errors_only.json')); f = fe['free']
hl = json.load(open(C+'orbit-model/data/headline.json'))['main_fit']
mv, me, der = hl['values'], hl['errors'], json.load(open(C+'orbit-model/data/headline.json'))['main_fit']['derived']
ours = dict(P_d=f['period'], P_range=b['boot_P_d'], e=f['e'], e_range=b['boot_e'], a0=f['a0'], a0_range=b['boot_a0_mas'],
            incl=fe['free']['elements']['incl_deg'], incl_range=b['boot_incl_deg'], plx=f['plx'])
gaia = dict(P_d=621.839297, P_err=1.2, e=0.272372, e_err=0.019, a0=1.204, a0_err=0.011, incl=82.1744, incl_err=0.485)
model = dict(P_d=mv['P2'], P_err=me['P2'], e=der['e2']['value'], incl_outer=mv['i2'], incl_outer_err=me['i2'], incl_inner=mv['i1'],
             mutual_deg=der['mutual_inclination_deg']['value'], m1=mv['m1'], m2=mv['m2'], m3=mv['m3'], loop_at_share_0_07=1.602)
# light share of the third star implied by the loop: photocentre loop a0 = a_rel (B - beta), B = m3/(m_pair+m3)
rng = np.random.default_rng(1); N = 20000
a0 = rng.normal(f['a0'], (b['boot_a0_mas'][2]-b['boot_a0_mas'][0])/3.92, N)
plx = rng.normal(f["plx"], 0.0071, N)                      # Gaia DR4 parallax error for this star (cases/TTC-0002/gaia_dr4/t_gaia_source.csv)
m3 = rng.normal(mv['m3'], me['m3'], N); mp = rng.normal(mv['m1']+mv['m2'], 0.098, N)
P = rng.normal(f['period'], 0.82, N)/365.25; M = m3+mp
arel = (M*P**2)**(1/3); B = m3/M
beta = B - (a0/plx)/arel
pct = lambda x: [float(np.percentile(x, q)) for q in (2.5, 50, 97.5)]
# pair's speed swing from the same numbers (for comparison with 11.2-11.9 km/s forecast): K = 2 pi a_pair sin i / (P sqrt(1-e^2))
ap = arel*B; K = 29.7847*ap*np.sin(np.radians(f['elements']['incl_deg'] if 'elements' in f else ours['incl']))/P/np.sqrt(1-f['e']**2)
out = dict(ours=ours, gaia=gaia, model=model, parallax_mas=f['plx'], beta_range=pct(beta), K_pair_kms=pct(K),
           note='beta = third star light share from loop; K = pair speed swing implied by model masses and our P,e,tilt (a0 changes only beta)')
json.dump(out, open(D+'results.json', 'w'), indent=1); print(json.dumps(out, indent=1))
