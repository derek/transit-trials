# TTS-0072: Single transits around K dwarfs (slice 1, the 400 brightest)

**Result: no single transit found on 400 bright K dwarfs; a clean negative.** No dip passed every vetting test
and stood above the cutoff set by the upside-down copy of the same search. The search is weak for small planets,
though: it would have caught about a quarter of single transits from Neptune-to-Saturn-sized planets (6 Earth
radii) and none of the 2-Earth-radius ones, so this is not a strong limit.

## The idea in plain words
A planet on a long orbit (months to a year) passes in front of its star so rarely that TESS often sees it only
once. Our repeating-dip searches need at least two or three dips, so they miss these. The single-transit method
(first used on Sun-like stars, [TTS-0007](../TTS-0007/)) looks for one lone dip instead. This run applies it to
K dwarfs (orange stars a bit smaller and cooler than the Sun), where the same planet makes a deeper dip.

## Sample (scripts/s01_sample.py)
- Planet run 3's K-dwarf list (Teff 3,900-5,200 K, within 150 pc, at least 10 TESS-SPOC sectors; 4,557 stars),
  which was searched for repeating dips only. This slice: the **400 brightest** (TESS magnitude 6.2-9.9, median
  distance 53 pc, median 16 sectors, 8,498 sectors in all): `data/sample.csv`.
- The other 4,157 stars are in `data/not_yet_searched.csv` and are queued for later slices.
- The Sun-like single-transit sample (Teff 5,200-6,500 K) does not overlap.

## Search and vetting tests (scripts/s02_search.py, s03_gates.py, s05_analyse.py)
- Toolkit single-dip search (`tools/transit/single.py`, 2-15 h boxes, score = depth / measured scatter, "SES"), run
  on the real light curve (dips) and on an upside-down copy (bumps) with identical steps. 0 stars unmeasured.
- Every event with SES > 7 (3,849 real, 3,410 upside-down) went through the frozen single-dip gates of
  `calibration/single_transit_gates_v2.yaml`, all of them and the same for both runs: already known (K0 known
  planet host, K1 NASA pipeline dip at that time), camera-wide busy time (C1), coverage, edges, quality flags,
  background, centroid, shape, nearby bumps, quiet star, re-measured depth (C2-C10), planet size and duration
  (P1-P2), and an asteroid look-up (A1, SkyBoT, for events passing everything else; no outages).
- Most common first failures (real run): busy camera time 1,044, poor coverage 873, known planet host or NASA dip
  695, re-measured depth too weak 353, nearby bump 268, quality flags 261.
- Cutoff for each duration class = the larger of the frozen v2 value and this sample's own upside-down maximum
  after all gates: under 6 h **30.93** (frozen; upside-down max 23.04, TIC 277317887), 6 h and longer **14.14**
  (raised from 11.03 by an 11-h upside-down bump on TIC 149390282).
- 7 upside-down and 4 real events passed every gate; **0 real events above the cutoff**. The strongest real one,
  SES 11.2 (3 h, 0.19% deep, TIC 243332185, sector 82), is far below 30.93; a similar weak dip shows on TIC 243319797,
  4 arcminutes away, about 4 hours later, which hints at a shared instrument or background effect (not checked further).

## What the search can find (scripts/s04_inject.py, 400 fake single transits)
One fake dip per star and size on 100 random sample stars, at a random time with good data, with the depth for
the star's TIC radius and the duration of a planet with period 30-400 d (log-uniform) and impact parameter 0-0.9;
the same search, gates (asteroid counted as clear) and cutoffs.

| Planet size | Median depth | Found by search | Passed gates | Above cutoff | 95% range |
| --- | --- | --- | --- | --- | --- |
| 2 Earth radii | 0.06% | 47/100 | 23 | 0/100 | under 3.7% |
| 3 Earth radii | 0.13% | 74/100 | 38 | 8/100 | 4-15% |
| 4 Earth radii | 0.24% | 91/100 | 35 | 19/100 | 13-28% |
| 6 Earth radii | 0.53% | 97/100 | 31 | 26/100 | 18-35% |

The gates, not the search, lose most fakes: even at 6 Earth radii 97 are found but only 31 pass, first failing
"quiet star" (C10, 16), quality flags (C4, 15) and background (C5, 10). Bright K dwarfs are often spotted and
variable, which C10 penalises. Logged in the hourly ledger as a gate weakness; no gate was changed here.

## Records
- Verdicts: runs `single-transit-k-dwarfs-s1` (real and upside-down), `search.screened` + `search.ses` per star
  (run ids `2026-11-29_single-transit-k-dwarfs-s1_a7096a` real, `_b7c77f` upside-down).
- Numbers: `numbers.json` (recompute with `python3 scripts/s05_analyse.py`). Gated events: `data/events.csv`.
  Search output `data/search.jsonl.gz`, fakes `data/inject.jsonl`.
- Known planets: events on known TOI/planet hosts are removed by K0 in both runs; this run does not test recovery
  of known single transits.

## Rerun
`python3 scripts/s01_sample.py`; `NUMBA_NUM_THREADS=1 python3 scripts/s02_search.py K 8` for K = 0..7 (about 6 min
on 4 cores with downloads through `lccache`); `cat data/run/search_[0-7].jsonl > data/run/search_all.jsonl`;
`python3 scripts/s03_gates.py` and `python3 scripts/s04_inject.py 100 72` (about 2 min each); `python3
scripts/s05_analyse.py`; `TT_MODEL=<model> python3 scripts/s06_verdicts.py`. `data/run/` is not committed (23 MB);
`data/search.jsonl.gz` is its search part.
