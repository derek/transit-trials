> Case TTC-0043 "Swarm". The blind-test report below is kept as written; the two updates at the end (the system model and group 2) were added after the project lead released the blind. Data and scripts: [searches/TTS-0189](../../searches/TTS-0189/README.md). Project paths such as `blind-test/...` and `/mnt/project-files/...` in the text are on the project drive, not in this repository; the files that matter are copied to `searches/TTS-0189/data/`.

# Blind exploration of TYC 7188-1606-1 (TIC 71670626, Gaia DR3/DR4 5448465052078103040)

Written 5 Dec 2026. Blind: no literature, SIMBAD, ADS, ExoFOP/TOI, NASA planet tables, VSX or ESA candidate lists were opened. Everything below is a lead/unvetted reading.

## Result
**No planet-like signal in TESS. The interesting thing is the star itself: Gaia DR4 describes it as a hierarchical multiple star (an inner double-lined pair with a 17.43-day orbit, plus a third body on a roughly 505-day astrometric orbit), and a fainter neighbour 1.9 arcsec away moves with it.** I called it right as "a multiple star", wrong about which period DR4's two-body table would show. Because Gaia's own DR4 pipeline already publishes these orbits, this is not a new find from us; it shows the pipeline reads the star correctly.

## Sealed predictions vs DR4 (sealed 13:39 UTC, hashes in docs/blind_tests/SEALS.csv; scoring rule fixed in advance)
| id | claim | stated p | outcome |
|---|---|---|---|
| D1 | DR4 has an orbit/acceleration solution | 75% | hit (two: nss_two_body_orbit and nss_multiple_orbits) |
| D2 | nss_two_body_orbit period 150-1800 d | 55% | **miss**: 17.434 d (SB2). The 150-1800 d range is matched by the 504.8 d period in nss_multiple_orbits, but I named the two-body column, so it is scored a miss |
| D3 | DR4 parallax 17.5-18.6 mas | 60% | hit, barely: 17.588 mas (DR3 said 18.06; the binary motion had inflated it) |
| D4 | DR4 RUWE above 2 | 80% | hit: 10.5 |
| T1 | TESS spin signal, 0.5-15 d, FAP under 1% | 60% | hit (8.4, 9.2, 8.9 d in 3 of 4 SPOC sectors; sector 9 gave 4.9 d; QLP shows none) |
| T2 | TESS dips that survive vetting | 12% | miss (no dips), the outcome I thought more likely |
Score: 4 hits, 2 misses, Brier 0.123 (always saying 50% gives 0.25). Six predictions is too few to say we are well calibrated; the 95% range on 4/6 is 30-90%.
Ranked explanations (Stage 1): close pair 45%, young star plus low-mass companion 20%, hierarchical triple 15%, bad Gaia data 15%, planet 5%. Closest was the triple (15%), with the close pair also right. Mild over-weight on "close pair alone".

## What DR4 says (tables on the blind-test allow-list)
- nss_two_body_orbit: SB2 (two sets of spectral lines), P = 17.434 +/- 0.002 d, e = 0.30, K1 18.3 and K2 20.5 km/s (two stars of near-equal mass, ratio about 0.9).
- nss_multiple_orbits: two orbits at once. A 504.8 +/- 0.4 d astrometric orbit (e 0.44, orbit tilted about 23 degrees from face-on, photocentre semi-major axis 4.0 mas) and the same 17.45 d orbit again (0.39 mas). I read this as an inner 17-day pair with a third body going round on about 1.4 years. Mass of the third body not derived here.
- nss_masses: m1 = 0.76 solar.
- All-source astrometry: RUWE 10.5, parallax 17.59 +/- 0.15 mas (about 57 pc). Gaia's own spectra flag more than two thirds of transits as double-lined.
- Neighbour: DR4 5448465052078627584, 1.9 arcsec away, G 13.6, BP-RP 3.6 (a red dwarf), parallax 17.73 +/- 0.04, proper motion close to the primary's: probably a wide companion (not tested further).
- Gaia's automatic star-type fit (teff 5240 K, A_V 1.65) is not consistent with TIC's 4055 K and zero extinction. It assumed one star; I don't trust it.

## TESS (DIPLO, pinned version; SPOC full-frame S9/36/62/63, 2-min S62/63, QLP six sectors)
- Quiet star: scatter 0.03-0.07%.
- Repeating-dip search, real vs upside-down: best real peak 9.1 (15.4 d, 0.04% deep); upside-down noise reached 12.5; frozen cutoff 12.0. All real peaks fail the first gate. Single-dip search: two events at significance 6.1 and 5.1; the upside-down run produced 7.4. Nothing.
- No eclipses are expected: the orbits are tilted 23-29 degrees from face-on.
- Fakes (24 planets planted in the real light curve, period 1-50 d, 1-8 Earth radii, using TIC radius 1.29 solar): 16 recovered (67%, 95% range 47-81%). Radius 3 Earth radii or more: 12 of 13 (92%, range 67-99%; the miss was a 36-day grazing fake with two dips). Under 3 Earth radii: 4 of 11 (36%, range 15-65%). So a transiting planet of 3 Earth radii or more would very likely have been caught, within these sectors. A light curve blended with a bright companion pair would dilute planet depth, so this is optimistic for planets on the companions.
- Rotation: 8.4-9.2 d. Could be spin or an echo of the 17.4 d orbit (half period is 8.7 d); not separated.

