#!/usr/bin/env python3
"""Orbit player data for TTC-0043 (Swarm): a 17.4-day pair and a 505-day third body, drawn as two fixed ellipses from Gaia DR4's
orbit tables (searches/TTS-0189/data/numbers.json). Nothing here is a new measurement: a picture of the published orbits.
Orbit 1 = the pair; orbit 2 = the third body round the pair. Phases and the sky rotation are not known, so they are arbitrary.
Run from the repo root: python3 cases/TTC-0043/orbit-model/scripts/make_sim.py"""
import json, os, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
G, RSUN = 2.959122082855911e-4, 1 / 215.032
N = json.load(open(os.path.join(ROOT, 'searches/TTS-0189/data/numbers.json')))
P1, e1 = N['dr4_two_body']['period'], N['dr4_two_body']['eccentricity']          # 17.434 d, 0.298 (spectroscopic)
P2, e2 = N['dr4_multiple']['period'], N['dr4_multiple']['eccentricity']          # 504.8 d, 0.442 (astrometric)
w1, w2 = np.radians(16.79), np.radians(65.17)                                    # DR4 arguments of periastron (two-body SB2 table; multiple-orbit table)
i1, i2 = np.radians(25.0), np.radians(N['dr4_multiple']['inclination'])          # pair tilt: our choice inside Gaia's 28.8 +/- 13; outer: Gaia
m1, m2, m3 = 0.70, 0.65, 0.28                                                    # our estimates (REPORT.md)
R1, R2 = 0.68, 0.62
L = [0.5686, 0.4184, 0.0130]                                                     # main-sequence luminosity ~ mass^4, normalised
a1 = (G * (m1 + m2) * (P1 / 2 / np.pi) ** 2) ** (1 / 3) / RSUN                   # Rsun
a2 = (G * (m1 + m2 + m3) * (P2 / 2 / np.pi) ** 2) ** (1 / 3)                     # AU
yrs = np.round(np.arange(1990, 2060.001, 0.1), 1)
T = (yrs - 2000.0) * 365.25 + 2451544.5 - 2457000.0
rows = []
for t in T:
    M1 = (2 * np.pi * (t - 388.5) / P1) % (2 * np.pi); M2 = (2 * np.pi * (t - 388.5 + 120.0) / P2) % (2 * np.pi)
    rows.append([round(float(v), 6) for v in (t, a1, e1, i1, 0.0, w1, M1, P1, a2, e2, i2, 0.0, w2, M2, P2)])
src = 'cases/TTC-0043/orbit-model/data/best_fit_named.json'
json.dump(dict(P1=P1, e1=e1, w1=w1, i1_deg=25.0, a1_Rsun=a1, R1=R1, R2=R2, m1=m1, m2=m2, m3=m3, i2_deg=float(np.degrees(i2)), P2=P2, e2=e2, w2=w2,
               Tp2=388.5, a2_AU=a2, light=L, l3=L[2], pair_only=False,
               note='Written by cases/TTC-0043/orbit-model/scripts/make_sim.py from searches/TTS-0189/data/numbers.json. Periods and eccentricities and the outer tilt are from Gaia DR4; the pair tilt (25 degrees), masses, sizes and light shares are our estimates; phases are arbitrary. Days are BJD-2457000.'),
          open(os.path.join(ROOT, src), 'w'), indent=1)
out = dict(tic=71670626, made_by='cases/TTC-0043/orbit-model/scripts/make_sim.py', source=src,
           note='Angles in radians; observer on +z. Inner sizes in solar radii, outer in AU, times in days (BJD-2457000). Two fixed ellipses (no gravity model): the periods, shapes and outer tilt are from Gaia DR4; phases and the sky rotation are arbitrary.',
           masses=[m1, m2, m3], radii=[R1, R2], light=L, limb=[0.45, 0.22],
           names=['larger star of the pair', 'smaller star of the pair', 'third body (red dwarf, probably)'],
           caveat="Orbit periods (17.4 and 505 days), shapes and the outer orbit's tilt are from Gaia DR4. The masses (0.70 and 0.65 Suns for the pair, about 0.28 for the third body if it gives off no light) and the pair's tilt (25 degrees) are our estimates, and the stars' sizes and brightness are typical for such stars. Where each star is on its orbit, and how the picture is turned on the sky, are not known and are arbitrary. Neither orbit crosses in front of the other as seen from here, so TESS sees no eclipses. The fourth star (1.9 arcsec away) and the second group are not drawn.",
           measured_years=[2014.9, 2020.2], start_year=2016.0, columns=['t', 'a1', 'e1', 'i1', 'O1', 'w1', 'M1', 'P1', 'a2', 'e2', 'i2', 'O2', 'w2', 'M2', 'P2'],
           years=[float(y) for y in yrs], rows=rows, sizes=[6, 5.5, 3])
json.dump(out, open(os.path.join(ROOT, 'cases/TTC-0043/orbit-sim.json'), 'w'), separators=(',', ':'))
print('a1 %.1f Rsun (%.3f AU), a2 %.2f AU' % (a1, a1 * RSUN, a2))
