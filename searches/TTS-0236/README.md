# TTS-0236: curiosity C-0010, do Gaia's orbit and the eclipses of TIC 165428213 really disagree?

**Result: no, they agree. Gaia published two different orbits for this star, and its speed-based orbit (eccentricity 0.53, a clearly stretched orbit) matches the TESS eclipse timings; the astrometric orbit with eccentricity 0.17, which looked
like a clash, has an error bar (plus or minus 0.28) too wide to disagree with anything. Status: explained. Not a planet
candidate; the star is an eclipsing pair that Gaia DR4 already lists as a binary with an orbit at this period.**

Run 7 Dec 2026 (about 1:42 to 2:05 PM Pacific) on DIPLO 0.13.0, follow-up of curiosity C-0010 (noted by TTS-0216). Data:
TESS-SPOC light curve saved by TTS-0216 (shared project folder, `hourly-searches/outputs/TTS-0216/lc_165428213.npz`);
Gaia DR4 `nss_two_body_orbit` from **ESA's Gaia TAP** (the Heidelberg copy answered 503 that hour, so the ESA copy of the same
release was used).

## What TTS-0216 left open
TESS shows a deep eclipse (11.4% deep, about 13 hours long) and a shallow one (about 5 hours long) 0.318 of an orbit later.
Two eclipses that are not half an orbit apart, and of different lengths, mean a stretched (eccentric) orbit. The Gaia
astrometric orbit in our sample file gave eccentricity 0.17, a rounder orbit. Which one is right?

## What Gaia actually published
`data/nss_two_body_orbit_165428213.csv` has **two** rows for this star, same period (24.39 d):

| Gaia solution | eccentricity e | angle of closest approach (omega) |
|---|---|---|
| Spectroscopic (SB1, from radial speeds), significance 7.9 | 0.534 plus or minus 0.047 | 239.3 plus or minus 5.9 degrees |
| Astrometric (position wobble), significance 5.7 | 0.166 plus or minus 0.277 | 278.9 plus or minus 70.5 degrees |

TTS-0165 and TTS-0216 had only read the second row. Its error on e is larger than e itself.

## What the eclipses say
Fitted with a flat-bottomed trapezoid on the folded light curve, error bars from re-drawing whole orbits 300 times
(`scripts/s01_timing.py`, `data/eclipse_timing_165428213.json`): the shallow eclipse sits **0.3182 plus or minus 0.0003** of
an orbit after the deep one, and lasts 5.45 plus or minus 0.19 hours against 13.36 plus or minus 0.06 hours. On the
upside-down light curve the same fit finds no eclipse at either place (depth under 0.001%).

Turning that into an orbit (Kepler's equation exactly, edge-on, with a 10% extra allowance on the duration ratio because the
simple formula ignores how close to the star's centre the companion passes; `scripts/s03_eclipse_e.py`,
`data/eclipse_implied_orbit_165428213.json`): **e = 0.50 (0.46 to 0.53), omega = 238 degrees (234 to 241)**.

## Comparison (`scripts/s02_compare.py`, `data/gaia_vs_eclipses_165428213.json`)
| | distance of the eclipse-implied e from Gaia's, in Gaia's own error units | same for omega | share of Gaia's own error cloud that predicts the observed phase gap (within 0.01 of an orbit) |
|---|---|---|---|
| Spectroscopic (SB1) | 0.8 | 0.2 | 21% |
| Astrometric | 1.2 | 0.6 | 1.4% |

Both Gaia orbits agree with the eclipses within about one error bar; the spectroscopic one agrees closely and also predicts
the right order of the two eclipse lengths (predicted ratio 0.37, seen 0.41 plus or minus 0.014 plus the 10% allowance).
Control: if the eccentricity and angle were picked at random (e flat from 0 to 0.9, angle flat), 2.0% of the picks put the
second eclipse inside that same 0.01-orbit window, and 0.2% also matched the duration ratio within 0.1 (200,000 picks), so
the spectroscopic match is not chance. The astrometric solution's 1.4% is at the chance level: it is too uncertain to say
anything either way. Flipping Gaia's omega by 180 degrees (a convention check) predicts the mirror image (gap 0.69, ratio 2.7),
which the eclipses reject; the standard convention is the one that fits. That check uses the same eclipses, so it is not an
independent test.

## Curiosity follow-up
C-0010: **explained** (see the sections above; numbers from `data/gaia_vs_eclipses_165428213.json` and `data/eclipse_implied_orbit_165428213.json`). Already-known check: both Gaia DR4 orbits are listed at this period (`data/already_listed.csv`). Eclipse-pair lists, VSX, SIMBAD Harvard: not listed as eclipsing; unlisted as an eclipsing pair, listed as a Gaia binary.

## Verdict
**Explained** (C-0010): the apparent clash was an unconstrained astrometric eccentricity. Gaia's speed orbit and the eclipses
agree on a fairly stretched orbit (e about 0.5). The star is an eclipsing pair with a red-dwarf companion (TTS-0216) and Gaia
DR4 itself already lists a binary orbit at this period, so it is not a candidate and not an unlisted object; the Gaia SB1
solution is the earlier record.

## Checks
- Same-period binary orbit: Gaia DR4 `nss_two_body_orbit` (ESA TAP, answered; Heidelberg 503).
- Pre-filter (`tools/prefilter.py --skip-binaries`, `data/prefilter.csv`, `data/already_listed.csv`): both Gaia DR4 orbits are
  listed at the same period as the eclipses (Orbital 24.385 d, SB1 24.392 d), so the star counts as listed. Copies that
  answered: Heidelberg and ESA Gaia TAP, VizieR Harvard, SIMBAD Harvard. Eclipse lists, VSX and TOI lists: none list it
  (also TTS-0216).
- Not measured: whether the eclipse timings also match Gaia's
  predicted periastron time (needs Gaia's time reference, not read).

## Hunch
Hunch: none this run.

## Suggested test improvements
none
