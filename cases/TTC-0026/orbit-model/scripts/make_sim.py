"""Export the fitted orbits for the website's orbit player (cases/TTC-NNNN/orbit-sim.json), as for Trinity.

Like Trinity, Waltz and Beacon have no three-star gravity model (the direct pull is far below the timing errors,
README), so the file holds two fixed ellipses: the outer orbit from the timing fit (data/fit_full.json, best fit),
and the pair from the eclipse-shape fit (data/shape.json) with the pair's mass. Choices made only for the
picture are listed in the caveat each case shows. Usage: make_sim.py waltz|beacon"""
from common import *
import ltte as L

s = star(sys.argv[1])
F = json.load(open(os.path.join(s['data'], 'fit_full.json'))); b = F['best']
S = json.load(open(os.path.join(s['data'], 'shape.json')))
GF = json.load(open(os.path.join(s['data'], 'gaia_forecast.json')))
G = 2.959122082855911e-4; RSUN = 1 / 215.032; AU_MIN = 1.495978707e8 / 299792.458 / 60
CFG = {
    # Waltz: an orange (K) dwarf and a red (M) dwarf; masses are estimates (README); the third star's tilt is the
    # middle of the range Gaia DR3's curved path allows for an ordinary, shining third star (gaia_forecast.json)
    'waltz': dict(m1=0.75, m2=0.42, i2=GF['cases']['ordinary']['allowance_15pct']['inclination_deg'][2],
                  names=['orange dwarf', 'red dwarf', 'third star (not yet seen)'], limb=[0.45, 0.20],
                  caveat=('The third star has not been seen; its path comes from the eclipse times. Gaia DR3’s curved path says it '
                          'shines (a dark one would make the path curve twice as much), so it is drawn as an ordinary dwarf star giving '
                          'about a sixth of the light, tilted {i2:.0f} degrees, the middle of the range Gaia DR3 allows. The two stars’ '
                          'masses are estimates from their brightness and eclipses; nobody has weighed them.')),
    # Beacon: F5 star 1.46 Suns, red dwarf from the 1976 orbit (K1 = 45 km/s) and the eclipse tilt; outer tilt not
    # known, drawn edge-on (minimum mass)
    'beacon': dict(m1=1.46, m2=0.44, i2=90.0, names=['bright F star', 'red dwarf', 'third star (not yet seen)'], limb=[0.30, 0.25],
                   caveat=('The third star has not been seen; its path comes from the eclipse times. Its tilt is not known, so it is drawn '
                           'edge-on, where it weighs least (about 0.4 Suns); a dim red dwarf like that gives well under 1% of the light. '
                           'Gaia DR3’s curved path fits a somewhat shorter orbit (about 7.5 years) better than this 8.7-year one, '
                           'so the timing of the close passes is the least certain part of the picture.')),
}[s['key']]
m1, m2 = CFG['m1'], CFG['m2']; M12 = m1 + m2
if s['key'] == 'waltz':
    # the shapes allow 0 to 50% extra light; Gaia DR3 asks for at least 16% of all the light from the third star, so
    # draw the shape fit with extra light held at 0.2 of the pair's (a share of 1/6 of all the light)
    row = [r for r in S['L3_profile'] if r['L3'] == 0.2][0]
    S = dict(S, rs=row['rs'], k=row['k'], cos_i=float(np.cos(np.radians(row['incl_deg']))), J=row['J'], L3=0.2)
P1 = b['P']; a1 = (G * M12 * (P1 / 2 / np.pi) ** 2) ** (1 / 3) / RSUN
R1 = a1 * S['rs'] / (1 + S['k']); R2 = S['k'] * R1; i1 = float(np.arccos(S['cos_i']))
P2, tp = b['P2'], b['tp']; e2, w2 = F['best_e'], F['best_w']
i2 = np.radians(CFG['i2']); a12sini = b['A'] / AU_MIN
fm = a12sini ** 3 / (P2 / 365.25) ** 2; m3 = 0.5
for _ in range(80): m3 = (fm * (M12 + m3) ** 2) ** (1 / 3) / np.sin(i2)
a2 = (G * (M12 + m3) * (P2 / 2 / np.pi) ** 2) ** (1 / 3)
# light: pair from the eclipse shapes (J, k); third star's share from Gaia's forecast (Waltz) or ~0 (Beacon)
beta = {'waltz': 0.2 / 1.2, 'beacon': 0.002}[s['key']]
L1 = 1 / (1 + S['J'] * S['k'] ** 2); light = [round(L1 * (1 - beta), 5), round((1 - L1) * (1 - beta), 5)]; light.append(round(1 - sum(light), 5))
# the player puts the deep eclipse (star 2 in front) at true anomaly pi/2 - w1: a circular pair, w1 = 0, phase from T0
yrs = np.round(np.arange(1990, 2060.001, 0.1), 1)
T = (yrs - 2000.0) * 365.25 + 2451544.5 - 2457000.0
Mdeep = np.pi / 2
rows = []
for t in T:
    M1 = (Mdeep + 2 * np.pi * (t - b['T0']) / P1) % (2 * np.pi)
    M2 = (2 * np.pi * (t - tp) / P2) % (2 * np.pi)
    rows.append([round(float(v), 6) for v in (t, a1, 0.0, i1, 0.0, 0.0, M1, P1, a2, e2, i2, 0.0, w2 % (2 * np.pi), M2, P2)])
named = dict(P1=P1, a1_Rsun=a1, R1=R1, R2=R2, i1_deg=np.degrees(i1), m1=m1, m2=m2, m3=m3, i2_deg=CFG['i2'], P2=P2, e2=e2, w2=w2, Tp2=tp,
             a12sini_AU=a12sini, a2_AU=a2, light=light, l3=light[2],
             note=('Inputs: data/fit_full.json (outer orbit, best fit), data/shape.json (pair), data/gaia_forecast.json (Waltz: tilt '
                   'and light share). Pair masses as in make_sim.py. P1, P2, Tp2 in days (BJD-2457000). Written by make_sim.py.'))
dump(named, os.path.join(s['data'], 'best_fit_named.json'))
out = dict(tic=s['tic'], made_by='cases/TTC-0026/orbit-model/scripts/make_sim.py',
           source=f"cases/{s['case']}/orbit-model/data/best_fit_named.json",
           note=('Angles in radians; observer on +z; sky orientation (rotation about the line of sight) is not known from eclipses. '
                 'Inner sizes in solar radii, outer in AU, times in days (BJD-2457000). Two fixed ellipses (no gravity model): '
                 'the outer orbit from the eclipse-timing fit.'),
           masses=[m1, m2, round(float(m3), 4)], radii=[round(float(R1), 4), round(float(R2), 4)], light=light, limb=CFG['limb'],
           names=CFG['names'], caveat=CFG['caveat'].format(i2=CFG['i2']), measured_years=[2019, 2024], start_year=2020,
           columns=['t', 'a1', 'e1', 'i1', 'O1', 'w1', 'M1', 'P1', 'a2', 'e2', 'i2', 'O2', 'w2', 'M2', 'P2'],
           years=[float(y) for y in yrs], rows=rows)
dst = os.path.join(ROOT, 'cases', s['case'], 'orbit-sim.json')
json.dump(out, open(dst, 'w'), separators=(',', ':'))
print(os.path.getsize(dst), 'bytes; m3 %.3f a2 %.2f AU a1 %.2f Rsun R1 %.3f R2 %.3f i1 %.1f light %s' % (m3, a2, a1, R1, R2, np.degrees(i1), light))
