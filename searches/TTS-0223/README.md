# TTS-0223: re-run of old flatness-only discards on DIPLO 0.11.1 (TTS-0088 re-vet set, slice 1 of 4)

**Result: no candidate. All 36 old signals that were searched again were found again, and all 36 still fail the
flatness test; the 37th sits on a star that is already on a published eclipsing-pair list, so it was not searched.**
The flatness values run from 3.4 to 430 against a limit of 3, so DIPLO 0.8.0's fairer flatness bar does not rescue any
of them. Run 6 Dec 2026, 7:38-8:30 PM Pacific, hourly run (re-run slot), queue file Q-0005.

## What this was
On 30 November, [TTS-0088](../TTS-0088/) re-measured old signals that an early version of the flatness test (`G1_oot`,
"is the light flat between dips?") had thrown out. 129 signals on 76 stars still failed only that test there. DIPLO 0.8.0
(`periodic_gates_v10`) has since made the test less strict (the light between dips may wiggle by up to 10% of the dip,
if the wiggle is slow noise), because it was throwing out real planets. This run takes the **first 20 stars in file
order** (37 signals) of that set from the list "Re-runs on the new DIPLO"
(`/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv`, sample `revet-flatness-v7`; this slice:
`data/old_signals.csv`). The other 56 stars are for the next three runs on Q-0005. The pinned DIPLO is 0.11.1; its cheap
tests are still `periodic_gates_v10`.

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`): TIC 219096494 is already on the TESS eclipsing-binary
  catalogue (Prsa+2022) and was not searched. The other 19 are on no TOI, CTOI, known-planet, eclipsing-pair or SIMBAD
  planet/eclipsing list within 5 arcsec; several are NASA SPOC automatic detections (a note only). Copies that answered:
  `data/prefilter_sources.json` (TIC positions VizieR Harvard; SIMBAD Harvard; cached Gaia DR4 lists).
- Gaia DR4 part of the pre-filter: both Gaia copies (Heidelberg and ESA) answered HTTP 503 at 03:39-03:41 UTC
  (7:39-7:41 PM Pacific), and `tools/prefilter.py` drops a copy for the rest of the run after two failures, so the
  first pass left the Gaia DR4 check incomplete for all 20 stars. It was redone on the same Gaia DR4 data:
  - first 10 stars: eclipsing-pair list checked on ESA's copy (`scripts/gaia_retry.py` -> `data/gaia_retry.csv`);
  - other 10 stars: position match and eclipsing-pair list on Heidelberg's copy, transit, dark-companion and wobble
    lists from the cached copies in the shared cache (`scripts/gaia_retry2.py` -> `data/gaia_retry2.csv`);
  - TIC 19976193, 93716498 and 207556694 are bright, fast-moving nearby stars (369, 848 and 1650 milliarcseconds a
    year) that have moved 6.5-29 arcsec since the TIC position's epoch: the 5 arcsec match found nothing for the first
    two and only an unrelated faint neighbour (G 19.6) for the third. Matched again within 30 arcsec to the one star
    brighter than G 10 there, at the distance its motion predicts, on Heidelberg's copy
    (`scripts/gaia_bright_match.py` -> `data/gaia_bright_match.csv`).
  **Result: none of the 20 stars is on a Gaia DR4 transit, eclipsing-pair, dark-companion or wobble list.** Both
  weaknesses (no later retry, no motion correction) are in finding F-0018.
- Search from scratch, 0.5-400 days, on the pinned DIPLO 0.11.1 (`scripts/srch.py`, copied from TTS-0222), on each light
  curve and on the same light curve turned upside down. TESS-SPOC light curves through `lccache` (shared cache first,
  MAST). No search errors.
- Cheap vetting tests `periodic_gates_v10` on every peak, real and upside-down alike (`scripts/triage.py`: 218 real and
  225 upside-down peaks); cutoff from the upside-down run (`pipeline.null_cutoffs`, `scripts/analyse.py`), never below
  the frozen one.
- Old vs new for each old signal: `scripts/record_rerun.py` -> `data/old_vs_new.csv` (strongest vetted peak within 1%
  of the old period, or half or double).
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2223) in these stars' own light curves
  (`scripts/inject_run.py`; `scripts/fakes.py` -> `data/fakes.json`; `scripts/fakes_tmag.py` -> `data/fakes_by_tmag.json`).
- The scripts ran in a scratch folder that is not kept; its outputs are here gzipped (`data/search*.jsonl.gz`,
  `data/triage*.jsonl.gz`, `data/inject.jsonl`).

## Old vs new, signal by signal (`data/old_vs_new.csv`)
Flatness value: must be under 3 (or its red-noise version under 3 with leftovers under 10% of the dip on v10).
"NASA list" = a NASA SPOC automatic detection at the same period (the `G0b_tce` test).

| Star | Period (d) | Old flatness | New flatness | New failed tests |
|---|---|---|---|---|
| TIC 15502880 | 1.51201 | 15.9 | 12.7 (at 1.51059) | score below cutoff, flatness, mirror |
| TIC 15502880 | 1.78626 | 12.4 | 12.1 | score below cutoff, flatness |
| TIC 19976193 | 21.14712 | 8.1 | 8.1 | flatness |
| TIC 19976193 | 21.14739 | 8.0 | 8.1 | flatness |
| TIC 20319492 | 0.57026 | 47.2 | 47.2 | flatness, mirror |
| TIC 20319492 | 0.67404 | 38.4 | 37.1 | flatness, mirror, duration |
| TIC 29779127 | 12.61306 | 14.9 | 14.9 | flatness, mirror |
| TIC 29779127 | 8.16116 | 32.4 | 31.9 | flatness, mirror |
| TIC 29779127 | 8.16117 | 31.9 | 31.9 | flatness, mirror |
| TIC 29779127 | 9.64511 | 27.4 | 27.4 | flatness, mirror |
| TIC 31270527 | 0.71628 | 80.1 | 83.9 (at 0.71688) | flatness, mirror |
| TIC 31270674 | 2.30252 | 77.7 | 139.9 (at 2.30899) | flatness, mirror |
| TIC 31270674 | 2.30899 | 139.9 | 139.9 | flatness, mirror |
| TIC 31270674 | 2.30907 | 122.3 | 139.9 | flatness, mirror |
| TIC 31270674 | 2.31561 | 16.2 | 139.9 (at 2.30899) | flatness, mirror |
| TIC 52256020 | 3.33438 | 30.1 | 30.1 | flatness |
| TIC 55403826 | 0.89658 | 12.5 | 12.5 | flatness |
| TIC 55848818 | 0.77598 | 15.9 | 15.9 | flatness, mirror |
| TIC 93716498 | 0.25537 | 32.3 | 11.7 (at 0.51067) | odd/even, second dip, flatness, mirror, one dip, uneven dips, too few dips |
| TIC 93716498 | 0.32834 | 23.4 | 10.8 (at 0.65658) | second dip, flatness, mirror |
| TIC 93716498 | 0.54726 | 12.8 | 12.8 | flatness |
| TIC 93716498 | 1.20367 | 12.0 | 9.6 | flatness, mirror, weak season |
| TIC 140581045 | 0.65472 | 15.6 | 15.6 | flatness, mirror |
| TIC 140581045 | 0.65473 | 16.1 | 15.6 | flatness, mirror |
| TIC 141824184 | 2.07156 | 3.4 | 3.4 | flatness |
| TIC 141824184 | 2.07158 | 3.9 | 3.4 | flatness |
| TIC 167722419 | 0.81175 | 7.8 | 7.8 | flatness |
| TIC 167724589 | 2.9676 | 15.8 | 15.8 | flatness, mirror |
| TIC 207556694 | 2.58396 | 17.7 | 17.7 | flatness, mirror |
| TIC 219096494 | 52.48405 | 268.1 | - | not searched again: already on the TESS eclipsing-pair list (Prsa+2022) |
| TIC 219099369 | 0.53991 | 122.7 | 122.7 | flatness, mirror |
| TIC 219099369 | 0.55183 | 81.8 | 81.8 | flatness, mirror |
| TIC 219117614 | 7.13214 | 144.2 | 144.5 | flatness |
| TIC 219773961 | 1.74999 | 39.3 | 37.1 | flatness, mirror |
| TIC 219773961 | 2.0682 | 30.6 | 31.1 | flatness, mirror |
| TIC 219785910 | 0.57428 | 176.0 | 304.3 (at 0.57635) | second dip, flatness, mirror |
| TIC 219785910 | 1.0086 | 181.1 | 429.7 (at 0.50756) | NASA list, flatness, mirror |

**Closest call: TIC 141824184** (2.07156 d, a 101 parts-per-million dip seen 360 times). It passes every other cheap
test, including the mirror and odd/even tests, and its red-noise flatness value is 2.36 (under 3), but the leftover
wiggle between dips is more than 10% of the dip, so it still fails. Its raw flatness value is 3.37, the same as in
TTS-0088. It stays ruled out by the cheap tests; it is not a candidate.

## The rest of the new search (`data/numbers.json`)
- Two upside-down signals passed every other cheap test (TIC 55403826 at 2.218 d, score 9.25; TIC 141824184 at
  7.310 d, score 8.23), both below the frozen cutoff, so the cutoffs stayed at the frozen 12.0 (per-season score) and
  14.86 (all-data score). They are recorded as upside-down survivors.
- 53 real signals on 19 stars scored above the cutoff; 15 of them match a NASA automatic detection. Of the 38 others,
  **none passed every cheap test** (first failed test: flatness 29, second dip 5, odd/even 4). Six of them fail only
  the flatness test even on v10 (the list `still_g1oot_only_on_v10`: TIC 15502880 twice, 19976193, 93716498, 141824184,
  167722419; flatness 3.4 to 13).
- Almost all of these are periods under 2 days with depths of 30-400 parts per million on bright stars: the shape of
  spots and pulsation, not of a planet crossing.

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 22 of 40 (55%, 95% range 40-69%); all 22 also passed every cheap test. Fakes of 2 Earth radii
  or more: 17 of 19 found.
- By brightness (TESS magnitude, 0.5 mag bins of 1 to 17 fakes each), the bins where under 1 in 4 came back are
  **unmeasured for this search**: TIC 20319492 (0 of 3, a very bright star at magnitude 5.4), 15502880 (0 of 2) and
  52256020 (0 of 1). TIC 31270674 drew no fakes (random choice of star). So "nothing found" holds for the other 15
  searched stars only, and the bins are small.

## Verdicts table
Runs `2026-12-07_rerun-g1oot-revet-flatness-v7-s1_52792a` (old signals, new tests), `_c5ec03` (real screening) and
`_2061b8` (upside-down). The old TTS-0088 rows (run `2026-11-30_revet-flatness-v7_77b298`) of the 14 stars whose every
signal there failed only flatness are marked superseded with `vd.supersede()` (the 3% bar was replaced as too strict):
TIC 15502880, 19976193, 20319492, 29779127, 31270674, 52256020, 55403826, 93716498, 140581045, 141824184, 167724589,
207556694, 219117614 and 219773961. The other stars' old rows are left as they were, because `vd.supersede` can pick only
a whole star in a run and would also hide other signals' rows. TRICERATOPS: not needed (nothing survived).

## Hunch
Hunch: none this run. These bright, restless stars behave like the earlier re-run slices (TTS-0213 to TTS-0222): every
old flatness discard found again still fails flatness by a wide margin, except one close call (TIC 141824184) that a
hunt cannot settle without changing the test.

## Suggested test improvements
- **Pre-filter's Gaia DR4 step (clear; new finding F-0018).** It gives up on a Gaia copy after two failures with no
  later retry, and it matches stars at their year-2000 position, so fast-moving nearby stars are missed or matched to
  the wrong star (3 of 20 stars here: TIC 19976193, 93716498, 207556694). Not a vetting test; it only decides which
  stars a hunt skips. Cost of the fix: none to the science numbers.
