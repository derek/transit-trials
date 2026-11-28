"""Numbers for Carousel's dated predictions (case.yaml `predictions`), from the posterior samples of the three-star fit.

    T3_WORK=... python3 scripts/predictions.py      # writes data/predictions.json (run from orbit-model/)

- Gaia DR4: size of the light-centre loop. The bright star (light share l3) and the pair move opposite ways about
  the system's centre of mass, so the light-centre semi-major axis is a * |l3*M12/Mtot - (1-l3)*M3/Mtot|.
  l3 is the TESS-band light share; in Gaia's G band the hotter bright star gives a little more, so the loop
  there is a little larger (the "G-band" line assumes l3 = 0.85).
- The bright star's velocity half-swing K3 (km/s).
- The deep eclipse depth on 2030.0, with the same code as longterm.py, for every posterior sample.
Outer-orbit eccentricity is h2^2 + k2^2 (h2 = sqrt(e) cos w, as in photodyn.py)."""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import photodyn as PD
from ecl import blocked_fraction as bf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLX = 4.0735      # mas, as in gaia_check.py
AU_KM = 1.495978707e8
rows = list(csv.DictReader(open(os.path.join(HERE, 'data', 'posterior_samples_thinned.csv'))))
S = {k: np.array([float(r[k]) for r in rows]) for k in PD.NAMES}
M12 = S['m1']+S['m2']; Mt = M12+S['m3']; a = (Mt*(S['P2']/365.25)**2)**(1/3); e2 = S['h2']**2+S['k2']**2


def loop(l3):
    return a*np.abs(l3*M12/Mt-(1-l3)*S['m3']/Mt)*PLX


K3 = 2*np.pi*a*M12/Mt*AU_KM*np.abs(np.sin(np.radians(S['i2'])))/(S['P2']*86400*np.sqrt(1-e2**2))


def depth(p, T):
    d = dict(zip(PD.NAMES, p)); u = (0.47, 0.19); l1 = (1-d['l3'])/(1+d['fr'])
    sim, _ = PD.build(p); sim.integrate(T); A, B = sim.particles[0], sim.particles[1]
    o = B.orbit(primary=A); tt = np.linspace(0, o.P, 4000); M = o.M+2*np.pi*tt/o.P
    E = PD.kepE(np.mod(M, 2*np.pi), o.e)
    f = 2*np.arctan2(np.sqrt(1+o.e)*np.sin(E/2), np.sqrt(1-o.e)*np.cos(E/2)); r = o.a*(1-o.e*np.cos(E))
    cO, sO, ci, si = np.cos(o.Omega), np.sin(o.Omega), np.cos(o.inc), np.sin(o.inc); th = o.omega+f
    x = r*(cO*np.cos(th)-sO*np.sin(th)*ci); y = r*(sO*np.cos(th)+cO*np.sin(th)*ci); z = r*np.sin(th)*si
    sep = np.hypot(x, y)/PD.RSUN; front = z > 0
    return float((l1*bf(sep[front], d['R2'], d['R1'], *u)).max())


T2030 = (2030.0-2000.0)*365.25+2451544.5-2457000.0
dep = np.array([depth([float(r[k]) for k in PD.NAMES], T2030) for r in rows])
pc = lambda x: [round(float(v), 4) for v in np.percentile(x, [2.5, 16, 50, 84, 97.5])]
out = {'made_by': 'scripts/predictions.py', 'samples': len(rows), 'percentiles': [2.5, 16, 50, 84, 97.5],
       'outer_period_yr': pc(S['P2']/365.25), 'outer_tilt_deg': pc(S['i2']), 'outer_e': pc(e2), 'separation_AU': pc(a),
       'light_loop_semimajor_mas_tess_band': pc(loop(S['l3'])), 'light_loop_semimajor_mas_g_band_l3_0.85': pc(loop(0.85)),
       'bright_star_K_kms': pc(K3), 'deep_eclipse_depth_2030': pc(dep),
       'note': 'The tilt is 108 deg or its mirror 72 deg: eclipse timings cannot tell which way round the orbit runs on the sky.'}
json.dump(out, open(os.path.join(HERE, 'data', 'predictions.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
