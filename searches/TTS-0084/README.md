# TTS-0084: Single transits around K dwarfs (slice 3, the next 400 brightest)

**Result: no single transit found on 400 more K dwarfs; a clean negative.** No lone dip passed every vetting test
and stood above the cutoff set by the upside-down copy of the same search. As in slices 1 and 2
([TTS-0072](../TTS-0072/), [TTS-0081](../TTS-0081/)), the search is weak for small planets: it recovered about a
third of fake single transits of 6-Earth-radius planets and none of the 2-Earth-radius ones, so this is not a strong
limit. The result is the same under the single-dip rules being prepared in another thread (v3, below).

## The idea in plain words
A planet on a long orbit (months to a year) passes in front of its star so rarely that TESS often sees it only
once. Our repeating-dip searches need at least two or three dips, so they miss these. This search looks for one
lone dip instead, on K dwarfs (orange stars a bit smaller and cooler than the Sun), where the same planet makes a
deeper dip than on a Sun-like star. It is the third slice of a list of 4,557 K dwarfs.

## Sample (scripts/s01_sample.py)
- Planet run 3's K-dwarf list (Teff 3,900-5,200 K, within 150 pc, at least 10 TESS-SPOC sectors), searched before
  for repeating dips only. Slices 1-2 took the 800 brightest. This slice: the **next 400 by brightness**, the first
  400 rows of `../TTS-0081/data/not_yet_searched.csv` (TESS magnitude 10.36-10.67, median distance 96 pc, median 18
  sectors, 9,021 sectors in all): `data/sample.csv`.
- Verdicts table check before the run: none of these stars had a K-dwarf single-dip result. Two (TIC 31675384,
  33767826) were in the older Sun-like single-dip search (`single-transit-sunlike`, first method), with no event
  passing there; they were searched again here with the current method.
- The other 3,357 stars are in `data/not_yet_searched.csv`, queued for later slices.

## Search and vetting tests (scripts/s02_search.py, s03_gates.py, s05_analyse.py)
The scripts are slice 2's, unchanged except for folder names, the sample source and the fake-dip seed (83).
- Toolkit single-dip search (`tools/transit/single.py`, 2-15 h boxes, score = depth / measured scatter, "SES"), run
  on the real light curve (dips) and on an upside-down copy (bumps) with identical steps. 0 stars unmeasured.
- Every event with SES > 7 (2,553 real, 2,345 upside-down) went through every frozen single-dip gate of
  `calibration/single_transit_gates_v2.yaml`, the same for both runs: already known (K0 known planet host, K1 NASA
  pipeline dip at that time), camera-wide busy time (C1), coverage, edges, quality flags, background, centroid,
  shape, nearby bumps, quiet star, re-measured depth (C2-C10), planet size and duration (P1-P2), and the SkyBoT
  asteroid look-up (A1) for events passing everything else (13 looked up, all clear). No outages.
- Most common first failures (real run): busy camera time (C1) 803, poor coverage (C2) 744, edges (C8) 197, nearby
  bump (C9) 178, NASA dip at that time (K1) 166, quality flags (C4) 129, known planet host (K0) 104.
- 13 events (on 3 stars) show "not measured" as their first non-pass, because the quiet-star (C10) or centroid (C6)
  value could not be computed. Every one of them also fails the nearby-bump test (C9), so none is a near miss. Two
  of these stars (TIC 167344029, 262609754) have very deep dips (1-3%) and equally strong bumps in sectors 9-10,
  the mark of a strongly variable star or an instrument problem, not a lone transit.
- The flatness test G1_oot is a repeating-dip gate and is not used by this search, so nothing here waits on its fix.
- Cutoff for each duration class = the larger of the frozen v2 value and this sample's own upside-down maximum
  after all gates: under 6 h **30.93** (frozen; upside-down maximum 24.50, a 2-hour bump on TIC 287961849, sector
  36), 6 h and longer **11.03** (frozen; upside-down maximum 9.33, TIC 198161957, sector 76).
