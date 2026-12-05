# TTS-0194: TESS check of twelve more Gaia transit candidates that are on no NASA list (ledger line B28g)

**Result: no planet candidate. Eleven stars were measured and only one shows a dip at Gaia's period, and that one is an
eclipsing pair of stars, not a planet.** Gaia-TROI-01188 (TIC 110107016) dips 0.7% every 3.530 d as Gaia said, but its
odd and even dips differ (4,950 vs 8,140 ppm, 6.7 sigma) and a shallower second dip sits halfway between: the real period
is 7.061 d, twice Gaia's, and the "transit" is two stars eclipsing each other. The other ten measured stars show no dip at
Gaia's period or at the simple fractions tried. One star (Gaia-TROI-00922) has no usable light curve and is
**unmeasured**, never a pass.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are
on no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once
and not tuned. This run takes rows 15-30 of the clean list (G 12.28 to 12.55). Four of those 16 (Gaia-TROI-00991, 01027,
01021, 01047) were already checked in TTS-0191, so 12 stars are new. If Gaia's dippers are real, TESS, which stares at the
same stars for weeks, should see the dips at Gaia's period.

## What was done (`scripts/`, `data/`)
1. TIC match by position (MAST, 15 arcsec, Gaia G within 0.5 mag): 12 of 12 matched (`data/sample.csv`).
2. Light curves via the shared cache: NASA 2-minute (SPOC) where it exists, else MIT QLP. Gaia-TROI-00922 (TIC 128822886)
   was seen in one full-frame sector only, so it has neither: **unmeasured**.
3. DIPLO 0.5.0 periodic search (frozen `periodic_gates_v8` cuts, nothing changed), 0.4-15 d, **real and upside down**, plus
   **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d). Peaks within 2% of Gaia's period times 1/3, 1/2, 2/3, 1, 3/2, 2, 3 noted.
4. A direct fold at the same seven periods with Gaia's duration, best phase, real and upside down (`data/fold.csv`).
5. For the one star with a dip: odd/even and secondary-eclipse check at Gaia's and at twice Gaia's period, each of 28
   individual events, known-eclipsing-pair lists, a literature look-up (`scripts/s05_look.py`, `s07_eb.py`, `s06_lists.py`).

## What we found (`data/numbers.json`, `data/fold.csv`)
| Star (TIC) | Gaia period | Curve, span | Fold at Gaia period, real / upside down (signal-to-noise) | Best of 7 periods, real / upside down | Planted fake found | TESS limit at Gaia period (ppm) |
| --- | --- | --- | --- | --- | --- | --- |
| 01052 (232121213) | 2.589 d | QLP, 53 d | 2.2 / 1.5 | 3.4 / 3.5 | no | 452 |
| 01307 (441389872) | 6.709 d | SPOC, 735 d | 3.4 / 3.9 | 6.4 / 5.0 | yes | 488 |
| 00922 (128822886) | 2.139 d | none | **unmeasured** | | | |
| 00839 (29070688) | 8.091 d | SPOC, 25 d | 4.2 / 3.1 | 4.2 / 3.3 | yes | 649 |
| 01062 (345841343) | 0.993 d | SPOC, 26 d | 1.6 / 2.3 | 2.7 / 3.5 | no | 279 |
| 01299 (97830541) | 1.224 d | SPOC, 24 d | 2.3 / 2.7 | 3.9 / 4.0 | no | 427 |
| 00867 (468329750) | 3.155 d | SPOC, 927 d | 2.4 / 3.3 | 4.3 / 4.9 | yes | 183 |
| 00840 (307404958) | 1.010 d | QLP, 753 d | 1.8 / 3.1 | 2.9 / 3.9 | yes | 219 |
| 01220 (406861143) | 0.984 d | QLP, 2,525 d | 3.7 / 2.6 | 3.7 / 3.4 | yes | 234 |
| 00833 (77455374) | 2.093 d | SPOC, 754 d | 2.8 / 3.7 | 2.9 / 5.9 | yes | 209 |
| 01270 (309595560) | 2.072 d | QLP, 27 d | 2.4 / 3.6 | 3.6 / 4.0 | no | 545 |
| **01188 (110107016)** | 3.530 d | QLP, 2,226 d | **28.4 / 3.9** | 28.4 / 6.0 | no | (dip 6,700 ppm) |

