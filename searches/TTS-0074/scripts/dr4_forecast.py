"""Gaia DR4 forecasts (written 29 Nov 2026, before the 2 Dec 2026 release) for the three strongest
TTS-0074 triples: the outer orbit's period, eccentricity and closest-pass time from the TESS timing
(data/final_fit.json), and the size of the light centre's loop on the sky.

Loop size: the pair moves a12 = a12 sin i / sin i around the centre of mass, the third star the other
way by a12 * m12/m3. Gaia sees the light centre, so the loop is a12 * |beta * m12/m3 - (1 - beta)|,
with beta the third star's share of the light in Gaia's G band (main-sequence table as in
light_check.py, pair masses as in final_fit.json). For each tilt i the third star's mass follows from
the timing's mass function. Tilts are drawn at random directions in space (cos i uniform), keeping
third stars up to 3.5 Suns. Parallax: Gaia DR3.  -> data/dr4_forecast.json
"""
import json, numpy as np
from scipy.optimize import brentq
import light_check_table as L
HERE = __file__.rsplit('/scripts/', 1)[0]
F = json.load(open(f'{HERE}/data/final_fit.json')); LC = json.load(open(f'{HERE}/data/light_check.json'))['stars']
PLX = {470124714: 7.0238, 418292424: 5.4182, 427240420: 20.8548}
PAIR = {470124714: None, 418292424: None, 427240420: (0.430, 0.152)}
rng = np.random.default_rng(11); out = {}
for t, plx in PLX.items():
    p = F[str(t)]; b = LC[str(t)]['three_stars']
    m1, m2 = PAIR[t] or (b['m1'], b['m2']); m12 = m1 + m2; fm = p['fm']
    G12 = -2.5 * np.log10(10 ** (-0.4 * L.mags(m1)[0]) + 10 ** (-0.4 * L.mags(m2)[0]))
    ci = rng.uniform(0, 1, 20000); si = np.sqrt(1 - ci ** 2); keep = si > 0.05; si = si[keep]
    m3 = np.array([brentq(lambda m: (m * s) ** 3 / (m12 + m) ** 2 - fm, 1e-4, 1e4) for s in si])
    ok = m3 <= 3.5; si, m3 = si[ok], m3[ok]
    G3 = np.array([L.mags(max(m, 0.1))[0] if m >= 0.1 else 99 for m in m3])
    beta = 10 ** (-0.4 * G3) / (10 ** (-0.4 * G3) + 10 ** (-0.4 * G12))
    a12 = p['a12sini_AU'] / si
    alpha = a12 * np.abs(beta * m12 / m3 - (1 - beta)) * plx
    dark = a12 * plx
    q = lambda v: [round(float(x), 2) for x in np.percentile(v, [10, 50, 90])]
    out[str(t)] = dict(P2=p['P2'], P2_lo=p['P2_lo'], P2_hi=p['P2_hi'], e=p['e'], e_err=p['e_err'], tp_btjd=p['tp'], w=p['w'],
                       m12=m12, parallax_mas=plx, kept_fraction=float(ok.mean()),
                       loop_mas_10_50_90=q(alpha), loop_if_dark_third_mas_10_50_90=q(dark), m3_10_50_90=q(m3), beta_G_10_50_90=q(beta),
                       loop_edge_on_mas=round(float(p['a12sini_AU'] * plx * abs(beta[np.argmax(si)] * m12 / m3[np.argmax(si)] - (1 - beta[np.argmax(si)]))), 2))
    print(t, out[str(t)])
json.dump(out, open(f'{HERE}/data/dr4_forecast.json', 'w'), indent=1)
