# TTS-0095: Single transits around K dwarfs (slice 7, the next 400 brightest)

**Result: no single transit found on 400 more K dwarfs; a clean negative.** No lone dip passed every vetting test
and stood above the cutoff set by the upside-down copy of the same search. Six real dips passed every test, and
all six sit below the cutoff (the strongest scored 12.85 against a cutoff of 13.42 for long dips). As in slices 1-6
([TTS-0072](../TTS-0072/), [TTS-0081](../TTS-0081/), [TTS-0084](../TTS-0084/), [TTS-0089](../TTS-0089/),
[TTS-0093](../TTS-0093/), [TTS-0094](../TTS-0094/)), the search is weak for small planets: it recovered about one
in four fake single transits of 6-Earth-radius planets, 7 in 100 of the 4-Earth-radius ones and none of the 2- or
3-Earth-radius ones, so this is not a strong limit.

## The idea in plain words
A planet on a long orbit (months to a year) passes in front of its star so rarely that TESS often sees it only
once. Our repeating-dip searches need at least two or three dips, so they miss these. This search looks for one
lone dip instead, on K dwarfs (orange stars a bit smaller and cooler than the Sun), where the same planet makes a
deeper dip than on a Sun-like star. It is the seventh slice of a list of 4,557 K dwarfs.

## Sample (scripts/s01_sample.py)
- Planet run 3's K-dwarf list (Teff 3,900-5,200 K, within 150 pc, at least 10 TESS-SPOC sectors), searched before
  for repeating dips only. Slices 1-6 took the 2,400 brightest. This slice: the **next 400 by brightness**, the first
  400 rows of `../TTS-0094/data/not_yet_searched.csv` (TESS magnitude 11.27-11.46): `data/sample.csv`.
