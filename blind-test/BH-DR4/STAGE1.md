# Blind test BH-DR4, Stage 1 judgements (sealed)

**Result:** of the 60 anonymised Gaia DR4 orbits, I judge **20 as black-hole candidates** (7 high, 5 moderate, 8 low confidence), **9 as neutron-star candidates**, **11 as ordinary binaries** and **20 as bad (unreliable) orbits**. These are judgements from the supplied files alone; every "black hole" or "neutron star" below means *candidate*.

Written 3 Dec 2026 (UTC) before the answer key was opened. Stage 2 will score this file as committed, without revising it.

## What I used, and what I did not

- Inputs: only `/mnt/project-files/blind-test/BH-DR4/input/BT-01..BT-60` (orbit.json, epoch_astrometry.csv, photometry.json) and that folder's README.md. I did not open `sealed/`, any other project folder, the web, any archive or catalogue, the verdicts table, the ledger, or the repository's black-hole search code or notes.
- Disclosure: the session starts with the project's memory index already loaded into my context, without my asking. It mentions, in general terms, that the project ran a Gaia DR4 black-hole search on 2 Dec. It names no BT code, and I did not read any memory file or use that index for any judgement here. Every call below comes from the numbers in the folder.
- Code: written from scratch for this test with numpy/scipy (`stage1_code/` next to this file). The main-sequence mass/brightness table in it is a rough one typed from general knowledge, not looked up.

## How I judged, in plain words

Gaia watches a star wobble on the sky. The size of the wobble, the time it takes, and the star's distance give the **mass function** `f = a0^3 / P^2` (a0 in AU, P in years), which is a hard floor on the companion's mass in solar masses whenever the wobble is real: the companion weighs at least `f`. Then three questions:

1. **Is the orbit real?** I refit every orbit from the per-scan positions myself (5 position/motion/parallax terms plus Thiele-Innes constants, period, eccentricity, periastron), searched all periods from 5 to 6000 days for a better one, compared the orbit against a simple drift-plus-acceleration model, and refit two interleaved halves of the scans **from scratch** to see if each half finds the same orbit. Orbits that fail (another period as good, halves disagree, barely better than a drift, very low significance, period much longer than the ~5-year span) are **bad orbit**.
2. **Could the companion be an ordinary star?** A normal star heavy enough to explain the wobble would usually be bright, and its light would show (and would shrink the wobble). For a main-sequence primary I computed the largest wobble any pair of normal stars (or a star plus a close pair of normal stars) with the observed total brightness could produce; a wobble bigger than that needs a **dark** companion. For a giant primary, a normal companion must be lighter than the giant (heavier stars age first), which needs a giant of at least `4 f` solar masses; I checked whether the star's brightness and colour allow that.
3. **How heavy is the dark companion?** Using the primary's mass from its brightness: dark and above ~3 solar masses is a **black hole** candidate; dark and ~1.3-2.5 is a **neutron star** candidate (white dwarfs top out near 1.4, so 1.2-1.4 is ambiguous and gets low confidence); otherwise **ordinary binary**.

**Caveats that apply to everything:** there is no sky position, so I cannot correct for dust; distant red giants may be much brighter and heavier than they look, which is why most giant cases carry low confidence. The per-transit G magnitude is constant within each file, so no brightness variability was usable.

**A finding about the input files:** the README says `t_periastron` counts days from JD 2455197.5, but the published elements only fit the scans if it counts from **J2017.5** (JD 2457936.875, i.e. 2739.375 d later). I confirmed this on six orbits (fit chi2 drops e.g. from 1892 to 22 for BT-20) and used J2017.5 throughout. Along-scan positions follow `w = dRA* sin(psi) + dDec cos(psi) + plx * f_AL`.

## Ranked black-hole candidate list (most to least confident)

