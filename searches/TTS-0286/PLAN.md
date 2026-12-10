# TTS-0286 Fragile pairs: frozen plan (9 Dec 2026, before any DR4 pair was counted)

Goal: count the widest pairs of fast-moving stars (the kind a passing dense dark clump could pull apart) in Gaia DR3 and
Gaia DR4, with false-pair counts from a shifted-sky control, one table per separation bin. Stops at counts: no
dark-matter limit is computed here. Derek approved the pilot 9 Dec 2026, 7:48 AM PT.

## Guards
- Never open the sealed seed of the parked gravity test (`prereg_wb_v1`, blind_seed.json).
- A pair's speed difference is used only as a keep-or-drop cut (Delta-mu rule below). It is never tabulated or plotted
  against separation.

## Finder (same code and same cuts for DR3, DR4, the shifted-sky control and the fakes)
Star list: parallax > 1.4286 mas (distance under 700 pc), parallax_over_error > 5, and a sideways speed
4.74047 * pm / parallax above 85 km/s for BOTH stars of a pair.
Pair: angular separation at least 3 arcsec; projected separation under 206,265 AU (1 pc) using the error-weighted mean
parallax; parallaxes agree within 3 sigma (combined); proper-motion difference
Delta-mu <= Delta-mu_orbit + 1.0 sigma_Delta-mu with sigma_Delta-mu <= 0.12 mas/yr, where Delta-mu_orbit is the
circular-orbit maximum for a total mass of 5 Msun (the Ramirez and Buckley 2023 rule, MNRAS 525, 5813).
Both stars main sequence by one fixed colour-magnitude line: M_G <= 4.0 * (BP-RP) + 3.0, with M_G from the star's own
parallax. Triples (a star in two pairs) are dropped, both pairs.
The finder does NOT use El-Badry's chance-alignment number R; false pairs are measured by the control instead.

## Separation bins (AU, projected)
1e3-3e3, 3e3-1e4, 1e4-3e4, 3e4-1e5, 1e5-2.06e5. Pairs closer than 1,000 AU are listed but not used.

## Shifted-sky control (treated identically)
Copy of the star list moved on the sky by a fixed offset; pair each original star with the moved copy of another star,
same cuts. Offsets: (+1.0, 0), (-1.0, 0), (0, +1.0), (0, -1.0) degrees. Real pairs cannot survive (their partner is
now 1 degree away). False pairs per bin = mean over the four offsets; the 95% range is the exact Poisson range of the
summed count, scaled by 1/4.

## Known answer (DR3), pass mark
Key = rows of El-Badry, Rix and Heintz 2021 (VizieR J/MNRAS/506/2269, parallax > 1.4 mas) that pass the cuts above
(R <= 1, BinType MS+MS, theta >= 3 arcsec, both stars v > 85 km/s, distance under 700 pc, Delta-mu rule).
Pass: our finder, run on Gaia DR3 itself, recovers at least 90% of the key. Otherwise STOP and report.
DISCLOSED BEFORE THE RUN: applying the published cuts to the catalogue gives 23,325 rows, not the 9,637 Ramirez and
Buckley report (26,167 if only one star must exceed 85 km/s). The extra cuts they used are not in the paper text we
could read. The key is therefore the 23,325-row replica, a looser set than theirs; the 9,637 cannot be checked.

## Fake pairs, pass mark
Fake companions are added to real fast stars from the star list: same parallax and proper motion plus an orbital
velocity offset (circular, 5 Msun, random phase and direction), separation log-uniform 1e3-2.06e5 AU, random position
angle, errors copied from a real star of similar G. 20,000 fakes per run (about 4,000 per bin). Pass: at least 80%
recovered in every bin. A bin below 80% is reported and its DR4 count is marked "not trustworthy".

## DR4 run and the control rule
Same finder on Gaia DR4 (ESA archive first; ESA bulk files as the second source; any other copy used is named).
The DR3-versus-DR4 comparison of a bin is valid only if its control false pairs are under 20% of the real pairs.

## Hidden partners (step 5), applied to DR3 and DR4 alike where the data exist
Drop a pair if either star has RUWE > 1.4, or a non-single-star solution (DR3 nss_two_body_orbit/nss_acceleration;
DR4 nss tables), or in DR4 a Gaia per-visit radial-velocity or per-visit position scatter flag (epoch RV
renormalised GoF above 4 or an epoch-astrometry fit whose chi2 rejects a single-star motion). Counts before and after
the drop are both reported.

## Output
One table: per separation bin, pairs and false pairs for DR3 and DR4 (before and after hidden-partner drop), 95%
ranges (Wilson for fractions, exact Poisson for counts). No limit, no model, no "dark matter found" wording.
