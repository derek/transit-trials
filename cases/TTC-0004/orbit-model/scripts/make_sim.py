"""Export the best-fit orbits for the website's orbit player (cases/TTC-0004/orbit-sim.json).

Every 0.1 year from 1990 to 2060: the osculating elements of the eclipsing pair's relative orbit (red dwarf
around the F star) and of the outer orbit (third star around the pair's centre of mass), from the same N-body
integration as the timing fit (dyn.py, data/best_fit.json).

One adjustment, for drawing only: the fit measures how grazing each eclipse is through a free scale (bscale,
0.48) that with the model's own star size is not physical (README caveat), so the model's tilt of the pair cannot
be drawn as it stands. For the picture: the F star's size comes from the eclipse-shape fit (data/shape.json a/R1),
the red dwarf's from its mass (0.43 Suns, about 0.42 solar radii), its light share from the measured second-eclipse
depth (0.34%, data/shape_sec.json, a full occultation), and the pair's sky tilt is mapped as
cos(i_drawn) = F_TILT * cos(i_model), with F_TILT chosen (by trying 0.36 to 0.46 in the player) so the drawn eclipses
have the measured depths (main 4.8%, second 0.34%; 2018-2025 drawn 4.4-4.8% and 0.31-0.35%). The change in tilt
over time is the model's. Everything else is the model as fitted.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rebound
import dyn as D

HERE = os.path.dirname(os.path.abspath(__file__))
p = json.load(open(os.path.join(HERE, '..', 'data', 'best_fit.json')))
d = dict(zip(D.NAMES, p))
shape = json.load(open(os.path.join(HERE, '..', 'data', 'shape.json')))
a1 = (D.G * (D.M1 + D.M2) * (d['P1'] / 2 / np.pi) ** 2) ** (1 / 3) / D.RSUN      # solar radii
R1 = a1 / shape['ars']; R2 = 0.42
F_TILT = 0.43; f = F_TILT

yrs = np.round(np.arange(1990, 2060.001, 0.1), 1)
T = (yrs - 2000.0) * 365.25 + 2451544.5 - 2457000.0
rows = {}
for direction in (1, -1):
    sim, _, _, _ = D.build(p, dt=0.05)
    sel = T >= D.TREF if direction > 0 else T < D.TREF
    ys, ts = yrs[sel], T[sel]
    if direction < 0: ys, ts = ys[::-1], ts[::-1]
    for y, t in zip(ys, ts):
        sim.integrate(t); a, b, c = sim.particles
        o1 = b.orbit(primary=a)
        m = a.m + b.m
        com = rebound.Particle(m=m, x=(a.m * a.x + b.m * b.x) / m, y=(a.m * a.y + b.m * b.y) / m, z=(a.m * a.z + b.m * b.z) / m,
                               vx=(a.m * a.vx + b.m * b.vx) / m, vy=(a.m * a.vy + b.m * b.vy) / m, vz=(a.m * a.vz + b.m * b.vz) / m)
        o2 = c.orbit(primary=com, G=D.G)
        i1 = float(np.arccos(np.clip(f * np.cos(o1.inc), -1, 1)))
        rows[float(y)] = [round(float(v), 6) for v in (t, o1.a / D.RSUN, o1.e, i1, o1.Omega, o1.omega, o1.M, o1.P,
                                                       o2.a, o2.e, o2.inc, o2.Omega, o2.omega, o2.M, o2.P)]
ys = sorted(rows)
# the best fit with its names, plus the drawing values (the site tests check orbit-sim.json against this)
named = dict(zip(D.NAMES, [float(v) for v in p]))
named.update(m1=D.M1, m2=D.M2, R1=round(R1, 4), R2=round(R2, 4), l3=0.047, Tp2=named['Tp2'],
             note='data/best_fit.json with parameter names (dyn.NAMES); m1, m2 fixed (Triaud et al. 2017); R1 from data/shape.json, R2 from the red dwarf mass; l3 an assumed third-star light share (light.py, K dwarf). Written by make_sim.py.')
json.dump(named, open(os.path.join(HERE, '..', 'data', 'best_fit_named.json'), 'w'), indent=1)
out = dict(
    tic=167208380, made_by='cases/TTC-0004/orbit-model/scripts/make_sim.py', source='cases/TTC-0004/orbit-model/data/best_fit_named.json',
    note=('Angles in radians; observer on +z; sky orientation (rotation about the line of sight) is not known from eclipses. '
          'Inner sizes in solar radii, outer in AU, times in days (BJD-2457000). Drawing adjustment: '
          f'pair tilt mapped with cos(i) x {f:.2f} so drawn eclipse depths match the measured ones (see make_sim.py).'),
    masses=[D.M1, D.M2, round(d['m3'], 4)], radii=[round(R1, 4), round(R2, 4)],
    light=[0.9495, 0.0035, 0.047], limb=[0.35, 0.45],
    names=['bright F star', 'red dwarf', 'unseen third star'],
    sizes=[9, 4.5, 6],
    caveat=('The third star has never been seen: its path comes only from the eclipse times, and its share of the light '
            '(about 5%) is a guess for an ordinary orange dwarf. The pair\u2019s tilt is set so the eclipses have their measured '
            'depths, because the model\u2019s own tilt is not trusted yet; so the slow change in depth after 2026 is not a forecast.'),
    measured_years=[2018, 2026], start_year=2020,
    columns=['t', 'a1', 'e1', 'i1', 'O1', 'w1', 'M1', 'P1', 'a2', 'e2', 'i2', 'O2', 'w2', 'M2', 'P2'],
    years=ys, rows=[rows[y] for y in ys])
dst = os.path.join(HERE, '..', '..', 'orbit-sim.json')
json.dump(out, open(dst, 'w'), separators=(',', ':'))
print(os.path.getsize(dst), 'bytes', len(ys), 'epochs', 'R1 %.3f R2 %.3f f %.3f' % (R1, R2, f))
print(rows[2022.0])