- Verdicts table check before the run: one star, TIC 219806194, already had a `search.ses` row, from the Gaia
  low-mass-companion search (a dip search only inside Gaia's predicted transit windows, 27 Nov). That was a
  different, targeted search, so the star stays in this blind single-dip search.
- The other 1,757 stars are in `data/not_yet_searched.csv`, queued for later slices.

## Search and vetting tests (scripts/s02_search.py, s03_gates.py, s05_analyse.py)
The scripts are slice 6's, unchanged except for folder names, the sample source, the verdicts sample name and the
fake-dip seed (95).
- Toolkit single-dip search (`tools/transit/single.py`, 2-15 h boxes, score = depth / measured scatter, "SES"), run
  on the real light curve (dips) and on an upside-down copy (bumps) with identical steps. 0 stars unmeasured.
- Every event with SES > 7 (1,785 real, 1,617 upside-down) went through every frozen single-dip gate of
  `calibration/single_transit_gates_v2.yaml`, the same for both runs: already known (K0 known planet host, K1 NASA
  pipeline dip at that time), camera-wide busy time (C1), coverage, edges, quality flags, background, centroid,
  shape, nearby bumps, quiet star, re-measured depth (C2-C10), planet size and duration (P1-P2), and the SkyBoT
  asteroid look-up (A1) for events passing everything else. No outages.
- Most common first failures (real run): poor coverage (C2) 625, busy camera time (C1) 590, NASA dip at that time
  (K1) 124, edges (C8) 110, quality flags (C4) 83, nearby bump (C9) 77, background (C5) 58.
- Cutoff for each duration class = the larger of the frozen v2 value and this sample's own upside-down maximum
  after all gates: under 6 h **30.93** (frozen; upside-down maximum 12.28, a 2-hour bump on TIC 236891142 in
  sector 15), 6 h and longer **13.42** (this sample's upside-down maximum, a 15-hour bump on TIC 55523840 in
  sector 37; it is above the frozen 11.03, so the cutoff goes up, as the rules say).
- 13 upside-down and 6 real events passed every gate; **0 real events above the cutoff**.

## The six real dips that passed the tests (all below the cutoff)
| Star | Score (SES) | Length | Depth | Size if real | Sector |
| --- | --- | --- | --- | --- | --- |
| TIC 229593785 | 12.85 | 15 h | 0.50% | ~6.3 Earth radii | 18 |
| TIC 306739391 | 10.75 | 11 h | 0.26% | ~3.5 | 34 |
| TIC 149473782 | 8.39 | 8 h | 0.18% | ~2.9 | 27 |
| TIC 272637528 | 7.75 | 4 h | 0.19% | ~2.4 | 40 |
| TIC 233737354 | 7.61 | 11 h | 0.41% | ~5.2 | 80 |
| TIC 236763537 | 7.26 | 11 h | 0.11% | ~2.7 | 83 |

The strongest, on TIC 229593785, scores above the frozen long-dip cutoff (11.03) but below this sample's own
upside-down maximum (13.42), so under the rules it is not a signal: a bump just as strong turned up in the
upside-down data, where no real dips exist. Both it and the upside-down maximum use the longest box the search
tries (15 h), which is the length where slow star brightness changes most easily look like a dip. It is listed
here, with every gate result in `data/events.csv`, and is not followed up. The upside-down copy produced 13 bumps
that passed every gate (SES 7.0-13.4), which shows that dips of this strength turn up by chance in clean data.

## What the search can find (scripts/s04_inject.py, 400 fake single transits)
One fake dip per star and size on 100 random sample stars (seed 95), at a random time with good data, with the
depth for the star's TIC radius and the duration of a planet with period 30-400 d (log-uniform) and impact
parameter 0-0.9; the same search, gates (asteroid counted as clear) and cutoffs.

| Planet size | Median depth | Found by search | Passed gates | Above cutoff | 95% range | Slice 6 (TTS-0094) |
| --- | --- | --- | --- | --- | --- | --- |
| 2 Earth radii | 0.06% | 7/100 | 3 | 0/100 | under 3.7% | 0/100 |
| 3 Earth radii | 0.14% | 45/100 | 23 | 0/100 | under 3.7% | 0/100 |
| 4 Earth radii | 0.26% | 86/100 | 46 | 7/100 | 3.4-13.7% | 11/100 |
| 6 Earth radii | 0.58% | 91/100 | 51 | 24/100 | 16.7-33.2% | 16/100 |

Every rate's 95% range overlaps slice 6's. As before, most found fakes are lost either to the gates (at 6 Earth
radii 91 found, 51 pass; first failures quality flags C4 11, coverage C2 6, background C5 6, quiet star C10 5) or
to the frozen under-6-hour cutoff: of the 28 six-Earth-radius fakes that passed every gate with a dip shorter than
6 hours, 25 scored between this sample's own upside-down maximum (12.28) and the frozen cutoff (30.93), and only 1
above it. This time the raised long-dip cutoff also cost fakes: of the 20 four-Earth-radius fakes that passed every
gate with a dip of 6 hours or more, 6 scored between the frozen 11.03 and this sample's 13.42 and were lost (7
scored above). No gate was changed here.

## Suggested test improvements
None new. This run adds numbers to two weaknesses already in the ledger findings: the frozen short-dip cutoff
30.93 (25 of 28 gate-passing short 6-Earth-radius fakes lost between the null maximum 12.28 and 30.93; the
single-dip v3 rules address it), and the quiet-star test C10 (15 of 40 found-but-lost 6-Earth-radius fakes fail
C10, 5 of them C10 alone). Both are in `data/inject.jsonl`. One pattern noted as a hunch, not a suggestion: both
the best real dip and the upside-down maximum here are 15-hour boxes, the longest tried; one slice is not enough to
say whether the longest box is noisier than the others.

## Records
- Verdicts: sample `single-transit-k-dwarfs-s7`, `search.screened` + `search.ses` per star (run ids
  2026-11-30_single-transit-k-dwarfs-s7_4cb106 real, _edf913 upside-down; also in `provenance.json`).
- Numbers: `numbers.json` (recompute with `python3 scripts/s05_analyse.py` after unpacking `data/search.jsonl.gz`
  into `data/run/search_all.jsonl`, copying `data/inject.jsonl` into `data/run/` and re-running `s03_gates.py`).
  Gated events: `data/events.csv`. Fakes `data/inject.jsonl`.
- Known planets: events on known TOI/planet hosts are removed by K0 in both runs; this run does not test recovery
  of known single transits.
- AI assistance: run and written up by an AI helper (model id in `provenance.json`).
