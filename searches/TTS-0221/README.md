# TTS-0221: follow-up of curiosity C-0008, the unlisted eclipsing pair TIC 244352837

**Result: already known, and the rhythm is steady.** TIC 244352837 (Gaia DR3 1834764536559315712, G 11.2), the star that
dims 6.5% every 4.205 days, is already in Gaia DR3's catalogue of stars with an unseen partner: Gaia measured the star's
speed swinging back and forth by 57 km/s on a **4.20518-day** orbit (a "spectroscopic binary"), the same period as the
TESS eclipses. So its eclipses are on no variable-star list we read, but the pair itself is already listed, and the
curiosity is closed as *already known*. Its eclipses keep to one fixed schedule: 23 eclipses from 2019 to 2022 sit on a
straight-line timetable to within 0.4 minutes, and 4 more from 2024 land 0.3 minutes from where that timetable puts
them. No sign of a third body or a period change at the level this test can see (about 2-5 minutes). The planet verdict
from TTS-0196 (ruled out) does not change.

## The question
Curiosity C-0008 (`site/content/curiosities.yaml`) came from TTS-0196, a TESS check of Gaia DR4's list of possible
transiting planets (Gaia-TROI-00907). TTS-0196 saw 5.3% dips every 4.2054 days with unequal odd and even dips, so a pair of
stars, and found it in none of VSX, the TESS eclipsing-binary list (Prsa+2022), TESS Ten Thousand or SuperWASP. The
question: **is the pair on a list TTS-0196 did not read (Gaia DR3 eclipsing binaries, ASAS-SN, ZTF), and does its period
hold steady across the TESS sectors?**

Rule written before looking at the timing: the rhythm counts as **not steady** only if a period-change (curvature) term
in the eclipse times is beyond 3 sigma, or the sector-shuffle control below gives p < 0.01. Otherwise it is steady within
the errors.

