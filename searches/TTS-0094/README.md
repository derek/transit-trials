# TTS-0094: Single transits around K dwarfs (slice 6, the next 400 brightest)

**Result: no single transit found on 400 more K dwarfs; a clean negative.** No lone dip passed every vetting test
and stood above the cutoff set by the upside-down copy of the same search. Seven real dips passed every test, and
all seven sit below the cutoff (the strongest scored 8.88 against a cutoff of 11.42). As in slices 1-5
([TTS-0072](../TTS-0072/), [TTS-0081](../TTS-0081/), [TTS-0084](../TTS-0084/), [TTS-0089](../TTS-0089/),
[TTS-0093](../TTS-0093/)), the search is weak for small planets: it recovered about one in six fake single transits
of 6-Earth-radius planets, 11 in 100 of the 4-Earth-radius ones and none of the 2- or 3-Earth-radius ones, so this
is not a strong limit.

## The idea in plain words
A planet on a long orbit (months to a year) passes in front of its star so rarely that TESS often sees it only
once. Our repeating-dip searches need at least two or three dips, so they miss these. This search looks for one
lone dip instead, on K dwarfs (orange stars a bit smaller and cooler than the Sun), where the same planet makes a
deeper dip than on a Sun-like star. It is the sixth slice of a list of 4,557 K dwarfs.

## Sample (scripts/s01_sample.py)
- Planet run 3's K-dwarf list (Teff 3,900-5,200 K, within 150 pc, at least 10 TESS-SPOC sectors), searched before
  for repeating dips only. Slices 1-5 took the 2,000 brightest. This slice: the **next 400 by brightness**, the first
  400 rows of `../TTS-0093/data/not_yet_searched.csv` (TESS magnitude 11.10-11.27): `data/sample.csv`.
- Verdicts table check before the run: none of these stars had a `search.ses` (single-dip) result.
- The other 2,157 stars are in `data/not_yet_searched.csv`, queued for later slices.

## Search and vetting tests (scripts/s02_search.py, s03_gates.py, s05_analyse.py)
The scripts are slice 5's, unchanged except for folder names, the sample source and the fake-dip seed (94).
- Toolkit single-dip search (`tools/transit/single.py`, 2-15 h boxes, score = depth / measured scatter, "SES"), run
  on the real light curve (dips) and on an upside-down copy (bumps) with identical steps. 0 stars unmeasured.
- Every event with SES > 7 (2,058 real, 1,796 upside-down) went through every frozen single-dip gate of
  `calibration/single_transit_gates_v2.yaml`, the same for both runs: already known (K0 known planet host, K1 NASA
  pipeline dip at that time), camera-wide busy time (C1), coverage, edges, quality flags, background, centroid,
  shape, nearby bumps, quiet star, re-measured depth (C2-C10), planet size and duration (P1-P2), and the SkyBoT
  asteroid look-up (A1) for events passing everything else. No outages.
- Most common first failures (real run): poor coverage (C2) 668, busy camera time (C1) 630, known planet host (K0)
  124, edges (C8) 120, NASA dip at that time (K1) 108, quality flags (C4) 106, nearby bump (C9) 101, background (C5) 77.
- Cutoff for each duration class = the larger of the frozen v2 value and this sample's own upside-down maximum
  after all gates: under 6 h **30.93** (frozen; upside-down maximum 18.40, a 2-hour bump on TIC 300561157),
  6 h and longer **11.42** (this sample's upside-down maximum, an 8-hour bump on TIC 198556820 in sector 76; it is
  above the frozen 11.03, so the cutoff goes up, as the rules say).
- 8 upside-down and 7 real events passed every gate; **0 real events above the cutoff**.

## The seven real dips that passed the tests (all below the cutoff)
All seven are long, shallow dips (8-15 hours, 0.11-0.17% deep, about 2.5-5.9 Earth radii if real), one per star:
TIC 229795064 (SES 8.88, sector 40), 352233412 (8.81, s54), 382628154 (8.05, s65), 55525637 (7.79, s1),
155632415 (7.35, s26), 167309174 (7.14, s63) and 358403221 (7.07, s31). None reaches the 11.42 cutoff for long
dips (nor the frozen 11.03), so none is a signal; they are listed in `data/events.csv` with every gate result.
The upside-down copy produced eight bumps that passed every gate (SES 7.2-18.4, three of them on one star,
TIC 300561157), which shows that dips of this strength turn up by chance in clean, quiet data.

## What the search can find (scripts/s04_inject.py, 400 fake single transits)
One fake dip per star and size on 100 random sample stars (seed 94), at a random time with good data, with the
depth for the star's TIC radius and the duration of a planet with period 30-400 d (log-uniform) and impact
parameter 0-0.9; the same search, gates (asteroid counted as clear) and cutoffs.

| Planet size | Median depth | Found by search | Passed gates | Above cutoff | 95% range | Slice 5 (TTS-0093) |
| --- | --- | --- | --- | --- | --- | --- |
| 2 Earth radii | 0.06% | 6/100 | 1 | 0/100 | under 3.7% | 0/100 |
| 3 Earth radii | 0.14% | 50/100 | 27 | 0/100 | under 3.7% | 4/100 |
| 4 Earth radii | 0.25% | 79/100 | 39 | 11/100 | 6.3-18.6% | 15/100 |
| 6 Earth radii | 0.55% | 95/100 | 50 | 16/100 | 10.1-24.4% | 24/100 |

Every rate's 95% range overlaps slice 5's, so these stars (about 0.2 magnitudes fainter) are not measurably harder.
As before, most found fakes are lost either to the gates (at 6 Earth radii 95 found, 50 pass; first failures quiet
star C10 12, coverage C2 10, quality flags C4 10) or to the frozen under-6-hour cutoff: of the 36
six-Earth-radius fakes that passed every gate with a dip shorter than 6 hours, 25 scored between this sample's own
upside-down maximum (18.40) and the frozen cutoff (30.93), and only 2 above it. Raising the long-dip cutoff from
11.03 to 11.42 cost no fake (none scored in between). No gate was changed here.

## Suggested test improvements
None new. This run adds numbers to two weaknesses already in the ledger findings: the frozen short-dip cutoff
30.93 (25 of 36 gate-passing short 6-Earth-radius fakes lost between the null maximum 18.40 and 30.93; the
single-dip v3 rules address it), and the quiet-star test C10 (again the first loss for 6-Earth-radius fakes, 12 of
45 found-but-lost, 11 of them failing C10 alone). Both are in `data/inject.jsonl`.

## Records
- Verdicts: sample `single-transit-k-dwarfs-s6`, `search.screened` + `search.ses` per star (run ids in
  `provenance.json`).
- Numbers: `numbers.json` (recompute with `python3 scripts/s05_analyse.py` after unpacking `data/search.jsonl.gz`
  into `data/run/search_all.jsonl` and re-running `s03_gates.py`). Gated events: `data/events.csv`. Fakes
  `data/inject.jsonl`.
- Known planets: events on known TOI/planet hosts are removed by K0 in both runs; this run does not test recovery
  of known single transits.
- AI assistance: run and written up by an AI helper (model id in `provenance.json`).