- 9 upside-down and 4 real events passed every gate; **0 real events above the cutoff**. The strongest real one,
  SES 7.9 (11 h, 0.08% deep, about 2.7 Earth radii, TIC 160270200, sector 60), is far below 11.03. The others are
  SES 7.9 (TIC 26965403, sector 15), 7.7 (TIC 357939407, sector 53) and 7.3 (TIC 366675563, sector 84).

## Under the single-dip v3 rules (not yet merged)
Another thread is preparing `single_transit_gates_v3` (cutoff sized by the number of stars searched, 23.04 under
6 h for 400 stars, 15.82 for 6 h and longer; quiet-star limit C10 raised from 2.5 to 5.0). Checked on this run's
saved output, without changing any gate here: 2 more real events would pass the gates (SES 7.5 and 12.2, the
latter 11 h on TIC 220436792), both below their v3 cutoffs, so the result stays a clean negative. When v3 merges,
this slice need not be re-run for that reason.

## What the search can find (scripts/s04_inject.py, 400 fake single transits)
One fake dip per star and size on 100 random sample stars (seed 83), at a random time with good data, with the
depth for the star's TIC radius and the duration of a planet with period 30-400 d (log-uniform) and impact
parameter 0-0.9; the same search, gates (asteroid counted as clear) and cutoffs.

| Planet size | Median depth | Found by search | Passed gates | Above cutoff | 95% range | Slice 2 (TTS-0081) |
| --- | --- | --- | --- | --- | --- | --- |
| 2 Earth radii | 0.06% | 13/100 | 6 | 0/100 | under 3.7% | 0/100 |
| 3 Earth radii | 0.13% | 69/100 | 42 | 1/100 | 0.2-5.4% | 2/100 |
| 4 Earth radii | 0.23% | 89/100 | 50 | 18/100 | 11.7-26.7% | 10/100 |
| 6 Earth radii | 0.53% | 98/100 | 50 | 34/100 | 25.5-43.7% | 28/100 |

The differences from slice 2 sit inside the 95% ranges, so they are not a real change. As before, the gates, not
the search, lose most fakes: at 6 Earth radii 98 are found but only 50 pass, first failing coverage (C2, 10),
re-measured depth (C5, 8), shape (C3, 6) and quality flags (C4, 6). Of those 50, only 34 clear the frozen
under-6-hour cutoff of 30.93. No gate was changed here.

## Records
- Verdicts: runs `single-transit-k-dwarfs-s3`, `search.screened` + `search.ses` per star (run ids
  `2026-11-29_single-transit-k-dwarfs-s3_649ece` real, `_8d6de1` upside-down; first written as TTS-0083 in runs `_f8679c` and `_a7932a`, superseded when the number turned out to be taken by another search).
- Numbers: `numbers.json` (recompute with `python3 scripts/s05_analyse.py`). Gated events: `data/events.csv`.
  Search output `data/search.jsonl.gz`, fakes `data/inject.jsonl`.
- Known planets: events on known TOI/planet hosts are removed by K0 in both runs; this run does not test recovery
  of known single transits.
- AI assistance: run and written up by an AI helper (model id in `provenance.json`).

## Rerun
`python3 scripts/s01_sample.py`; `NUMBA_NUM_THREADS=1 python3 scripts/s02_search.py K 8` for K = 0..7 (about 5 min
on 4 cores with a warm `lccache`); `cat data/run/search_[0-7].jsonl > data/run/search_all.jsonl`;
`python3 scripts/s03_gates.py` and `python3 scripts/s04_inject.py 100 83` (about 2 min each); `python3
scripts/s05_analyse.py`; `TT_MODEL=<model> python3 scripts/s06_verdicts.py`. `data/run/` is not committed (16 MB);
`data/search.jsonl.gz` is its search part.
