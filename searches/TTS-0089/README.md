# TTS-0089: Single transits around K dwarfs (slice 4, the next 400 brightest)

**Result: no single transit found on 400 more K dwarfs; a clean negative.** No lone dip passed every vetting test
and stood above the cutoff set by the upside-down copy of the same search. Seven of the eight real dips that passed
the tests are the shallow second eclipses of one eclipsing binary star we already knew about (TIC 307361219), and
all eight sit below the cutoff. As in slices 1-3 ([TTS-0072](../TTS-0072/), [TTS-0081](../TTS-0081/),
[TTS-0084](../TTS-0084/)), the search is weak for small planets: it recovered about a quarter of fake single
transits of 6-Earth-radius planets and none of the 2- or 3-Earth-radius ones, so this is not a strong limit.

## The idea in plain words
A planet on a long orbit (months to a year) passes in front of its star so rarely that TESS often sees it only
once. Our repeating-dip searches need at least two or three dips, so they miss these. This search looks for one
lone dip instead, on K dwarfs (orange stars a bit smaller and cooler than the Sun), where the same planet makes a
deeper dip than on a Sun-like star. It is the fourth slice of a list of 4,557 K dwarfs.

## Sample (scripts/s01_sample.py)
- Planet run 3's K-dwarf list (Teff 3,900-5,200 K, within 150 pc, at least 10 TESS-SPOC sectors), searched before
  for repeating dips only. Slices 1-3 took the 1,200 brightest. This slice: the **next 400 by brightness**, the first
  400 rows of `../TTS-0084/data/not_yet_searched.csv` (TESS magnitude 10.67-10.90, median distance 107 pc, median
  19.5 sectors, 8,996 sectors in all): `data/sample.csv`.
- Verdicts table check before the run: none of these stars had a single-dip result.
- The other 2,957 stars are in `data/not_yet_searched.csv`, queued for later slices.

## Search and vetting tests (scripts/s02_search.py, s03_gates.py, s05_analyse.py)
The scripts are slice 3's, unchanged except for folder names, the sample source and the fake-dip seed (89).
- Toolkit single-dip search (`tools/transit/single.py`, 2-15 h boxes, score = depth / measured scatter, "SES"), run
  on the real light curve (dips) and on an upside-down copy (bumps) with identical steps. 0 stars unmeasured.
- Every event with SES > 7 (2,551 real, 2,197 upside-down) went through every frozen single-dip gate of
  `calibration/single_transit_gates_v2.yaml`, the same for both runs: already known (K0 known planet host, K1 NASA
  pipeline dip at that time), camera-wide busy time (C1), coverage, edges, quality flags, background, centroid,
  shape, nearby bumps, quiet star, re-measured depth (C2-C10), planet size and duration (P1-P2), and the SkyBoT
  asteroid look-up (A1) for events passing everything else. No outages.
- Most common first failures (real run): poor coverage (C2) 796, busy camera time (C1) 681, edges (C8) 204, nearby
  bump (C9) 181, quality flags (C4) 173, NASA dip at that time (K1) 162, known planet host (K0) 96.
- Cutoff for each duration class = the larger of the frozen v2 value and this sample's own upside-down maximum
  after all gates: under 6 h **30.93** (frozen; upside-down maximum 7.56, a 2-hour bump on TIC 371704628), 6 h and
  longer **11.03** (frozen; upside-down maximum 8.59, an 8-hour bump on TIC 410237373).
- 8 upside-down and 8 real events passed every gate; **0 real events above the cutoff**.

