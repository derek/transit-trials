# TTS-0081: Single transits around K dwarfs (slice 2, the next 400 brightest)

**Result: no single transit found on 400 more K dwarfs; a clean negative.** No lone dip passed every vetting test
and stood above the cutoff set by the upside-down copy of the same search. As in slice 1 ([TTS-0072](../TTS-0072/)),
the search is weak for small planets: it recovered about 3 in 10 fake single transits of Neptune-to-Saturn-sized
planets (6 Earth radii) and none of the 2-Earth-radius ones, so this is not a strong limit.

## The idea in plain words
A planet on a long orbit (months to a year) passes in front of its star so rarely that TESS often sees it only
once. Our repeating-dip searches need at least two or three dips, so they miss these. This search looks for one
lone dip instead, on K dwarfs (orange stars a bit smaller and cooler than the Sun), where the same planet makes a
deeper dip than on a Sun-like star. It is the second slice of a list of 4,557 K dwarfs.

## Sample (scripts/s01_sample.py)
- Planet run 3's K-dwarf list (Teff 3,900-5,200 K, within 150 pc, at least 10 TESS-SPOC sectors), which was
  searched for repeating dips only. Slice 1 (TTS-0072) took the 400 brightest. This slice: the **next 400 by
  brightness**, the first 400 rows of `../TTS-0072/data/not_yet_searched.csv` (TESS magnitude 9.90-10.36, median
  distance 78 pc, median 19 sectors, 9,027 sectors in all): `data/sample.csv`.
- None of these stars had a single-dip result in the verdicts table before this run.
- The other 3,757 stars are in `data/not_yet_searched.csv`, queued for later slices.

## Search and vetting tests (scripts/s02_search.py, s03_gates.py, s05_analyse.py)
The scripts are slice 1's, unchanged except for folder names and one record-keeping fix (below).
- Toolkit single-dip search (`tools/transit/single.py`, 2-15 h boxes, score = depth / measured scatter, "SES"), run
  on the real light curve (dips) and on an upside-down copy (bumps) with identical steps. 0 stars unmeasured.
- Every event with SES > 7 (3,138 real on 364 stars, 2,774 upside-down) went through every frozen single-dip gate of
  `calibration/single_transit_gates_v2.yaml`, the same for both runs: already known (K0 known planet host, K1 NASA
  pipeline dip at that time), camera-wide busy time (C1), coverage, edges, quality flags, background, centroid,
  shape, nearby bumps, quiet star, re-measured depth (C2-C10), planet size and duration (P1-P2), and the SkyBoT
  asteroid look-up (A1) for events passing everything else. No outages.
- Most common first failures (real run): busy camera time (C1) 860, poor coverage (C2) 838, nearby bump (C9) 277,
  edges (C8) 251, NASA dip at that time (K1) 222, known planet host (K0) 208, quality flags (C4) 198.
- The flatness test G1_oot is a repeating-dip gate and is not used by this search, so nothing here waits on its fix.
- Cutoff for each duration class = the larger of the frozen v2 value and this sample's own upside-down maximum
  after all gates: under 6 h **30.93** (frozen; upside-down maximum 11.68, TIC 141945750), 6 h and longer **15.82**
  (raised from 11.03 by an 11-hour upside-down bump on TIC 33733359, sector 28).
- 11 upside-down and 3 real events passed every gate; **0 real events above the cutoff**. The strongest real one,
  SES 8.1 (6 h, 0.08% deep, about 2.2 Earth radii, TIC 236765590, sector 85), is far below 15.82. The other two are
  SES 7.3 (TIC 202424768, 4 h, sector 23) and SES 7.3 (TIC 406832591, 11 h, sector 60).
- The bump that sets the long cutoff sits exactly at that cutoff, so its verdict row reads "pass" by rounding (it
  is the upside-down copy, not a candidate).

## What the search can find (scripts/s04_inject.py, 400 fake single transits)
One fake dip per star and size on 100 random sample stars (seed 81), at a random time with good data, with the
depth for the star's TIC radius and the duration of a planet with period 30-400 d (log-uniform) and impact
parameter 0-0.9; the same search, gates (asteroid counted as clear) and cutoffs.

| Planet size | Median depth | Found by search | Passed gates | Above cutoff | 95% range | Slice 1 (TTS-0072) |
| --- | --- | --- | --- | --- | --- | --- |
| 2 Earth radii | 0.06% | 27/100 | 12 | 0/100 | under 3.7% | 0/100 |
| 3 Earth radii | 0.13% | 68/100 | 36 | 2/100 | 0.6-7.0% | 8/100 (4-15%) |
| 4 Earth radii | 0.24% | 85/100 | 39 | 10/100 | 5.5-17.4% | 19/100 (13-28%) |
| 6 Earth radii | 0.54% | 93/100 | 44 | 28/100 | 20-38% | 26/100 (18-35%) |

These stars are about half a magnitude fainter than slice 1's, so the search finds fewer of the small fakes; the
3- and 4-Earth-radius drops sit at the edge of the 95% ranges, so they are not a clear difference. As in slice 1 the
gates, not the search, lose most fakes: at 6 Earth radii 93 are found but only 44 pass, first failing "quiet star"
(C10, 12), coverage (C2, 12), NASA dip at that time (K1, 7) and edges (C8, 6). No gate was changed here.

## Record-keeping fix (also applied to slice 1)
`s06_verdicts.py` read `data/events.csv` with pandas' defaults, which turn the run label `null` (the upside-down
copy) into a blank. Slice 1's upside-down verdict rows (run `2026-11-29_single-transit-k-dwarfs-s1_b7c77f`) therefore
said every star had 0 events and no event passing the gates. That did not change any real result or cutoff (those
come from `s05_analyse.py`, which was right), but the rows were wrong. This run reads the file with
`keep_default_na=False`; slice 1's script got the same fix, its upside-down rows were written again from its saved
numbers (run `2026-11-29_single-transit-k-dwarfs-s1_898666`) and the old rows were marked superseded with
`vd.supersede()`. Older search folders that copy the same pattern may have the same problem (logged in the ledger).

## Records
- Verdicts: runs `single-transit-k-dwarfs-s2`, `search.screened` + `search.ses` per star (run ids
  `2026-11-29_single-transit-k-dwarfs-s2_dcd854` real, `_ca33a1` upside-down).
- Numbers: `numbers.json` (recompute with `python3 scripts/s05_analyse.py`). Gated events: `data/events.csv`.
  Search output `data/search.jsonl.gz`, fakes `data/inject.jsonl`.
- Known planets: events on known TOI/planet hosts are removed by K0 in both runs; this run does not test recovery
  of known single transits.

## Rerun
`python3 scripts/s01_sample.py`; `NUMBA_NUM_THREADS=1 python3 scripts/s02_search.py K 8` for K = 0..7 (about 4 min
on 4 cores with a warm `lccache`); `cat data/run/search_[0-7].jsonl > data/run/search_all.jsonl`;
`python3 scripts/s03_gates.py` and `python3 scripts/s04_inject.py 100 81` (about 2 min each); `python3
scripts/s05_analyse.py`; `TT_MODEL=<model> python3 scripts/s06_verdicts.py`. `data/run/` is not committed (19 MB);
`data/search.jsonl.gz` is its search part.
