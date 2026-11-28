# TTS-0061: long-period planets around Sun-like and orange dwarfs in the northern continuous-viewing zone (clean negative)

**In plain words:** we searched 243 Sun-like and orange dwarf stars that TESS watches almost all year, near the
north ecliptic pole, for planets on long orbits (up to 400 days), the range our search could not see until
27 November. **No new planet candidate.** 46 new signals stood out from the noise and every one failed a cheap
check. Most of the long ones sit near one year (385-400 days) or fail the odd/even check, which points to a yearly
instrument pattern rather than a planet. Separately, NASA's 177-day candidate TOI-2091.01 on one of these stars
was not found: its first two dips are there, but at four later predicted times TESS saw no dip.

Run 28 November 2026 by Claude (model `claude-opus-5-5`) for Derek. Verdict rows: sample `longperiod-north-cvz-s1`
in the shared verdicts table (run ids in `provenance.json`). This search was first written up as TTS-0058 and then
TTS-0060; both numbers were taken by other searches first, so it is TTS-0061. Its earlier verdict rows, which point
at the old folder names, are marked superseded and recorded again.

## What was searched

| | |
|---|---|
| Sample | 243 stars (`data/sample.csv`): TIC dwarfs 4,400-6,000 K, radius < 1.3 Sun, T mag < 11, contamination ratio < 0.2, within 5° of the north ecliptic pole (`scripts/sample_q.py`, `scripts/pick.py`). Median 38 TESS-SPOC sectors (range 14-43); data span up to 1,979 days |
| Not searched yet | 106 more stars of the same kind 5-6° from the pole (`data/not_yet_searched.csv`), cut to keep the run inside the overnight window after the archive problem below |
| Earlier searches of these stars | 44 of the 243 were in planet run 3 (TTS-0005, K dwarfs), which stopped at about 40 days. None had been searched beyond 100 days. Other rows on these stars are single-dip and crumbling-planet searches (different tests) |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`). From about 10 UTC, archive.stsci.edu reset every connection from this machine; the same files were fetched through MAST's download service instead (`scripts/srch.py`, a two-line address change, same files). Stars that had hit the outage were searched again from scratch. Final: 243 of 243 searched, 0 unmeasured |
| Method | shared toolkit `tools/transit` at main `d09513b` for the search and gates (the search and gate code did not change on main before this PR): periods 0.5-400 days on the all-data score (0.5-100 days on the per-season score); cheap gates `calibration/periodic_gates_v6.yaml` (frozen, unchanged). Signals per star and the null cutoff from the shared rule `pipeline.candidate_rows` / `pipeline.null_cutoffs` (main, 28 Nov), the same code for real and upside-down rows: a signal seen by both scores counts once, and a copy of a stronger signal's dips (`dup_of`) is dropped |
| Known-object lists | TOI list fetched 2026-11-28T04:12:21Z, CTOI list 2026-11-28T04:12:24Z (`data/toi_in_sample.csv`, `data/ctoi_in_sample.csv`): 2 TOIs (TOI-1340.01, a false positive at 8.59 d; TOI-2091.01, a candidate at 177.2 d) and 2 CTOIs. SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`)

1. **Noise baseline (upside-down null, the same 243 stars, the same code):** 1,955 upside-down peaks vetted. 34
   upside-down signals pass every gate except the search score; the best scored 14.40 on the all-data score
   (TIC 233200532 at 2.99 d), just under the frozen cutoff of 14.86, and none reached the per-season cutoff of 12.0.
   **The frozen cutoffs (12.0 / 14.86) stand.** Among upside-down signals longer than 20 days, the best that passes
   every other gate scored 11.63 (171 d). All 34 are recorded in the verdicts table as null survivors.
2. **Above the cutoff:** 199 real search rows, which are 68 separate signals on 41 stars. 22 match a SPOC TCE (NASA's
   own pipeline flagged the same period, on 13 stars), **46 are new (on 33 stars), and 0 passed the cheap gates.**

| New signals | Count | First check failed |
|---|---|---|
| Shorter than 20 days | 18 | light wavy between dips 12, a second eclipse 4, one dip only 1, depth not consistent 1 |
| 20-100 days | 2 | light wavy between dips 1, one dip only 1 |
| 100-380 days | 19 | odd/even dips differ 13, one dip only 4, a second eclipse 1, light wavy between dips 1 |
| 380-400 days (about one year) | 7 | odd/even dips differ 6, one dip only 1 |

   - **The one-year signals.** Seven new signals, and several of the TCE matches (e.g. 399.8 d on TIC 219117614,
     378.8 d on TIC 233060062), sit near one year on different stars. The camera sees these stars from the same angle
     once a year, so scattered light and pointing patterns repeat yearly; a "dip" that is really that pattern fails
     the odd/even check, as these do.
   - **Three stars at 7.00 days** (TIC 236757919, 219874164, 233576098) all fail the second-eclipse check: about half of
     TESS's 13.7-day orbit, an instrument pattern.
   - **Below the cutoff.** The strongest real long-period signals that passed every gate scored 11.63 (TIC 383677062,
     203.7 d), 11.44 (TIC 233071322, 78.7 d) and 10.69 (TIC 233232493, 204.3 d). The upside-down run reaches 11.63
     at long periods too, and three stars give ~204-day signals, so none of these stands out from the noise. They
     are not leads.

