# TTS-0078: planets around A and F stars, northern continuous-viewing zone, slice 1 (clean negative)

**In plain words:** we searched the 48 brightest hot, fast-spinning stars (A and F types, 6,500-10,000 K) near the
north ecliptic pole, where TESS watched each star for about 39 sectors (roughly three years of data), for planets
crossing in front of them on orbits from half a day to 400 days. This kind of star had not had a repeating-dip
planet search in this project before. **No new candidate survived.** One very shallow signal passed every cheap
check (a 0.002% dip every 0.71 days on TIC 229762720) and was ruled out by the deeper tests. These stars pulsate,
and their wavy light is what most checks reject, real signals and planted fake planets alike, so the search
can only see fairly large planets here.

Run 29 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as one of the 3-hourly discovery searches
(ledger line "Planets around A and F stars (fast rotators) with the same gates"). Verdict rows: sample
`af-dwarfs-north-cvz` in the shared verdicts table (run ids in `provenance.json`).

## What was searched

| | |
|---|---|
| Sample | TIC stars within 8° of the north ecliptic pole (RA 270°, Dec +66.56°) with TIC Teff 6,500-10,000 K, log g >= 3.8 (dwarfs), T mag <= 9, not flagged as TIC duplicates: **144 stars** (`data/sample.csv`, `scripts/sample.py`). All 144 have TESS-SPOC full-frame light curves (`data/fetch.csv`, median 39 sectors, 22-43) |
| This slice | the **48 brightest** (`data/list_all.csv`, T mag 4.3-8.0). The other 96 are queued in the ledger as slice 2 |
| Earlier searches | 24 of the 144 have verdict rows, all from the exocomet search (single dips, verdict sample `exocomets-af-stars-150pc`), not a repeating-dip search |
| Periods | 0.5-100 days on the per-season score, 0.5-400 days (or half the data span) on the all-data score: the toolkit default |
| Method | shared toolkit `tools/transit` on main `7962028`, gates `calibration/periodic_gates_v6.yaml` (unchanged, as the ledger line asked), deep tests `calibration/deep_tests_v7.yaml`. Every peak above the frozen per-season cutoff (12.0) was vetted, real and upside-down alike |
| Known-object lists | TOI list fetched 2026-11-29T05:59:14Z, CTOI list 2026-11-29T05:59:16Z, SPOC TCEs, NASA confirmed planets and T16 (toolkit defaults), period ratios n/m up to 10. NASA's full-frame (TESS-SPOC FFI) detection report checked for the survivor at MAST, 2026-11-29T16:49:41Z: none |

## What happened (numbers from `data/numbers.json`, `data/injections.json`, `data/deep_229762720.json`)

1. **Noise baseline (upside-down copy, the same 48 stars, the same code):** 277 upside-down peaks vetted; none
   passed every gate except the search score, so the cutoffs stay at the frozen values (12.0 per season,
   14.86 all data).
2. **Above the cutoff:** 114 separate signals on 34 stars. 46 match a known TESS signal (on 22 stars). **68 are
   new (on 26 stars), and 1 passed every cheap gate.** First check failed by the other 67: light wavy between
   dips 39, second eclipse 18, odd/even dips differ 7, depth not consistent 3. All 60 rejects under 20 days failed
   light-wavy, second-eclipse or depth checks; the 7 odd/even rejects are at 100-400 days.
3. **The cheap-gate survivor, TIC 229762720** (A star, 9,825 K, 2.85 Sun radii, 292 pc, T mag 7.8): a dip of
   about 21 ppm (0.002%) every 0.7054 days, score 15.1 per season (cutoff 12.0). If real it would be about 1.4 Earth radii.
   Deep tests:

| Test | Result |
|---|---|
| Star density from the dip shape | **fail**: the dip reads the star as 0.45 times its measured density (4.3 sigma) |
| Shape (could it be a larger body?) | **fail**: a V shape or a large body fits better (dchi2 -71.6) |
| Which star dims (pixels) | not measured (the planted control dip was not recovered on the target) |
| LEO-Vetter | not measured (`leo_vetter` was not installed on this machine) |
| Held-out half | not decisive (recorded only) |
| Gaia | no orbit, eclipse or RUWE flag; Hipparcos-Gaia motion change flagged (S/N 17.7: the star's path across the sky bends, a sign of an orbiting companion; information only) |
| TRICERATOPS | not run: already ruled out (AGENTS.md: survivors of the star, fit, pixel and LEO tests only) |
| **Verdict** | **Ruled out** |

4. **Known signals:** the 3 TOIs on the 144 stars include one in this slice, TOI-1250.01 on TIC 233059608
   (1.44 d, 547 ppm, disposition FA = TESS team false alarm); the search found no peak near its period,
   which agrees with that disposition and says nothing about completeness.
5. **Fake planets (24 planted, `data/injections.json`):** realistic limb-darkened transits (`inject.physical_draw`),
   1-6 Earth radii (A/F stars are 1.5-3 Sun radii, so the usual 0.7-4 range would be almost invisible),
   0.5-50 days, on random slice stars. **11 found above the cutoff** (46%, 95% range 28-65%) and **2 passed the
   gates** (8%, 2-26%). Found but rejected: light wavy between dips 7, second eclipse 2.

| Fakes | Planted | Found | Passed the gates |
|---|---|---|---|
| 1-2 Earth radii | 14 | 3 | 0 |
| 2-4 Earth radii | 6 | 4 | 1 |
| 4-6 Earth radii | 4 | 4 | 1 |
| 0.5-3 days | 13 | 8 | 1 |
| 3-10 days | 4 | 2 | 1 |
| 10-50 days | 7 | 1 | 0 |

## What this means

A clean negative with low sensitivity: on pulsating A and F stars the unchanged gates mostly measure the
pulsation, not the dip (the "light wavy between dips" check rejects 7 of 9 found fakes). A pulsation-removal
step before the search (pre-whitening the star's own frequencies) would need a testing-flow PR with the deep
scorecard; logged in the ledger's findings list. "Nothing found" here is not evidence that these stars have
no planets.

## Re-running

`scripts/` in order (see `provenance.json` "how"); set `TT_TOOLS=<repo>/tools`, `TT_MODEL`, `NUMBA_NUM_THREADS=1`.
Light curves come through the shared cache (`lccache`); `scripts/mastpatch.py` routes downloads through MAST's
download API (same files). Search and triage outputs are in `data/*.jsonl.gz`.
