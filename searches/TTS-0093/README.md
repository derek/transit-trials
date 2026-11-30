# TTS-0093: Single transits around K dwarfs (slice 5, the next 400 brightest)

**Result: no single transit found on 400 more K dwarfs; a clean negative.** No lone dip passed every vetting test
and stood above the cutoff set by the upside-down copy of the same search. Seven real dips passed every test, and
all seven sit below the cutoff (the strongest scored 10.44 against a cutoff of 11.03). As in slices 1-4
([TTS-0072](../TTS-0072/), [TTS-0081](../TTS-0081/), [TTS-0084](../TTS-0084/), [TTS-0089](../TTS-0089/)), the
search is weak for small planets: it recovered about a quarter of fake single transits of 6-Earth-radius planets,
4 in 100 of the 3-Earth-radius ones and none of the 2-Earth-radius ones, so this is not a strong limit.

## The idea in plain words
A planet on a long orbit (months to a year) passes in front of its star so rarely that TESS often sees it only
once. Our repeating-dip searches need at least two or three dips, so they miss these. This search looks for one
lone dip instead, on K dwarfs (orange stars a bit smaller and cooler than the Sun), where the same planet makes a
deeper dip than on a Sun-like star. It is the fifth slice of a list of 4,557 K dwarfs.

## Sample (scripts/s01_sample.py)
- Planet run 3's K-dwarf list (Teff 3,900-5,200 K, within 150 pc, at least 10 TESS-SPOC sectors), searched before
  for repeating dips only. Slices 1-4 took the 1,600 brightest. This slice: the **next 400 by brightness**, the first
  400 rows of `../TTS-0089/data/not_yet_searched.csv` (TESS magnitude 10.90-11.10, median distance 114 pc, median
  19 sectors, 9,121 sectors in all): `data/sample.csv`.
- Verdicts table check before the run: none of these stars had a single-dip result (one star, TIC 309791156, had a
  `search.ses` row from the circumbinary search, a different test).
- The other 2,557 stars are in `data/not_yet_searched.csv`, queued for later slices.

## Search and vetting tests (scripts/s02_search.py, s03_gates.py, s05_analyse.py)
The scripts are slice 4's, unchanged except for folder names, the sample source and the fake-dip seed (93).
- Toolkit single-dip search (`tools/transit/single.py`, 2-15 h boxes, score = depth / measured scatter, "SES"), run
  on the real light curve (dips) and on an upside-down copy (bumps) with identical steps. 0 stars unmeasured.
- Every event with SES > 7 (2,101 real, 1,773 upside-down) went through every frozen single-dip gate of
  `calibration/single_transit_gates_v2.yaml`, the same for both runs: already known (K0 known planet host, K1 NASA
  pipeline dip at that time), camera-wide busy time (C1), coverage, edges, quality flags, background, centroid,
  shape, nearby bumps, quiet star, re-measured depth (C2-C10), planet size and duration (P1-P2), and the SkyBoT
  asteroid look-up (A1) for events passing everything else. No outages.
- Most common first failures (real run): poor coverage (C2) 690, busy camera time (C1) 628, NASA dip at that time
  (K1) 143, edges (C8) 139, quality flags (C4) 119, background (C5) 92, known planet host (K0) 86, nearby bump (C9) 84.
- Cutoff for each duration class = the larger of the frozen v2 value and this sample's own upside-down maximum
  after all gates: under 6 h **30.93** (frozen; upside-down maximum 12.18, a 2-hour bump on TIC 237103229),
  6 h and longer **11.03** (frozen; upside-down maximum 7.36, a 6-hour bump on TIC 293164229).
- 6 upside-down and 7 real events passed every gate; **0 real events above the cutoff**.

## The seven real dips that passed the tests (all below the cutoff)
All seven are long, shallow dips (8-15 hours, 0.10-0.23% deep, about 3.2-4.5 Earth radii if real), one per star:
TIC 149625254 (SES 10.44, sector 62), 383622502 (9.83, s78), 29830423 (9.38, s37), 371218818 (8.98, s77),
220430697 (8.28, s36), 352692835 (8.08, s16) and 357183961 (7.64, s47). None reaches the 11.03 cutoff for long
dips, so none is a signal under the frozen rules; they are listed in `data/events.csv` with every gate result.
The upside-down copy produced six bumps that passed every gate (SES 7.0-12.2), which shows that dips of this
strength turn up by chance in clean, quiet data.

## What the search can find (scripts/s04_inject.py, 400 fake single transits)
One fake dip per star and size on 100 random sample stars (seed 93), at a random time with good data, with the
depth for the star's TIC radius and the duration of a planet with period 30-400 d (log-uniform) and impact
parameter 0-0.9; the same search, gates (asteroid counted as clear) and cutoffs.

| Planet size | Median depth | Found by search | Passed gates | Above cutoff | 95% range | Slice 4 (TTS-0089) |
| --- | --- | --- | --- | --- | --- | --- |
| 2 Earth radii | 0.06% | 11/100 | 5 | 0/100 | under 3.7% | 0/100 |
| 3 Earth radii | 0.13% | 66/100 | 40 | 4/100 | 1.6-9.8% | 0/100 |
| 4 Earth radii | 0.24% | 90/100 | 59 | 15/100 | 9.3-23.3% | 8/100 |
| 6 Earth radii | 0.53% | 94/100 | 57 | 24/100 | 16.7-33.2% | 24/100 |

Every rate sits inside slice 4's 95% range. As before, most found fakes are lost either to the gates (at 6 Earth
radii 94 found, 57 pass; first failures quiet star C10 9, coverage C2 7, quality flags C4 7) or to the frozen
under-6-hour cutoff: of the 34 six-Earth-radius fakes that passed every gate with a dip shorter than 6 hours, 32
scored between this sample's own upside-down maximum (12.18) and the frozen cutoff (30.93). No gate was changed here.

## Suggested test improvements
None new. This run adds numbers to two weaknesses already in the ledger findings: the frozen short-dip cutoff
30.93 (32 of 34 gate-passing short 6-Earth-radius fakes lost between the null maximum 12.18 and 30.93; the
single-dip v3 rules address it), and the quiet-star test C10 (again the first loss for 6-Earth-radius fakes, 9 of
37 found-but-lost). Both are in `data/inject.jsonl`.

## Records
- Verdicts: runs `single-transit-k-dwarfs-s5`, `search.screened` + `search.ses` per star (run ids
  `2026-11-30_single-transit-k-dwarfs-s5_e6f2fd` real, `_4a0844` upside-down).
- Numbers: `numbers.json` (recompute with `python3 scripts/s05_analyse.py` from the per-worker search output, which
  `data/search.jsonl.gz` holds in one file). Gated events: `data/events.csv`. Fakes `data/inject.jsonl`.
- Known planets: events on known TOI/planet hosts are removed by K0 in both runs; this run does not test recovery
  of known single transits.
- AI assistance: run and written up by an AI helper (model id in `provenance.json`).
