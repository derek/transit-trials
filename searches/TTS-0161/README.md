# TTS-0161: Do the companions on Gaia DR4's own radial-velocity planet list pass in front of their stars? (Gaia B15)

**Result: no new dips. We searched TESS for the 41 stars on Gaia's own speed-only (radial-velocity) planet-candidate
list that have an orbit under 40 days and a TESS star match. The search found the 4 already-known transiting
companions again at Gaia's period (WASP-18, KELT-1, HIP 65 A, TOI-5882). It found no dip on any of the other 33
stars with a TESS light curve.** Three stars show a smooth brightness wave in step with Gaia's orbit, but no dip.
No planet candidate came out of this run.

## The idea in plain words
Gaia measures how fast bright stars move toward and away from us. In its fourth data release (DR4, 2 December 2026)
the Gaia team listed 61 stars whose speed swings back and forth on a regular cycle, as if an unseen companion were
pulling on them, and marked them as possible planets (ids Gaia-RVOI-NNNNN, in the table
`Performance_verification/GaiaExoplanetCandidates`). Most of their orbits are short: 1 to 35 days. If such a
companion also passes in front of its star, TESS sees the star dim a little at exactly Gaia's period. A dip gives
the companion's size, and Gaia's speed swing gives a lower limit on its mass. Together the two tell what kind of
object it is.

From the size of the speed swing, Gaia's companions here weigh at least 10 to 35 Jupiter masses for most stars,
using the TIC star mass (`data/stars.csv`, column `msini_MJ`). That is the brown-dwarf range: objects between giant
planets and the smallest stars. Only the already-known planets tau Boo, HD 73256, HIP 65 A and HD 195019 are
lighter. Brown dwarfs are about the size of Jupiter, so a transit would be easy for TESS to see.

## Sample (scripts/s01_orbits.py, s02_sample_tic.py, s02b_tic.py)
- Gaia's list: 61 Gaia-RVOI rows (project copy `discovery-gaia-dr4/data/GaiaExoplanetCandidates.parquet`, read from
  ESA's bulk files on 2 Dec 2026). 12 are known systems (WASP-18, KELT-1, tau Boo, ...).
- Their DR4 orbits from `nss_two_body_orbit` (ESA bulk Parquet, read 3 Dec 2026 00:52 UTC): 54 stars have a DR4
  speed-only (SB1) or combined (AstroSpectroSB1) orbit. **7 do not** (6 were on the list from DR3 only; 3 of those
  have new DR4 ids, and none has a DR4 orbit row). Their DR3 periods were not read because Gaia's DR3 query
  service and VizieR did not answer: **unmeasured**.
- Orbit under 40 days: 45 stars. The 9 longer ones (71-1,612 d) were not searched, since the chance of a transit
  is well under 1%.
- TESS Input Catalog star by Gaia id (MAST): 41 of 45. 4 (RVOI-00032, -00034, -00040, HD 195019) have no TIC star
  with that Gaia id: **unmeasured**. MAST's position search was failing during the run.
- 1 star (TIC 219976622, RVOI-00038) has no TESS light curve: **unmeasured**. **40 stars searched.**

## Method (scripts/s03_srch.py, s05_analyse.py, s08_inject.py; toolkit DIPLO 0.4.0, unchanged)
1. **Search:** the toolkit's periodic search (`transit.periodic.search`) on each star's TESS light curves
   (SPOC 2-minute and TESS-SPOC full-frame, through the shared cache). It ran the right way up and upside down with
   identical settings, over periods of 0.5-80 days, masking peaks above the frozen `periodic_gates_v8` search
   cutoffs (semi 12.0, coherent 14.86).
2. **Match rule (the same for real and upside-down runs):** a peak above the frozen cutoff whose period is Gaia's
   period, half of it or double it, within 1% or 3 times Gaia's period error, whichever is larger.
3. **Chance rate:** the same rule applied to 20 made-up "decoy" periods per star (0.9-40 d, seeded, away from simple
   ratios of Gaia's period). Real light curves: 9 of 800 decoys (1.1%, 95% range 0.6-2.1%). Upside down: 4 of 800
   (0.5%, 0.2-1.3%). So fewer than 1 of 40 stars would match by chance.
4. **Planted fakes:** one Jupiter-sized limb-darkened transit per star at Gaia's period (`transit.inject.transit`,
   random phase, impact parameter 0-0.7, TIC radius and mass), searched the same way. **Found 34 of 40** (85%, 95%
   range 71-93%). The 6 missed were 4 of the longer orbits (16.7-35.5 d, few transits in TESS), the very bright
   tau Boo (T = 4.0) and one shallow fake (TIC 12833787, 1,150 ppm on a 3 Rsun star).