## The eight real dips that passed the tests
- **Seven are one eclipsing binary, TIC 307361219** (TYC 9193-00870-1, a K dwarf 120 pc away). Each is a 2-hour,
  0.28-0.39% dip with SES 8.8-15.1 (best 15.1, sector 5), all below the 30.93 cutoff. The same light curve has
  ~18%-deep 2-hour eclipses that the depth check (C5) removes. Fitting the deep eclipses (15 of them, scatter 13
  minutes) gives a period of **23.8281 days**, and every one of the shallow dips (12 found with SES > 7, 7 of them
  passing the gates) falls at the same place in that orbit (phase 0.7125-0.7142). So the shallow dips are the second
  eclipse of an eccentric pair of stars, not a planet. Our earlier search [TTS-0015](../TTS-0015/) already noted
  this star as a detached eclipsing binary missing from the TOI, CTOI and NASA TCE lists. NASA's full-frame search
  report at MAST (sectors 56-69, fetched 2026-11-30T01:01Z) lists it at 38.13 days (the deep eclipse, 23% deep)
  and 27.23 days, both aliases of the 23.83-day orbit from too few eclipses in those sectors.
- One is TIC 309617715: an 11-hour, 0.09% dip (about 3.4 Earth radii), SES 9.3 in sector 35, below the 11.03
  cutoff.

## What the search can find (scripts/s04_inject.py, 400 fake single transits)
One fake dip per star and size on 100 random sample stars (seed 89), at a random time with good data, with the
depth for the star's TIC radius and the duration of a planet with period 30-400 d (log-uniform) and impact
parameter 0-0.9; the same search, gates (asteroid counted as clear) and cutoffs.

| Planet size | Median depth | Found by search | Passed gates | Above cutoff | 95% range | Slice 3 (TTS-0084) |
| --- | --- | --- | --- | --- | --- | --- |
| 2 Earth radii | 0.06% | 13/100 | 4 | 0/100 | under 3.7% | 0/100 |
| 3 Earth radii | 0.14% | 60/100 | 35 | 0/100 | under 3.7% | 1/100 |
| 4 Earth radii | 0.24% | 83/100 | 42 | 8/100 | 4.1-15.0% | 18/100 |
| 6 Earth radii | 0.54% | 92/100 | 44 | 24/100 | 16.7-33.2% | 34/100 |

These stars are a little fainter than slice 3's, and the 4-Earth-radius rate (8/100 against 18/100) is lower
than in slice 3, though the two ranges just overlap; the others sit inside each other's ranges. As before, the
gates lose most fakes: at 6 Earth radii 92 are found but only 44 pass, first failing the quiet-star test (C10, 15),
coverage (C2, 8) and quality flags (C4, 8). Of those 44, only 24 clear the frozen under-6-hour cutoff of 30.93.
No gate was changed here.

## Suggested test improvements
- **Single-dip gates do not look at the star's other dips (likely).** 7 of the 8 real events that passed every
  gate in this run are the second eclipse of one binary (TIC 307361219), whose deep eclipses sit on the same star at
  a fixed 23.83-day spacing (`data/events.csv`). A check that sends a dip to the eclipsing-binary tests when the
  same star has a much deeper dip at a whole-number multiple of a common spacing would have removed all 7. Cost on
  this run: none of the 8 upside-down events that passed has such a partner, so it would let no extra upside-down
  signal through and remove none; fake planets were planted one per star and size, so the cost to real planets is
  not measured here. Only one star, so it does not change this run's answer (all 7 were below the cutoff anyway).
- The quiet-star test (C10) was again the first loss for 6-Earth-radius fakes (15 of 48 lost after being found);
  this is the weakness already in the ledger findings and addressed by the single-dip v3 rules (C10 raised to 5.0),
  so it is not a new item.

## Records
- Verdicts: runs `single-transit-k-dwarfs-s4`, `search.screened` + `search.ses` per star (run ids
  `2026-11-30_single-transit-k-dwarfs-s4_34d476` real, `_6f5151` upside-down).
- Numbers: `numbers.json` (recompute with `python3 scripts/s05_analyse.py` from the per-worker search output, which
  `data/search.jsonl.gz` holds in one file). Gated events: `data/events.csv`. Fakes `data/inject.jsonl`.
- Known planets: events on known TOI/planet hosts are removed by K0 in both runs; this run does not test recovery
  of known single transits.
- AI assistance: run and written up by an AI helper (model id in `provenance.json`).
