"""Export Trinity's orbits for the website's orbit player (cases/TTC-0005/orbit-sim.json).

Run from the repository root: python3 cases/TTC-0005/orbit-model/scripts/make_sim.py

Unlike Jitter and Metronome, Trinity has no three-star gravity model: its outer orbit is the light-travel-time
fit to 26 years of eclipse times (searches/TTS-0029/data/tic167304040/ltte_fit.json, 16-year orbit), and the pair
comes from the TESS eclipse-shape fit (ebfit_167304040_v2.json) and the 2017 GALAH spectrum (cases/TTC-0005/
spectrum/spectro.json, pair mass 1.94 Suns). Both orbits are fixed ellipses (no slow changes), so the player
shows the same eclipses every year: that is a simplification, not a forecast.

Choices made only for the picture (none of them is measured):
- the outer orbit is drawn edge-on (tilt 90 degrees), which gives the third star its smallest possible mass
  (about 1.04 Suns); a more face-on orbit would need a heavier third star;
- both orbits are drawn with the same sky orientation (rotation about the line of sight), which eclipses can't measure;
- the pair's mass is split 55/45 between the two stars (the spectrum weighs only the pair together).
"""
import os, json
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
D = os.path.join(ROOT, 'searches', 'TTS-0029', 'data', 'tic167304040')
G = 2.959122082855911e-4          # AU^3 / (Msun day^2)
RSUN = 1 / 215.032                 # AU
P0, T00, SECOFF = 5.819133, 1549.199829, 0.432592     # TESS schedule (scripts/tic167304040/base.py)

lt = json.load(open(os.path.join(D, 'ltte_fit.json')))['best']
P2, tp, A_min, e2, w2, c0, c1 = lt
eb = json.load(open(os.path.join(D, 'ebfit_167304040_v2.json')))
sp = json.load(open(os.path.join(ROOT, 'cases', 'TTC-0005', 'spectrum', 'spectro.json')))
row = [r for r in sp['rows'] if r['source'] == 'primary_at_nu=pi/2-w' and r['dsep'] == 0][0]
M12 = row['M12']; m1, m2 = 0.55 * M12, 0.45 * M12
rs, k, ci, J, L3 = (eb[n][0] for n in ('r1_plus_r2', 'k', 'cos_i', 'J', 'L3'))
ecw, esw = eb['ecosw'][0], eb['esinw'][0]
e1 = float(np.hypot(ecw, esw)); w_fit = float(np.arctan2(esw, ecw))
P1 = P0 * (1 + c1 / 1440)                                   # the average schedule's period (O-C slope in min/day)
a1 = (G * M12 * (P1 / 2 / np.pi) ** 2) ** (1 / 3) / RSUN    # solar radii
R1 = a1 * rs / (1 + k); R2 = k * R1
i1 = float(np.arccos(ci))

# third star's mass for an edge-on outer orbit, from the light-time swing: a12 sin i = A c
asini = A_min * 60 * 299792.458 / 1.495978707e8            # AU
fm = asini ** 3 / (P2 / 365.25) ** 2                        # mass function, Suns
m3 = 1.0
for _ in range(60): m3 = (fm * (M12 + m3) ** 2) ** (1 / 3)
a2 = (G * (M12 + m3) * (P2 / 2 / np.pi) ** 2) ** (1 / 3)   # AU, third star relative to the pair's centre

# The player puts the deep eclipse (star 2 in front) at true anomaly pi/2 - w. Pick w (the fit's angle or that
# plus 180 degrees, which swaps the two eclipses) so the shallow one follows the deep one at TESS's phase 0.4326.
def M_of(nu, e):
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); return E - e * np.sin(E)
def sec_phase(w):
    return ((M_of(-np.pi / 2 - w, e1) - M_of(np.pi / 2 - w, e1)) / (2 * np.pi)) % 1
w1 = min((w_fit, w_fit + np.pi), key=lambda w: abs(sec_phase(w) - SECOFF))
M_deep = M_of(np.pi / 2 - w1, e1)