## Not done / unmeasured
- Known-list cross-match (TOI, CTOI, TCE, NASA planet tables) and LAMOST: skipped on purpose, run at unblinding. Literature look-up, Hipparcos HD name and spectral type: not read.
- DR4 epoch astrometry, photometry, RV via ESA DataLink: **unmeasured**, the server returned HTTP 500 / proxy disconnect on two tries (no second source for DR4 epoch data exists). This means I did not fit the 505 d orbit myself or check the TESS data against Gaia's timing.
- TRICERATOPS: not run (no signal survived).
- One-fifth of what Gaia says is based on a model I did not re-fit.

## Honest problems in my own work
1. Stage 1: I misread the units of the DR2 neighbour list (milliarcseconds) and noted "a second source at large separation". It is 1.9 arcsec away. It did not change the sealed numbers, but I had the information at Stage 1 and missed it.
2. The first DR2 radial-velocity look-up used the DR3 id as the DR2 id, so "no row" was invalid. Re-run with the right DR2 id: still no row.
3. Leak watch: the Tycho-2 cross-match returned only ids. The allow-listed DR4 `ap_xp` table prints a Gaia-derived spectral class ("K"); I read it only after sealing. No catalogue names were seen. The tool's "no names" promise held, but it cannot stop a derived spectral type in `ap_xp`.

## Suggested test improvements
1. blindkit `fetch-prior`: look up the DR2 id automatically (through `dr2_neighbourhood`) instead of assuming it equals the DR3 id.
2. blindkit: add a `resolve` command for name-to-Gaia-id by cross-match tables only, and print neighbours within 5 arcsec with a clear unit, so the 1.9 arcsec companion is seen at Stage 1.
3. blindkit: strip or flag derived spectral-type text (`spectraltype_espels`) in `ap_xp`.
4. DIPLO: a blind config that marks the known-list and LAMOST steps "not run" instead of making the person remove them by hand.
5. DIPLO Gaia flags: add DR4 `nss_two_body_orbit` / `nss_multiple_orbits` as an information-only check, so a star like this one is labelled "stellar multiple" automatically (DR3 flags showed only RUWE).
6. Blind predictions: name the table for each period (two-body vs multiple). My D2 was lost on that choice, not on the physics.
7. Add a second source for Gaia epoch data (DataLink was down).

---
# Update 5 Dec 2026, 14:10 UTC: the system model (still blind: no literature, SIMBAD, TOI or NASA lists)

## Short answer
At least a triple, probably a quadruple, a fifth body is possible but not supported. All of this is a lead; none of it is vetted.
1. **Pair (stars 1 and 2):** two near-equal K dwarfs, orbit 17.446 d, e about 0.30. Spectroscopic numbers: M sin^3(i) = 0.048 + 0.043 solar masses, mass ratio 0.90 (Gaia radial velocities of both stars). With a tilt of 23-30 degrees, masses about 0.7 and 0.65 solar; the system's total brightness (absolute G 6.4) fits that.
2. **Star 3:** a body orbiting the pair every 505 d (1.38 yr), e 0.44, orbit tilted about 23 degrees from face-on, photocentre orbit 4.04 mas = 0.23 AU. If dark, its mass is about 0.25-0.3 solar (0.15-0.3 allowing for the inner tilt uncertainty): a red dwarf, too heavy for a brown dwarf or planet.
3. **Star 4:** Gaia DR4 5448465052078627584, 1.92 arcsec away (109 AU projected), G 13.6, BP-RP 3.6 (a red dwarf, about 0.2-0.3 solar), parallax 17.73 +/- 0.04 mas vs the primary's 17.67 +/- 0.03 (orbit solution), relative sideways speed 2.4 km/s vs escape about 6.1 km/s, chance alignment roughly 1 in 10 million (rough). Probably bound; the missing proof is a radial velocity or an orbit.
4. **Stability:** outer orbit about 10x wider than the inner (periastron about 0.8 AU vs 0.14 AU); the Mardling-Aarseth limit is about 4x, so the triple is stable.