## What was done (`scripts/`, `data/`)
DIPLO 0.11.0 (the pinned version) for data loading only; no DIPLO test or cutoff was used or changed. Light curves through
`tools/hunt_kit.py` and the shared cache: TESS-SPOC sectors 14 (2019, 30-minute exposures), 41 (2021), 54 and 55 (2022,
10-minute); sector 81 (2024) has no TESS-SPOC curve for this star, so the QLP curve (200-second) was used as a check.
1. `s01_catalogues.py` (copied from TTS-0217's catalogue script) and `s02_nss_and_controls.py`, 7 Dec 2026 about 01:40 UTC.
   VizieR's Harvard copy and SIMBAD's Harvard copy both answered, so the Strasbourg copies were not needed:
   - **Gaia DR3 non-single-star orbits (VizieR I/357, table tbosb1): one match at 0.007 arcsec, an SB1 orbit with period
     4.20518 +- 0.00008 days, speed swing (K1) 57.09 +- 0.38 km/s, eccentricity 0.035 +- 0.006, from 42 speed
     measurements.** SIMBAD lists the star as TYC 2145-1191-1, type SB* (spectroscopic binary), citing the Gaia DR3
     multiplicity paper (2023A&A...674A..34G).
   - No row at the star in VSX (30 arcsec), Gaia DR3 variability classes, eclipsing binaries, compact companions or
     variability summary (10 arcsec), ASAS-SN variables (II/366), ZTF periodic variables (Chen+2020) or ASAS-SN II
     (60 arcsec). ATLAS variables (Heinze+2018) has one row 24 arcsec away (period 0.249 d): a different star.
   - Positive controls (30-arcminute cones, `data/nss_and_controls.json`): VSX, Gaia DR3 eclipsing binaries and classes,
     ASAS-SN, ZTF and Gaia DR3 orbits all return rows, so their empty answers at the star are real. The Prsa+2022 TESS list
     and ASAS-SN II return no rows even at 30 arcmin, so a cone cannot test them; TTS-0196 already checked Prsa+2022 by TIC
     number (empty). The pre-filter (`tools/prefilter.py`, `data/prefilter.csv`) finds it only on Gaia DR4's transit-candidate
     list, at 4.2054 d, which is where TTS-0196 took it from.
2. `s08_companion_mass.py`: with the orbit seen edge-on (it eclipses) and the main star at 1.285 Sun masses (TIC), Gaia's
   orbit puts the unseen partner at **about 0.68 Sun masses** (0.66-0.70 for a main star 1.22-1.36): a smaller, cooler star,
   which fits a deep main eclipse and only a faint second one (TTS-0196 measured 1,434 +- 561 ppm at half phase).
3. `s03_timing.py`: a shape for the eclipse was built by folding all the sectors together, and fitted to each eclipse on its
   own for its exact time. **23 eclipses** (5, 6, 5 and 7 in sectors 14, 41, 54, 55) over 1,140 days fit one straight-line
   timetable: period **4.2052506 +- 0.0000006 days**, scatter 0.38 minutes against a typical timing error of 0.29 minutes
   (chi-squared 33.5 for 21 degrees of freedom; errors were scaled up by that ratio). A period-change term is **0.4 sigma**
   (rule: 3). Each sector's average offset is within 0.2 minutes of the line. The TESS period agrees with Gaia's
   speed-measured one to **0.9 sigma**.
4. **Control:** the sector labels were shuffled among the 23 eclipses 2,000 times; a spread between sector averages as large as
   the real one (0.36 minutes) came up in **32%** of shuffles (p = 0.32; rule: 0.01). So the small sector-to-sector
   differences are what chance gives.
5. `s04_sensitivity.py`, planted shifts: moving one sector's eclipses (each of the 4 in turn) late by a set amount, as a
   third star's pull would, the same test catches a **5-minute** shift 4 of 4 times, **2 minutes** 3 of 4, **1 minute** 2 of
   4 and **0.5 minutes** 1 of 4 (`data/sensitivity.json`). A sector-to-sector timing change of a few minutes or more would
   have shown.
6. `s05_sector81_qlp.py`: the 4 sector-81 eclipses in the QLP curve (a different pipeline) land **-0.27 +- 0.22 minutes**
   from where the 2019-2022 timetable predicts, against a prediction error of 0.35 minutes. Five years on, still on time.
7. Eclipse depth per sector (`data/timing.json`): 6.59%, 6.32%, 6.52% and 6.60% in sectors 14, 41, 54 and 55, with spread
   inside each sector of 0.05-0.09 points. Sector 41's slightly shallower eclipse was not followed up; TESS's correction for
   neighbours' light changes from sector to sector, which can move a depth by this much, but that was not measured here.
8. `s06_verdicts.py`: verdicts rows (run `2026-12-07_curiosity-C-0008_0d706c`): `novelty.known_object` fail (Gaia DR3 SB1 at
   the same period), `etv.amplitude_vs_null` information (steady timing, numbers above), and the verdict row.
9. `s07_figure.py`: `figures/eclipse_timing.png`, every eclipse's time minus the timetable, 2019-2024.

## Curiosity follow-up
- **C-0008: already known.** The pair is in Gaia DR3's spectroscopic-binary orbits (VizieR I/357/tbosb1) at 4.20518 days, the
  same period as the TESS eclipses (`data/nss_and_controls.json`, `data/timing.json`), and SIMBAD calls it a spectroscopic
  binary. That its eclipses are on no variable-star list we read (VSX, Gaia DR3 eclipsing binaries, ASAS-SN, ZTF, ATLAS, plus
  TTS-0196's Prsa, TESS Ten Thousand and SuperWASP) is a small gap in those lists, not an unknown pair. Nothing was sent to
  VSX or anyone outside the project.
- **The rhythm is steady**: 27 eclipses from 2019 to 2024 keep one 4.20525-day schedule to within about half a minute; a
  change of a few minutes would have been caught (`data/sensitivity.json`). No sign of a third star.
- Planet verdict unchanged: ruled out in TTS-0196 (a 6.5% eclipse with unequal odd and even dips, from a 0.68-Sun-mass star).

## Hunch
Hunch: none this run.

## Suggested test improvements
None. (Not a test weakness, but worth knowing for later hunts: Gaia DR3's spectroscopic-binary orbits, VizieR I/357, are not
among the lists `tools/prefilter.py` reads, and they settled this star in one query.)