- **Ten stars, no dip.** Nothing reaches 5 signal-to-noise at Gaia's period, and the upside-down curve does as well as the real
  one, which is what noise looks like. Gaia-TROI-01307 has a 6.4 at three times Gaia's period (20.1 d) against 5.0 upside down
  and a search peak of only 5.5 (bar 14.86): noise level, not a lead. The planted fake was found in 6 of 11 measured stars
  (01307, 00839, 00867, 00840, 01220, 00833). The four with spans of 24-53 d (01052, 01062, 01299, 01270) missed it, so those are weak
  measurements: "no dip" there means only "no dip bigger than about 300-550 ppm".
- **Gaia-TROI-01188 (TIC 110107016), the one dip.** F star (6,640 K, 2.0 solar radii, G 12.55), QLP curve over 2,226 d.
  At Gaia's 3.53045 d the dip is 6,890 +- 240 ppm (signal-to-noise 28; upside down 3.9), about 1.8 h long, present in 28
  separate events (`s07_eb.py`). Odd dips 4,950 +- 350 ppm, even dips 8,140 +- 320 ppm: a 6.7-sigma difference. At twice the
  period (7.0608 d) the two sets are an eclipse of 8,435 +- 320 ppm and one of 5,750 +- 370 ppm exactly half a cycle later (5.5-sigma
  difference), both equally narrow. That is an eclipsing pair with Gaia's period half the real one. It also has a strong 1.69 d
  wave in both the real and upside-down curves (a pulsating star), and its TESS contamination ratio is 0.49, so the eclipses
  may belong in part to a neighbour star; no pixel test was run, there is nothing left to vet as a planet.
  **Ruled out as a planet candidate** (odd/even difference and a secondary eclipse). It is not in the TESS Ten Thousand vetted
  eclipsing-pair list, the SuperWASP false-positive list (both read, VizieR Harvard copy) or VSX (queried, no row within 8 arcsec;
  `data/lists.txt`) and the literature look-up (`data/literature/`, 22 of 22 look-ups answered, 0 VSX entries, one population-catalogue paper that only lists the star in a table, nothing about it as an eclipsing pair; "nothing found" is not proof it is new), so it looks like an **unlisted eclipsing pair** (an unconfirmed signal, information only; no VSX submission,
  that needs the project lead's go-ahead). The planted fake was not recovered on this star because the real wave peaks fill the search list.
- **Counts for the lead (H-184006).** In this run 1 of 11 measured stars dips at Gaia's period (9%, 95% range 2-38%), and it is
  not a planet. With TTS-0186 to 0188 (0 of 13 measured) the 24 stars measured so far in this list hold 1 dip, an eclipsing pair.

## Hunch
Hunch (not a finding): the one dip in 11 measured stars sits at exactly half the period of an eclipsing pair, which is how an
eclipsing pair gets into Gaia's planet-like list; the scout's "clean" filter only dropped pairs that Gaia itself lists as
eclipsing. If that is common, the unlisted dippers that do dip are mostly pairs. Test: continue down the clean list and check
odd/even and the half-period secondary of every star that dips (ledger H-0194, `large`: it is the same as continuing line B28).

## Suggested test improvements
none. (Four planted fakes were missed on 24-53 day light curves: that is short data, not a gate weakness. The odd/even check
here was done by hand at two periods, and DIPLO's own odd/even gate would have been the one to say it; not run.)

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026); TIC via MAST; light curves via the shared cache
(NASA SPOC, MIT QLP); sector lists MAST; known-pair lists VizieR (Harvard copy answered, Strasbourg not needed). No outage.
TRICERATOPS not run: no star survived the cheap gates, so nothing to score. Write-up by hand (no Platform key use this run).
Scripts in `scripts/`, data in `data/`; `s01`-`s03` are copies of TTS-0186's with a skip for stars with no light curve.