## Independent orbit fits from Gaia's per-pass positions (read from ESA bulk Parquet because DataLink returned HTTP 500; the same data as DataLink in an earlier project check)
108 usable passes over 5.2 yr; fitted from scratch, CCD errors only.
| | my fit | Gaia DR4 table |
|---|---|---|
| outer period | 505.03 d | 504.82 +/- 0.44 |
| outer e | 0.44 | 0.44 |
| outer a0 | 4.04 mas | 4.02 mas |
| outer tilt | 23.4 deg | 23.0 deg |
| inner period | 17.446 d | 17.447 (astrometric), 17.434 (RV) |
| inner a0 | 0.36 mas | 0.39 mas |
| inner tilt | 30.6 deg | 28.8 +/- 13 deg |
The inner orbit appeared in my own periodogram of the leftovers after the outer orbit (gain 3990 in chi-square; random periods on shuffled residuals reach at most 882 in 60 tries). Period errors from my fit are too small by about 3x: chi-square per degree of freedom is 9.5 after both orbits.
Mutual tilt of the two orbits: 20 or 50 degrees (the sky direction of an astrometric orbit is ambiguous by 180 degrees), so I can't say whether they are coplanar.

## Hidden-companion checks (all negative or inconclusive)
- Primary leftovers after both orbits: rms 0.092 mas, about 3x the quoted errors. No periodic signal worth trusting (best gain 63 in chi-square, about 7 once scaled by the poor fit).
- Neighbour's own positions (85 passes): scatter 9.6x its errors (RUWE 2.8). Orbit fit improvement is inside the range of 60 shuffled copies. Pushing to 1.2 d periods gives a 3.6 d fit that beats all 40 shuffles (2546 vs 2489), but needs e 0.98 and a 3 mas wobble, which is impossible for a 0.3 solar-mass star: treated as noise fitting, not a companion.
- My idea that the two stars bias each other's positions along the scan direction was tested and not supported (correlation +0.01 and +0.10), so the extra scatter on both stars is unexplained.
- Not done: TESS pixel check for a faint contaminating star; slow-drift check; per-pass radial velocities (DataLink down).
Files: stage2/model/ (README, fit1-3, fitnb, fitnb2, contam).

## Wording
Candidate multiple-star system, unvetted lead. Gaia's own DR4 pipeline already publishes the two orbits, so this is not a new find from us; the independent refit confirms them. Tier: not a planet candidate; no vetting ladder entry until literature and the known-lists have been checked.

---
# Update 5 Dec 2026, 14:20 UTC: group 2 checked in Gaia DR4 (after the project lead released the blind; the Zenodo preprint was the hidden paper, no other literature wanted)
Source of the Zenodo claim: doi 10.5281/zenodo.24843857 (independent researcher, unreviewed preprint, 4 Dec 2026). I read its page only.
Group 2 is real in Gaia DR4 and matches what the preprint describes:
| | star A (DR4 5448465189517583360) | star B (DR4 5448465189517583232) |
|---|---|---|
| G, BP-RP | 13.17, 2.67 | 13.22, 2.69 (a near twin) |
| DR4 parallax | 16.89 +/- 0.09 (RUWE 8.1: unreliable) | 17.66 +/- 0.14 (RUWE 10.7) |
| DR4 proper motion (mas/yr) | -103.7, +34.8 | -91.9, +23.6 |
| Gaia orbit | nss_multiple_orbits, type OrbitalAlternativeAcceleration: P 477.3 +/- 1.5 d, e 0.21, tilt 74.7 deg, a0 3.04 mas, significance 29.8; nss_masses m1 0.39, m2 0.07-0.60 solar | none |
- A and B are 0.43 arcsec apart (about 24 AU). A has a companion on a 477-day orbit (a lower-confidence "alternative" solution type), so group 2 is three stars: A, A's companion, B. With group 1's four stars that gives the preprint's seven.
- Group 2 lies 114.0 arcsec from the primary: 6,480 AU projected.
- Same distance: B's parallax (17.66 +/- 0.14) matches the primary's orbit-solution value (17.67 +/- 0.03). A's lower parallax is unreliable (RUWE 8).
- Same motion, roughly: A moves 2.4 mas/yr (0.65 km/s) from the primary; B 14 mas/yr (3.7 km/s). Both are shaken by their own orbits (A's 477 d orbit alone gives a speed amplitude of about 4 km/s), so these numbers can't settle it. Escape speed at 6,480 AU for about 3.5 solar masses is about 1 km/s, and the preprint's 2 km/s radial-velocity gap is above that, which orbital motion inside each group could explain.
- Chance alignment (same distance within 1 pc and same motion within about 10 mas/yr inside a 114 arcsec circle): roughly 1 in a million (rough estimate, typical local star density).
Verdict (lead, unvetted): group 2 is real and almost certainly shares the primary's neighbourhood; whether it is gravitationally bound is not shown. Seven stars is a candidate, as the preprint says. Tier rule: when in doubt, downgrade, so count it as "triple, probably quadruple, possibly seven".
Not done: group 2's own orbit refit from epoch astrometry; radial velocities.