# Outer orbit: ltte.py's delay A[(1-e^2)/(1+e cos v) sin(v+w) + e sin w] is the pair moving away from Earth.
# The player's z points at Earth, and its outer orbit is the third star around the pair's centre, which moves
# opposite the pair: the third star's angle is the fit's w with z towards Earth.
yrs = np.round(np.arange(1990, 2060.001, 0.1), 1)
T = (yrs - 2000.0) * 365.25 + 2451544.5 - 2457000.0
rows = []
for t in T:
    M1 = (M_deep + 2 * np.pi * (t - T00) / P1) % (2 * np.pi)
    M2 = (2 * np.pi * (t - tp) / P2) % (2 * np.pi)
    rows.append([round(float(v), 6) for v in (t, a1, e1, i1, 0.0, w1 % (2 * np.pi), M1, P1,
                                               a2, e2, np.pi / 2, 0.0, w2 % (2 * np.pi), M2, P2)])

# light shares from the eclipse fit (ebfit167_v2.py: third light L3 is a fraction of the pair's light)
Lp1, Lp2 = 1.0, J * k ** 2
tot = (Lp1 + Lp2) * (1 + L3)
light = [round(Lp1 / tot, 5), round(Lp2 / tot, 5)]; light.append(round(1 - sum(light), 5))

named = dict(P1=P1, e1=e1, w1=float(w1), i1_deg=float(np.degrees(i1)), a1_Rsun=float(a1), R1=float(R1), R2=float(R2),
             M12=M12, m1=m1, m2=m2, m3=float(m3), P2=P2, P2_yr=P2 / 365.25, e2=e2, w2=w2, Tp2=tp,
             a12sini_AU=float(asini), a2_AU=float(a2), light=light, l3=light[2],
             note=('Inputs: searches/TTS-0029/data/tic167304040/ltte_fit.json (outer orbit), ebfit_167304040_v2.json '
                   '(pair shape, light), cases/TTC-0005/spectrum/spectro.json (pair mass). Drawing choices: outer orbit '
                   'edge-on (m3 is then the minimum mass), common sky orientation, 55/45 mass split. P1, P2, Tp2 in days (BJD-2457000). Written by make_sim.py.'))
json.dump(named, open(os.path.join(ROOT, 'cases', 'TTC-0005', 'orbit-model', 'data', 'best_fit_named.json'), 'w'), indent=1)

out = dict(
    tic=167304040, made_by='cases/TTC-0005/orbit-model/scripts/make_sim.py',
    source='cases/TTC-0005/orbit-model/data/best_fit_named.json',
    note=('Angles in radians; observer on +z; sky orientation (rotation about the line of sight) is not known from eclipses. '
          'Inner sizes in solar radii, outer in AU, times in days (BJD-2457000). Two fixed ellipses (no gravity model): '
          'the outer orbit from the 26-year eclipse-timing fit, drawn edge-on (third star at its minimum mass).'),
    masses=[round(m1, 4), round(m2, 4), round(float(m3), 4)], radii=[round(float(R1), 4), round(float(R2), 4)],
    light=light, limb=[0.30, 0.25],
    names=['larger star of the pair', 'smaller star of the pair', 'third star (not yet seen)'],
    caveat=('The third star’s path comes from eclipse times: ASAS from 2000 to 2009 and TESS from 2018 to 2026 (only TESS '
            'measured the eclipse shapes, so only those years are marked as measured). Its tilt is not known, so it is drawn '
            'edge-on, where it weighs least (about one Sun). The two orbits are drawn as fixed ellipses, so the eclipses look '
            'the same every year, and the two stars’ split of the pair’s 1.9 Suns is a guess.'),
    measured_years=[2018, 2026], start_year=2018,
    columns=['t', 'a1', 'e1', 'i1', 'O1', 'w1', 'M1', 'P1', 'a2', 'e2', 'i2', 'O2', 'w2', 'M2', 'P2'],
    years=[float(y) for y in yrs], rows=rows)
dst = os.path.join(ROOT, 'cases', 'TTC-0005', 'orbit-sim.json')
json.dump(out, open(dst, 'w'), separators=(',', ':'))
print(os.path.getsize(dst), 'bytes; m3 %.3f a2 %.2f AU a1 %.2f Rsun R1 %.3f R2 %.3f i1 %.2f deg sec phase %.4f light %s'
      % (m3, a2, a1, R1, R2, np.degrees(i1), sec_phase(w1), light))