## NASA's TOI-2091.01 (TIC 219778329, 177.2 days, 294 ppm), dip by dip (`data/toi2091.json`)

The search's top peaks on this star were at 103 and 101 days (scores 12.3 and 11.5, below the cutoff), not 177 days.
Measured at each predicted time on the search's own detrended light curve (the TOI timing is known to about
±0.1 day after ten orbits):

| Orbit | Predicted (BTJD) | Dip measured (ppm) |
|---|---|---|
| 0 | 1742.9 | 283 ± 50 |
| 1 | 1920.1 | 320 ± 56 |
| 5 | 2629.0 | 16 ± 43 |
| 6 | 2806.2 | 19 ± 50 |
| 9 | 3337.8 | 51 ± 35 |
| 10 | 3515.1 | -38 ± 37 |

The first two dips (the sectors the TOI was made from, 2019-2020) are there at the listed depth. At the four later
predicted times, TESS saw no dip of that size (each 5-9 error bars below 294 ppm). The best dips within 1.5 days of
those times are 98-231 ppm and up to 1.2 days off, which is what noise gives. So either the two early dips were not
from a planet on a 177-day orbit (ExoFOP's own comment says the shape is weak and may be the star's variability),
or the period is wrong. This is one look with our standard light curve, not a re-vetting; we did not try other
periods or the 2-minute data. A full re-vet would be the next step.

## Fake planets (what this search can see; `data/injections.json`)

40 fake planets, 2-8 Earth radii, periods 20-300 days (both spread evenly in log), on random stars of this sample
(seed 58), searched and gated exactly like the real data (search and gates unchanged). Found = above the cutoff at the planted period.

| Fake planets | Planted | Found | Passed cheap gates |
|---|---|---|---|
| 2-4 Earth radii, 20-50 d | 10 | 9 | 6 |
| 2-4 Earth radii, 50-100 d | 6 | 2 | 2 |
| 2-4 Earth radii, 100-300 d | 8 | 2 | 1 |
| 4-8 Earth radii, 20-50 d | 8 | 8 | 7 |
| 4-8 Earth radii, 50-100 d | 1 | 1 | 1 |
| 4-8 Earth radii, 100-300 d | 7 | 4 | 1 |
| **All** | **40** | **26 (65%, 95% range 50-78%)** | **18 (45%, 31-60%)** |

Of the 15 fakes beyond 100 days, 6 were found and 2 passed (95% range 4-38%). Seven were not found at all, most
because fewer than three of their dips fell in TESS's data. Of the 4 long fakes found but failed, 2 failed the
odd/even check, the same check that stopped 19 of the 26 new real signals beyond 100 days. With so few fakes this is a hint, not a
measurement: the odd/even check may lose real long-period planets with only 3-4 dips. That is a question for a
testing-flow change with the scorecard, not something this search changes (logged in docs/PROCESS_GUIDE.md, known issues).

## What a negative here means (and doesn't)

No clean, new repeating dip from 0.5 to 400 days in these 243 stars at the frozen cutoffs. Beyond 100 days the search
finds about 2 in 5 planets of 2-8 Earth radii and passes about 1 in 7, so a negative there is weak. Planets smaller
than 2 Earth radii on long orbits were not tested and would mostly be missed.

## Files

- `data/sample.csv` (243 searched, with sector count and data span), `data/not_yet_searched.csv` (106),
  `data/toi_in_sample.csv`, `data/ctoi_in_sample.csv`
- `data/search.jsonl.gz`, `data/search_inv.jsonl.gz` (search peaks, real and upside-down), `data/triage.jsonl.gz`,
  `data/triage_inv.jsonl.gz` (every gate on every peak above score 8), `data/inject_long.jsonl.gz` (fakes)
- `data/numbers.json`, `data/injections.json`, `data/toi2091.json`
- `scripts/`: `sample_q.py` -> `pick.py` -> `srch.py K 4` -> `triage.py run --floor 8` -> `analyse.py data out --record` (reads the gzipped copies in `data/`);
  `inj.sh` (`inject_run.py K 4 10 58`) -> `record_inject.py run injections.json --record`; `toi2091_check.py`.
  Run with `TT_TOOLS` pointing at the repository's `tools/`, `TT_MODEL` set, and `NUMBA_NUM_THREADS=1` (four searches
  at once otherwise fight over the four cores: about 2 minutes per star instead of under 1).
- Light curves are not stored here; `srch.py` re-fetches them through the shared cache.