5. **Catalogue checks** (scripts/s04_cat.py) on all 40: TESS eclipsing-binary catalogue (Prsa+2022), TOI/CTOI/SPOC
   TCE lists (`known.for_star`; list dates in `data/catalogue_fetched.json`) and VSX within 2'. For the three
   "wave" stars we also checked NASA's TESS-SPOC full-frame detection reports at MAST (`known.ffi_check`, fetched
   3 Dec 2026 01:04 UTC). None has a report.

## What we found (`data/stars.csv`, `data/matches.csv`, `numbers.json`)
| Class | Stars |
| --- | --- |
| Known transiting companion, found again at Gaia's period (WASP-18 0.9413 d, HIP 65 A 0.9811 d, KELT-1 1.2177 d, TOI-5882 7.1486 d) | 4 |
| Known system, no dip (tau Boo and HD 73256 do not transit; Kepler-1541 at T = 13.2) | 3 |
| Smooth brightness wave in step with Gaia's orbit, no dip | 3 |
| No dip at Gaia's period | 30 |
| Not measured (no DR4 orbit, no TIC match, no TESS light curve) | 7 + 4 + 1 |

Real stars matching: 7 of 40 (18%, 95% range 9-32%). Upside down: 4 of 40 (10%, 4-23%). The upside-down matches
are KELT-1, whose companion makes the star's brightness rise and fall over each orbit as well as dip, plus the
three wave stars. A smooth wave looks the same either way up, which is why it shows up in both runs.

**The three waves** (`data/folds.png`, light curve folded at Gaia's period):
- **TIC 28123069 (Gaia-RVOI-00020, P 2.1586 d, minimum mass about 23 Jupiter masses):** a 2-hump wave of about
  ±200 ppm. Its two low points fall at phases 0.05 and -0.4 of the fold. Gaia's own orbit predicts the two line-up
  times (companion in front of or behind the star) at phases 0.05 and -0.48, with a timing uncertainty of about
  0.17 of an orbit, carried from Gaia's 2015-2017 data to TESS. This is the pattern a star makes when a heavy,
  close companion stretches it slightly into an egg shape, so it fits Gaia's companion. It is not a transit, and not
  a candidate.
- **TIC 193712550 (RVOI-00017) and TIC 235679023 (RVOI-00024):** weak waves at half Gaia's period, as strong or
  stronger upside down. They could be the same stretching effect or starspots; the low points do not line up
  clearly with Gaia's predicted times. Not dips.

**A puzzle worth noting (hunch, not a finding):** for the 33 stars that were not already known systems, the
chance that a companion on Gaia's orbit passes in front of its star adds up to about 4.6 transits. Weighting each
star by whether a planted fake was found there gives about 4.1 expected, or 3.2 if star sizes above 1.5 Suns are
capped. We found 0 (under 3/33, 95% range 0-10%). With 4.1 expected, finding none happens by chance about 2% of
the time; with 3.2 expected, about 4%. Possible readings: some of Gaia's short speed-only orbits may not be real
companions (the speed swings here are 1-4 km/s, close to Gaia's precision for stars this faint), or the TIC star
sizes are too large. It is one sample of 33 stars, so we call it a hunch.

## Novelty
These stars come from the Gaia team's own published list, so any companion here is theirs. A TESS dip would only
have added the companion's size. No dip was found, so there is nothing new to claim. The 4 recovered transiting
companions are known planets or brown dwarfs.

## Suggested test improvements
none

## Not done / for later
- The 7 Gaia-RVOI stars without a DR4 orbit row: fetch their DR3 SB1 periods (gaiadr3.nss_two_body_orbit, or
  VizieR I/357) and search them the same way.
- The 4 stars with no TIC match by Gaia id: match by position when MAST's cone search answers.
- The wider "low minimum-mass `nss_two_body_orbit` SB1 pairs" part of ledger line B15 was not started; it is queued
  as a new ledger line.

## Files
- `scripts/` ran in a work folder in this order: s01 (DR4 orbits via `bulk_dr4.py`, a copy of
  `discovery-gaia-dr4/dayone/bulk_dr4.py`), s02/s02b (sample and TIC; s02's MAST cone step failed and s02b replaced
  it), s03 search, s04 catalogues, s05 match rule, s06 folds, s08 fakes, s09 classes, s10 verdict rows. The
  light curves come from the cache (`lccache`); nothing large is committed.
- Verdict rows: sample `gaia-dr4-rv-planet-candidates` (real and upside-down, one `search.screened` row per star and
  an info verdict).
- Model and toolkit: `provenance.json` (claude-opus-5-5, DIPLO 0.4.0).