| Rank | Code | Confidence | Period (d) | Mass function (Msun) | Dark companion (Msun, rough range) |
|---|---|---|---|---|---|
| 1 | BT-43 | high | 1889 | 19.3 | 20.3-22.5 |
| 2 | BT-13 | high | 104 | 13.4 | 14.0-16.6 |
| 3 | BT-07 | high | 84 | 9.6 | 10.1-15.2 |
| 4 | BT-46 | high | 620 | 7.5 | 8.0-10.2 |
| 5 | BT-36 | high | 1402 | 7.9 | 8.6-13.0 |
| 6 | BT-42 | high | 928 | 8.2 | 9.0-10.9 |
| 7 | BT-55 | high | 22 | 7.1 | 8.0-12.0 |
| 8 | BT-32 | moderate | 1821 | 13.4 | 12.5-19.1 |
| 9 | BT-11 | moderate | 1236 | 8.7 | 9.2-14.3 |
| 10 | BT-04 | moderate | 1172 | 11.9 | 10.6-20.8 |
| 11 | BT-45 | moderate | 2145 | 8.0 | 7.7-11.7 |
| 12 | BT-49 | moderate | 1146 | 6.6 | 6.3-13.6 |
| 13 | BT-09 | low | 90 | 4.9 | 5.3-10.0 |
| 14 | BT-10 | low | 172 | 2.9 | 3.8-6.8 |
| 15 | BT-40 | low | 173 | 8.6 | 8.0-10.2 |
| 16 | BT-41 | low | 91 | 2.9 | 3.7-5.1 |
| 17 | BT-26 | low | 1849 | 1.9 | 2.7-5.3 |
| 18 | BT-14 | low | 1643 | 1.4 | 2.2-4.6 |
| 19 | BT-16 | low | 1691 | 2.6 | 3.5-6.3 |
| 20 | BT-54 | low | 1654 | 2.4 | 3.2-6.3 |

The companion range uses the 16th-84th percentile of the mass function and a primary mass 15% either side of the estimate (giants: 0.8-3 Msun). It is a guide, not a fit result.

## Every code

