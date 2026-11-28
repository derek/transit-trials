"""Share of Gaia's G-band light from the bright star, and the light-centre loop Gaia should see.
The fit gives light shares in the TESS band. Gaia's G band is bluer, so the two cool stars count for less.
G - T colour from the TIC relation (Stassun et al. 2019): G-T = 0.00522555 c^3 - 0.0891337 c^2 + 0.633923 c - 0.0324473,
c = Gaia BP-RP. Colours: bright star 5,924 K -> 0.78; larger cool star (~0.75 Msun) 1.21; smaller (~0.55 Msun) 1.90
(Pecaut & Mamajek dwarf table), with a bluer (1.05, 1.70) and a redder (1.40, 2.15) pair as the range.
    python3 gaia_band_share.py <posterior_samples_thinned.csv> <out.json>"""
import sys, json, numpy as np, pandas as pd
S = pd.read_csv(sys.argv[1]); M12 = S.m1+S.m2; Mt = M12+S.m3; a = (Mt*(S.P2/365.25)**2)**(1/3)
gt = lambda c: 0.00522555*c**3-0.0891337*c**2+0.633923*c-0.0324473
l1 = (1-S.l3)/(1+S.fr); l2 = l1*S.fr
pc = lambda x: [round(float(v), 3) for v in np.percentile(x, [2.5, 50, 97.5])]
out = {'percentiles': [2.5, 50, 97.5], 'parallax_mas': 4.0735, 'cases': {}}
for name, (c3, c1, c2) in {'middle': (0.78, 1.21, 1.90), 'pair_bluer': (0.78, 1.05, 1.70), 'pair_redder': (0.78, 1.40, 2.15)}.items():
    b = S.l3*10**(-0.4*gt(c3)); p = l1*10**(-0.4*gt(c1))+l2*10**(-0.4*gt(c2)); L = b/(b+p)
    out['cases'][name] = {'bp_rp': [c3, c1, c2], 'bright_star_share_of_G_light': pc(L), 'light_loop_semimajor_mas': pc(a*np.abs(L*M12/Mt-(1-L)*S.m3/Mt)*4.0735)}
json.dump(out, open(sys.argv[2], 'w'), indent=1); print(json.dumps(out, indent=1))