| Code | Judgement | Confidence | Reason (one line) |
|---|---|---|---|
| BT-01 | bad orbit | moderate | 36.8-d orbit on a slightly evolved star fits poorly (scatter 4.8x the stated errors); a 121-d period fits about as well and the two halves of the data disagree on the size. |
| BT-02 | ordinary binary | low | Red giant, 1711-d orbit, mass function 1.2: a giant of about 4 solar masses with a normal companion fits if the star is dimmed by dust; halves agree. |
| BT-03 | neutron star | moderate | Sun-like star (about 1.1 Msun), 635-d orbit very well measured; unseen companion 1.5-1.8 Msun, too big for a normal star or star pair of that light, above most white-dwarf masses. |
| BT-04 | black hole | moderate | Faint orange dwarf, 1172-d orbit with e=0.76; mass function 12 means the companion weighs at least about 9 Msun and is dark; halves agree, but the published significance is only 7. |
| BT-05 | ordinary binary | moderate | Bright yellow giant (absolute G -3.1), 550-d orbit, mass function 1.15: a ~5 Msun giant with a lighter normal star fits naturally. |
| BT-06 | ordinary binary | moderate | Luminous red giant (absolute G -2.3), 1227-d orbit, mass function 1.0: fits a ~4 Msun giant with a normal companion. |
| BT-07 | black hole | high | Red giant in a near-circular 84-d orbit; mass function 9.6, so the companion is at least ~10 Msun, and a normal star that heavy would outshine the giant; both halves give the same orbit. |
| BT-08 | bad orbit | high | 17-d orbit barely beats a simple drift model (dchi2 12), and one half of the data finds a different period. |
| BT-09 | black hole | low | F-type star (about 1.6 Msun), 90-d orbit, mass function 4.9 so companion at least ~5-7 Msun and dark; halves agree on the period, but a 1516-d alternative is only dchi2 15 worse. |
| BT-10 | black hole | low | Luminous giant, 172-d orbit, mass function 2.9: a normal companion would need a giant of 10+ Msun, which this star's brightness and colour do not support; else a dark 4-8 Msun companion. Depends on the giant's true mass. |
| BT-11 | black hole | moderate | Subgiant (about 1.5 Msun), 1236-d orbit measured at very high significance (100); mass function 8.7, so companion ~9-14 Msun and dark. Half-data refits jump to short aliases, so less certain than the top group. |
| BT-12 | ordinary binary | low | Very red giant, 1379-d orbit, mass function 1.6: fits a ~6 Msun giant dimmed by dust with a normal companion. |
| BT-13 | black hole | high | Sun-like star (1.0 Msun), 104-d orbit with e=0.73; mass function 13.4 gives an unseen companion of ~14-17 Msun; halves agree. |
| BT-14 | black hole | low | Yellow giant 5 kpc away, 1643-d orbit, mass function 1.4: a normal companion needs a 5+ Msun giant, too bright for what is seen; otherwise a dark 2.7-4 Msun object (between neutron-star and black-hole masses). |
| BT-15 | neutron star | moderate | F/G star (about 1.2 Msun), 656-d eccentric orbit, very well measured; dark companion 1.6-1.9 Msun. |
| BT-16 | black hole | low | Very red luminous giant, 1691-d orbit, mass function 2.6: a normal companion needs a giant of 9+ Msun; a dark 4-7 Msun companion is the alternative. Red giants this cool can also fake orbits. |
| BT-17 | neutron star | low | Sun-like star, 1033-d orbit (e=0.74) clearly detected but fits poorly (scatter 4.2x errors); dark companion 1.2-1.4 Msun could equally be a heavy white dwarf. |
| BT-18 | neutron star | moderate | Sun-like star (1.0 Msun), 497-d orbit; dark companion 1.3-1.6 Msun, too heavy for most white dwarfs. |
| BT-19 | bad orbit | high | Published significance 5.1, e=0.80; a 96-d period fits as well (dchi2 0.6) and neither half recovers the 47-d orbit. |
| BT-20 | neutron star | moderate | F/G star (1.1 Msun), 719-d orbit at very high significance; dark companion 1.5-1.7 Msun. |
| BT-21 | bad orbit | high | Red dwarf with e=0.98 and an orbit size only 3 sigma in my refit; a 6-d period fits as well and the parallax refits to 4.3 vs published 6.6 mas. |
| BT-22 | bad orbit | high | 25-d orbit barely beats a simple drift model (dchi2 16); halves find 8 d and 5.5 d instead. |
| BT-23 | bad orbit | moderate | Red dwarf, 31-d orbit: a 1153-d solution fits equally well and one half finds 61 d; the huge implied mass (7 Msun) rests on an ambiguous period. |
| BT-24 | bad orbit | high | The data clearly prefer a 260-d period (dchi2 39 better than the published 39.7 d), and both halves independently find 260 d; at 260 d the companion is ordinary-sized. |
| BT-25 | ordinary binary | low | Very red giant, 49-d orbit with a tiny wobble (0.11 mas), mass function 1.2: fits a ~4 Msun giant behind dust with a normal companion. |
| BT-26 | black hole | low | Distant giant with little reddening, 1849-d orbit, mass function 1.9: a normal companion needs a 6+ Msun giant, brighter than seen; otherwise a dark 3-5 Msun object. |
| BT-27 | bad orbit | high | 42-d orbit barely beats a drift model (dchi2 12); the best fit to all data is an unbound drift and halves disagree (2222 d, 19 d). |
| BT-28 | bad orbit | high | A-type star, 19-d orbit: a 70-d period fits better (dchi2 8), halves find 8 d and 10 d. |
| BT-29 | ordinary binary | low | Red giant, 1370-d orbit, mass function 1.1: fits a ~4 Msun giant with a normal companion. |
| BT-30 | bad orbit | high | Published significance 1.1; refit runs off to a 6000-d period, longer than the 1812-d data span, implying an absurd mass. |
| BT-31 | bad orbit | high | Published significance 5.0; orbit barely beats a drift model (dchi2 3), and 99 d fits better than the published 94 d. |
| BT-32 | black hole | moderate | Hot, blue, faint star (possibly a stripped or subdwarf star), 1821-d orbit at significance 35; mass function 13, so companion 14+ Msun and dark whatever the star is; period is about the data span. |
| BT-33 | neutron star | moderate | Sun-like star (1.0 Msun), 938-d orbit at significance 144; dark companion 1.35-1.6 Msun. |
| BT-34 | bad orbit | low | 113-d orbit giving a 5-7 Msun companion, but a 617-d period fits nearly as well (dchi2 7) and one half picks it; would be a black-hole lead if the 113 d holds. |
| BT-35 | bad orbit | high | Published significance 5.2; dchi2 only 10 over a drift model and halves disagree. |
| BT-36 | black hole | high | Slightly evolved K/G star (~1.2-1.5 Msun), 1402-d orbit at significance 90; mass function 7.9, companion ~9-13 Msun and dark; halves agree. |
| BT-37 | bad orbit | moderate | Very cool, very red giant (BP-RP 3.9), 157-d orbit; halves disagree (6.8 d, 169 d) and the fit is poor; such stars shimmer in position and can fake orbits. |
| BT-38 | ordinary binary | low | Very red giant, 1504-d orbit (1624 d fits better), mass function 1.4: fits a ~5 Msun dust-dimmed giant with a normal companion. |
| BT-39 | neutron star | moderate | F/G star (1.2 Msun), 657-d orbit at significance 75; dark companion 1.5-1.8 Msun. |
| BT-40 | black hole | low | Orbit is solid (173 d, halves agree, significance 70) and the mass function is 8.6, but the star sits where white dwarfs do (faint and blue), which would be a very strange partner; a mix-up with a neighbour is possible. |
| BT-41 | black hole | low | Sun-like star, 91-d orbit, mass function 2.9, companion ~3.8-5 Msun and dark; but one half gives a wobble twice as big and a 1810-d alternative is only dchi2 12 worse. |
| BT-42 | black hole | high | Sun-like star (1.0 Msun), 928-d orbit with e=0.90 at significance 22; mass function 8.2, companion ~9-11 Msun and dark. |
| BT-43 | black hole | high | Sun-like star (1.1 Msun), near-circular 1889-d orbit, the strongest signal in the set (significance 105); mass function 19, companion ~20 Msun and dark; period is about equal to the data span. |
| BT-44 | ordinary binary | low | Giant, 1046-d orbit, mass function 0.93: a ~3.5-4 Msun giant with a normal companion is slightly brighter than seen; a dark ~2 Msun companion is the alternative. |
| BT-45 | black hole | moderate | Orange dwarf (0.85 Msun), 2145-d orbit with e=0.87; mass function 8, companion ~8-12 Msun and dark; period is longer than the 1884-d span, so the size is less certain. |
| BT-46 | black hole | high | Orange dwarf (0.9 Msun), circular 620-d orbit at significance 58; mass function 7.5, companion ~8-10 Msun and dark; halves agree. |
| BT-47 | neutron star | low | G/K dwarf (0.8 Msun), 936-d orbit at significance 198 but the fit is poor (scatter 3.3x errors); dark companion 1.2-1.5 Msun, could be a heavy white dwarf. |
| BT-48 | bad orbit | high | Published significance 1.1; period 3900 d is more than twice the data span. |
| BT-49 | black hole | moderate | Faint subgiant/K star, 1146-d orbit at significance 32; mass function 6.6, companion ~6-14 Msun and dark (range wide because the star's mass is uncertain). |
| BT-50 | ordinary binary | low | Very red giant, 918-d orbit, mass function 1.35: fits a ~5 Msun dust-dimmed giant with a normal companion. |
| BT-51 | bad orbit | high | 26-d orbit with e=0.89, published significance 5.6; dchi2 only 8 over a drift model, poor fit, halves disagree. |
| BT-52 | bad orbit | moderate | 32-d orbit: a 47.5-d period is only dchi2 14 worse, one half finds 16 d with a 6x different wobble size, and the fit is poor. |
| BT-53 | neutron star | high | Sun-like star (0.9 Msun) 244 pc away, 890-d orbit at significance 250 (best in the set); dark companion 1.33-1.53 Msun, above typical white dwarfs. |
| BT-54 | black hole | low | Very red luminous giant, 1654-d orbit, mass function 2.4: needs an 8+ Msun giant for a normal companion; otherwise a dark 4-7 Msun companion. Cool giants can fake orbits. |
| BT-55 | black hole | high | Slightly evolved F/G star (~1.5 Msun), circular 21.6-d orbit, halves agree; mass function 7.1, companion ~8-12 Msun and dark. |
| BT-56 | bad orbit | low | Giant with e=0.84 and a period (2438 d) longer than the 1898-d span; halves disagree on period and size, so the elements are not pinned down. |
| BT-57 | bad orbit | moderate | 89-d orbit: the whole data set prefers a 1344-d period (dchi2 6 better), one half picks it, and the fit is poor (scatter 3.7x errors). |
| BT-58 | ordinary binary | low | Red giant, 1961-d orbit (about the span), mass function 1.1: fits a ~4 Msun giant with a normal companion. |
| BT-59 | bad orbit | moderate | Bright giant, period (2037-2611 d) longer than the 1860-d span, refit differs from the published 2150 d, and halves disagree wildly. |
| BT-60 | ordinary binary | low | Very red giant, orbit 1704-1835 d (refit vs published), mass function 1.0: fits a ~3-4 Msun dust-dimmed giant with a normal companion. |

## Numbers behind each judgement

MG = absolute G (no dust correction). Star: MS = main sequence by colour/brightness, giant = brighter than main sequence by over 1.5 mag. a0 = photocentre semi-major axis (mas) from my refit, with its signal-to-noise. f = mass function (median of 4000 draws). dchi2 vs drift = how much better the orbit fits than a 7-term acceleration model; dchi2 vs alt = how much worse the best different period is (both after scaling errors to a good fit). Halves = period found by each half refit from scratch.

| Code | G | BP-RP | MG | Star | P pub (d) | P refit (d) | e | a0 (mas) | a0 S/N | plx (mas) | f | dchi2 vs drift | alt P (d) | dchi2 vs alt | halves P (d) | pub signif. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BT-01 | 11.72 | 1.03 | 4.04 | giant | 36.8 | 36.8 | 0.44 | 0.798 | 14 | 2.910 | 2.02 | 136 | 121 | 1.9 | 36, 38 | 6.5 |
| BT-02 | 14.68 | 2.44 | 1.43 | giant | 1673.3 | 1710.9 | 0.29 | 0.648 | 34 | 0.224 | 1.19 | 947 | 49 | 622.8 | 1841, 1581 | 21.1 |
| BT-03 | 14.03 | 0.87 | 4.30 | MS | 635.0 | 635.2 | 0.36 | 1.373 | 113 | 1.134 | 0.58 | 18599 | 112 | 2383.9 | 635, 636 | 91.0 |
| BT-04 | 17.08 | 1.66 | 6.13 | giant | 1174.5 | 1172.1 | 0.76 | 3.303 | 43 | 0.647 | 11.86 | 2976 | 19 | 1156.7 | 1145, 1167 | 7.2 |
| BT-05 | 6.76 | 0.89 | -3.12 | giant | 550.2 | 549.5 | 0.36 | 1.414 | 86 | 1.055 | 1.15 | 7358 | 15 | 3607.6 | 550, 549 | 62.5 |
| BT-06 | 9.41 | 1.79 | -2.34 | giant | 1232.8 | 1226.5 | 0.19 | 1.001 | 94 | 0.447 | 1.01 | 8802 | 49 | 2941.7 | 1236, 1216 | 101.6 |
| BT-07 | 13.45 | 1.85 | 1.87 | giant | 83.6 | 83.7 | 0.03 | 0.378 | 36 | 0.482 | 9.56 | 2778 | 735 | 820.8 | 84, 84 | 31.6 |
| BT-08 | 12.85 | 1.32 | 3.47 | giant | 17.2 | 17.2 | 0.30 | 0.297 | 14 | 1.328 | 5.34 | 12 | 2683 | 7.6 | 17, 6 | 12.0 |
| BT-09 | 13.80 | 0.77 | 2.53 | giant | 90.1 | 90.2 | 0.18 | 0.370 | 16 | 0.559 | 4.89 | 213 | 1516 | 14.8 | 91, 90 | 12.2 |
| BT-10 | 7.94 | 1.63 | -2.96 | giant | 172.0 | 172.0 | 0.12 | 0.577 | 28 | 0.661 | 2.94 | 1012 | 64 | 271.9 | 172, 5 | 27.0 |
| BT-11 | 14.29 | 0.92 | 2.79 | giant | 1237.0 | 1236.3 | 0.21 | 2.365 | 99 | 0.502 | 8.72 | 17566 | 10 | 4804.7 | 57, 90 | 100.7 |
| BT-12 | 11.74 | 2.75 | -0.55 | giant | 1373.5 | 1379.0 | 0.13 | 0.983 | 99 | 0.349 | 1.64 | 3456 | 6 | 4222.3 | 1361, 1397 | 107.0 |
| BT-13 | 14.67 | 1.01 | 4.63 | MS | 104.2 | 104.2 | 0.73 | 1.012 | 43 | 0.980 | 13.39 | 2064 | 50 | 440.9 | 105, 104 | 16.6 |
| BT-14 | 13.66 | 1.30 | 0.09 | giant | 1659.0 | 1643.1 | 0.28 | 0.581 | 57 | 0.193 | 1.43 | 1534 | 17 | 1372.8 | 1491, 1521 | 30.9 |
| BT-15 | 13.38 | 0.75 | 3.59 | MS | 655.4 | 655.7 | 0.71 | 1.359 | 119 | 1.103 | 0.58 | 21367 | 44 | 6085.9 | 656, 656 | 70.3 |
| BT-16 | 12.16 | 3.20 | -0.97 | giant | 1701.0 | 1690.5 | 0.27 | 0.913 | 62 | 0.236 | 2.58 | 4189 | 45 | 1661.2 | 1680, 1719 | 32.3 |
| BT-17 | 13.11 | 1.08 | 5.10 | MS | 1034.6 | 1033.2 | 0.74 | 3.768 | 95 | 2.502 | 0.42 | 11150 | 31 | 3831.1 | 1033, 1037 | 67.4 |
| BT-18 | 14.62 | 1.04 | 4.60 | MS | 497.6 | 497.2 | 0.17 | 0.995 | 64 | 0.991 | 0.52 | 5749 | 43 | 834.2 | 497, 496 | 60.2 |
| BT-19 | 14.37 | 0.97 | 4.96 | MS | 46.8 | 46.8 | 0.80 | 0.508 | 7 | 1.313 | 3.59 | 41 | 96 | 0.6 | 5, 7 | 5.1 |
| BT-20 | 13.04 | 0.81 | 4.06 | MS | 719.0 | 719.3 | 0.39 | 2.072 | 141 | 1.601 | 0.56 | 50738 | 50 | 15884.0 | 717, 721 | 137.1 |
| BT-21 | 16.60 | 2.37 | 10.68 | MS | 124.9 | 125.1 | 0.98 | 1.335 | 3 | 6.557 | 0.29 | 22 | 6 | 0.0 | 14, 13 | 7.0 |
| BT-22 | 13.62 | 1.26 | 4.34 | giant | 25.2 | 25.2 | 0.60 | 0.328 | 12 | 1.396 | 2.76 | 16 | 2198 | 3.3 | 8, 5 | 8.4 |
| BT-23 | 16.64 | 2.30 | 8.84 | MS | 30.6 | 30.6 | 0.62 | 0.992 | 18 | 2.754 | 6.70 | 299 | 1153 | 0.0 | 31, 61 | 12.3 |
| BT-24 | 14.53 | 1.34 | 6.30 | MS | 39.7 | 39.7 | 0.61 | 0.716 | 12 | 2.267 | 2.81 | 331 | 260 | 0.0 | 262, 260 | 7.6 |
| BT-25 | 13.32 | 2.80 | 1.35 | giant | 49.2 | 49.2 | 0.30 | 0.110 | 12 | 0.404 | 1.16 | 176 | 33 | 31.9 | 49, 49 | 9.9 |
| BT-26 | 13.01 | 1.56 | -1.04 | giant | 1842.9 | 1849.2 | 0.23 | 0.541 | 71 | 0.155 | 1.86 | 3990 | 92 | 3202.9 | 2173, 1939 | 37.5 |
| BT-27 | 14.04 | 1.33 | 6.21 | MS | 42.0 | 41.9 | 0.44 | 1.280 | 22 | 2.716 | 7.69 | 12 | drift | 0.0 | 2222, 19 | 15.3 |
| BT-28 | 11.07 | 0.27 | 1.22 | MS | 19.3 | 19.4 | 0.50 | 0.154 | 9 | 1.073 | 1.13 | 88 | 70 | 0.0 | 8, 10 | 8.7 |
| BT-29 | 12.18 | 2.44 | -0.47 | giant | 1389.0 | 1369.6 | 0.45 | 0.734 | 43 | 0.295 | 1.14 | 2745 | 18 | 824.3 | 13, 1503 | 37.5 |
| BT-30 | 17.13 | 1.78 | 7.19 | MS | 2024.0 | 6162.6 | 0.98 | 276.777 | 11 | 1.028 | 57092.65 | 125 | 57 | 35.3 | 12195, 1183 | 1.1 |
| BT-31 | 12.47 | 1.42 | -0.93 | giant | 93.9 | 93.9 | 0.34 | 0.149 | 5 | 0.209 | 5.54 | 3 | 99 | 0.0 | 98, 100 | 5.0 |
| BT-32 | 16.44 | 0.17 | 4.36 | MS | 1820.1 | 1821.1 | 0.16 | 2.583 | 76 | 0.383 | 13.39 | 2279 | 46 | 2824.6 | 1837, 1793 | 35.5 |
| BT-33 | 13.36 | 0.73 | 4.94 | MS | 939.4 | 938.0 | 0.56 | 3.129 | 179 | 2.073 | 0.53 | 39818 | 39 | 12421.9 | 939, 938 | 144.5 |
| BT-34 | 16.18 | 1.08 | 5.73 | MS | 113.3 | 113.4 | 0.39 | 0.595 | 16 | 0.812 | 4.36 | 392 | 616 | 7.3 | 605, 113 | 10.7 |
| BT-35 | 15.46 | 1.12 | 5.65 | MS | 47.6 | 47.5 | 0.55 | 0.541 | 9 | 1.094 | 7.18 | 10 | drift | 5.0 | 48, drift | 5.2 |
| BT-36 | 15.57 | 1.18 | 4.56 | giant | 1396.8 | 1402.3 | 0.33 | 3.053 | 148 | 0.628 | 7.87 | 18377 | 5 | 9332.5 | 1407, 1389 | 90.5 |
| BT-37 | 9.57 | 3.87 | -1.36 | giant | 157.1 | 156.8 | 0.34 | 0.567 | 20 | 0.651 | 3.11 | 643 | 20 | 86.7 | 7, 169 | 8.5 |
| BT-38 | 12.56 | 2.95 | 0.34 | giant | 1549.4 | 1504.4 | 0.22 | 1.025 | 99 | 0.359 | 1.39 | 9264 | 1624 | 103.3 | 1618, 1492 | 76.6 |
| BT-39 | 13.54 | 0.73 | 3.75 | MS | 657.9 | 657.3 | 0.68 | 1.363 | 94 | 1.102 | 0.58 | 13399 | 84 | 2773.6 | 657, 657 | 75.0 |
| BT-40 | 18.30 | 0.32 | 11.78 | MS | 172.8 | 173.0 | 0.06 | 6.433 | 45 | 4.961 | 8.61 | 3214 | 38 | 1559.0 | 173, 173 | 70.0 |
| BT-41 | 14.72 | 1.05 | 4.65 | MS | 91.0 | 91.1 | 0.20 | 0.545 | 21 | 0.968 | 2.89 | 175 | 1810 | 12.4 | 91, 93 | 15.1 |
| BT-42 | 14.34 | 1.12 | 4.70 | MS | 925.5 | 927.6 | 0.90 | 4.343 | 108 | 1.183 | 8.18 | 10151 | 10 | 2848.5 | 53, 935 | 21.6 |
| BT-43 | 14.55 | 0.88 | 4.17 | MS | 1901.8 | 1889.4 | 0.06 | 6.663 | 340 | 0.838 | 19.28 | 75283 | 101 | 48082.2 | 1870, 1906 | 105.2 |
| BT-44 | 11.58 | 1.42 | -0.27 | giant | 1047.7 | 1045.5 | 0.35 | 0.827 | 75 | 0.427 | 0.93 | 9333 | 12 | 2262.4 | 19, 1049 | 69.5 |
| BT-45 | 16.74 | 1.14 | 5.88 | MS | 2143.8 | 2145.4 | 0.87 | 4.443 | 65 | 0.673 | 8.00 | 2697 | 32 | 2302.8 | 2197, 2133 | 16.4 |
| BT-46 | 16.19 | 1.16 | 5.59 | MS | 622.0 | 620.2 | 0.01 | 2.085 | 61 | 0.759 | 7.49 | 4491 | 83 | 503.5 | 620, 617 | 58.1 |
| BT-47 | 14.00 | 0.93 | 6.09 | MS | 937.1 | 935.7 | 0.66 | 4.023 | 95 | 2.618 | 0.52 | 12914 | 51 | 3734.1 | 935, 954 | 197.5 |
| BT-48 | 13.31 | 1.76 | 1.21 | giant | 4051.4 | 3916.0 | 0.47 | 2.411 | 19 | 0.380 | 2.45 | 314 | 100 | 1297.7 | drift, 2423 | 1.1 |
| BT-49 | 16.32 | 1.36 | 4.35 | giant | 1147.4 | 1145.5 | 0.20 | 1.555 | 43 | 0.404 | 6.58 | 1852 | 16 | 388.7 | 1295, 1072 | 32.2 |
| BT-50 | 12.57 | 2.65 | 0.12 | giant | 919.7 | 918.2 | 0.20 | 0.663 | 57 | 0.323 | 1.35 | 6879 | 24 | 1940.1 | 906, 918 | 53.1 |
| BT-51 | 11.35 | 0.72 | 3.49 | MS | 26.4 | 26.4 | 0.89 | 0.890 | 8 | 2.675 | 6.85 | 8 | 1995 | 5.5 | 34, 10 | 5.6 |
| BT-52 | 14.17 | 1.14 | 5.76 | MS | 32.0 | 32.0 | 0.33 | 0.677 | 18 | 2.075 | 4.65 | 52 | 48 | 14.3 | 32, 16 | 12.6 |
| BT-53 | 12.21 | 0.86 | 5.27 | MS | 889.8 | 890.0 | 0.59 | 5.992 | 664 | 4.095 | 0.53 | 373501 | 49 | 283775.9 | 890, 890 | 250.3 |
| BT-54 | 12.83 | 3.03 | -1.19 | giant | 1666.1 | 1653.6 | 0.54 | 0.565 | 53 | 0.157 | 2.44 | 2635 | 25 | 1955.6 | 1571, 1746 | 46.2 |
| BT-55 | 12.57 | 0.94 | 3.02 | giant | 21.6 | 21.6 | 0.00 | 0.359 | 38 | 1.232 | 7.13 | 1931 | 19 | 617.6 | 22, 22 | 34.1 |
| BT-56 | 12.82 | 2.04 | -2.03 | giant | 2328.4 | 2437.9 | 0.84 | 0.388 | 31 | 0.107 | 1.10 | 907 | 48 | 672.1 | 2980, 2412 | 26.4 |
| BT-57 | 13.71 | 0.97 | 4.28 | MS | 89.4 | 89.4 | 0.14 | 0.750 | 22 | 1.295 | 3.28 | 359 | 1344 | 0.0 | 89, 1366 | 22.1 |
| BT-58 | 14.17 | 2.41 | -0.14 | giant | 2004.2 | 1960.7 | 0.51 | 0.461 | 31 | 0.137 | 1.11 | 244 | 46 | 507.2 | 1853, 2140 | 12.8 |
| BT-59 | 11.56 | 1.36 | -2.91 | giant | 2150.0 | 2036.9 | 0.23 | 0.473 | 40 | 0.128 | 1.37 | 38 | 2611 | 1.6 | 2689, 10410 | 13.8 |
| BT-60 | 13.78 | 3.08 | 1.55 | giant | 1835.1 | 1703.8 | 0.36 | 1.012 | 46 | 0.358 | 1.00 | 661 | 33 | 720.6 | 2370, 1589 | 29.0 |

## Reproduce

```
cd stage1_code
python3 analyse.py BT-01 ... BT-60   # refit (about 17 s per orbit)
python3 robust.py BT-01 ... BT-60    # period search + half-data refits (about 23 s per orbit)
python3 judge.py && python3 judge2.py   # tables; decisions.py holds the hand-written calls
```
The input folder path is set at the top of `fit.py`. SHA-256 of this file is in `STAGE1.md.sha256`.
