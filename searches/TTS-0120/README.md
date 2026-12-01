# TTS-0120: doubly eclipsing systems in the northern continuous-viewing zone (slice 3, the last 68 pairs)

**Result: clean negative.** None of the 65 eclipsing pairs we could measure shows a new second set of eclipses.
Four signals on three stars cleared the cutoff from the upside-down copy of the search, and every one is explained
without a second pair: two are fractions of a brightness wave NASA's pipeline already lists for that star, one is a
period NASA already lists and that the upside-down copy shows too, and one is half the pair's own period. 3 of the 68
pairs could not be measured. The known four-star system TGV-87 was found again by the search at the same strength
as before, **but in this slice it was in the sample, and the spin test (G1_rot) threw it out** (see "Suggested test
improvements").

Run 1 Dec 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly run, on DIPLO 0.2.0 (the toolkit pinned in
`requirements.lock`). Third and last slice of the north-pole list started in [TTS-0086](../TTS-0086/) and continued in
[TTS-0119](../TTS-0119/); same scripts and frozen rules (only the folder name, the sample name and the fake-signal
seed, 120, changed).

## In plain words

An eclipsing pair is two stars that pass in front of each other, so their light dips on a regular beat. Sometimes
the light also holds a second beat with an unrelated period. That usually means a second eclipsing pair sits in the
same spot: either a true four-star system (two pairs orbiting each other) or a separate star that just lines up on
the sky. We took each pair's known eclipses out of its light curve and searched what was left for a second regular
dip. We did exactly the same on an upside-down copy, which can't hold real dips, to learn how strong noise and
ordinary brightness waves can look.

## The sample

- The 68 pairs TTS-0119 left in [`../TTS-0119/data/not_yet_searched.csv`](../TTS-0119/data/not_yet_searched.csv)
  ([`data/targets.csv`](data/targets.csv), T 10.6-16.5). All 68 were searched, real and upside down, so the
  north-pole list is finished.
- None of the 68 had a `deb.second_period` row in the verdicts table before the run (0 of 68).
- TGV-87 (TIC 441794509, T 12.2) is in this slice, so it went through the full search and every test like any other star.

## Method (unchanged from TTS-0075 / 0079 / 0083 / 0086 / 0119, decided before looking)

1. TESS light curves through `lccache`. Fold at the catalogue period, divide by the folded median shape, drop the
   catalogue eclipse windows (1.5 times their width) ([`scripts/s02_search.py`](scripts/s02_search.py)).
2. The toolkit's periodic search (0.3-40 days) on what is left, and the same on the upside-down copy.
3. Periods within 0.3% of a ratio n/m (n, m up to 10) of the pair's period are dropped. The rest, above the frozen
   floor (`periodic_gates_v6` G0_stat), go through the frozen v6 tests that apply to a second pair (depth, S/N,
   single event, depth consistency, two seasons, spin, spot echo). Odd/even, secondary-eclipse and flatness tests
   are left out on purpose, because a second pair of stars is expected to fail them ([`scripts/s04_triage.py`](scripts/s04_triage.py)).
4. Cutoffs from the upside-down run with `pipeline.null_cutoffs`, copies handled by `pipeline.candidate_rows`, for
   both runs ([`scripts/s06_analyse.py`](scripts/s06_analyse.py)).
5. Catalogue checks for all 68 stars: TOI/CTOI/SPOC TCE periods, VSX and Gaia DR3 eclipsing binaries within
   120″ ([`data/catalogues.csv`](data/catalogues.csv); TOI list fetched 2026-12-01 07:17 UTC, SPOC TCE file dated
   2026-11-26, [`data/catalogue_fetched.json`](data/catalogue_fetched.json)). Every look-up answered (68 of 68).
6. Known answer TGV-87 ([`scripts/k01_known.py`](scripts/k01_known.py)): with pair B's eclipses (14.8175 d) removed, the
   search must find pair A at 4.6686 d.

`s08_numbers.py` recomputes every number below from the run's files into [`numbers.json`](numbers.json).

## Results

| Step | Real | Upside-down |
|---|---|---|
| Stars searched | 68 (65 measured, 3 not measured) | 68 (65 measured) |
| Signals vetted (not a ratio of the pair's period, above the floor) | 69 on 35 stars | |
| Passed every test | 18 | 11 (on 6 stars) |
| Above the upside-down cutoff | 4 (on 3 stars), all explained below | |

**Cutoffs** (the highest upside-down signal that passed every test): **195.8** for all data, set by TIC 420114776 at
0.3382 d, a pair whose companion pulsates; and **12.0** per season. The all-data cutoff is far higher than slice 2's
33.8, for the same reason as in slice 1 (TTS-0086): one bright wave on one star sets the bar for everyone.

**The four signals above the cutoff, and why none is a second pair:**

| Star | Period (d) | Score | Explanation |
|---|---|---|---|
| TIC 420114776 | 0.33823 | 231.4 | 7/5 of the star's 0.24159 d wave, which NASA's SPOC pipeline lists 25 times. The upside-down copy passes at the same period (it sets the cutoff), so this is a wave, not dips. |
| TIC 420114776 | 0.38655 | 216.2 | 8/5 of the same 0.24159 d wave. |
| TIC 467181063 | 0.52324 | 62.8 (per season) | NASA's SPOC pipeline already lists 0.5231-0.5232 d for this star, and the upside-down copy passes at 0.5232 d too: a smooth wave. |
| TIC 229503517 | 1.98691 | 32.8 (per season) | Half the pair's 3.97575 d period after refinement (SPOC lists 1.9869 d too). |

**Below the cutoff but passing every test** ([`data/signals.csv`](data/signals.csv)): the strongest are more fractions of
TIC 420114776's wave (0.4349, 0.6281, 0.5315 d); TIC 229675762 at 7.959 d and 9.406 d (11/2 and 13/2 of its pair's
1.4471 d period) and TIC 232632890 at 7.414 d and 8.762 d (11/2 and 13/2 of 1.3493 d). Those two stars' signals are
the pair's own eclipses at ratios the n/m <= 10 filter does not cover. They would have cleared slice 2's lower bar, so
this slice's high cutoff did not hide a real second pair here.

**Not measured (3):** TIC 289722957, 377307592 and 356240274: too little data left after the pair's eclipses were removed
and the light curve cleaned. Recorded as `unmeasured` in the verdicts table.

## Known-answer check: TGV-87

[`data/known_answer.json`](data/known_answer.json): the search finds **4.6687 d at a score of 543.8**, the strongest peak,
the same as in TTS-0086 and TTS-0119. So the search stage works. But in this slice TGV-87 was also an ordinary sample
star, and in vetting **every one of its 4.6688 d rows failed the spin test G1_rot** (the spin period measured on the
leftover light is 4.669 d: the spin finder sees pair A's own eclipses as a spin). The one row kept after copies were
merged (score 36.2 per season) would otherwise have cleared the 12.0 per-season cutoff. The known answer is lost at
the vetting stage.

## How much could this search find?

30 planted second pairs (box-shaped dips 2-5 h long, 0.3%, 1% or 3% of the light, period 0.5-30 d) were put into the
real light curves of measured sample stars before the pair's own eclipses were removed, seeded
([`scripts/s05_inject.py`](scripts/s05_inject.py), [`data/inject_summary.json`](data/inject_summary.json)). This is the
search stage only (the tests are not applied, so these are upper limits). 95% ranges are Wilson intervals; with 10 per
depth they are wide.

| Depth | Found above the floor | Above the all-data cutoff (195.8) | Above the per-season cutoff (12.0) |
|---|---|---|---|
| 0.3% | 8 of 10 (49-94%) | 5 of 10 (24-76%) | 8 of 10 (49-94%) |
| 1% | 9 of 10 (60-98%) | 6 of 10 (31-83%) | 9 of 10 (60-98%) |
| 3% | 10 of 10 (72-100%) | 6 of 10 (31-83%) | 10 of 10 (72-100%) |

## Suggested test improvements

- **The spin test G1_rot throws out a real second pair** (likely; new). TGV-87, a known four-star system, is found by the
  search at 4.6688 d but every row fails G1_rot, because the spin period measured on the leftover light is pair A's own
  4.669 d eclipse beat ([`data/triage.jsonl.gz`](data/triage.jsonl.gz), [`data/signals.csv`](data/signals.csv)). 1 of 1
  known second pair in a sample lost at vetting (95% range 21-100%). The cost side: in this slice, signals failing only
  G1_rot were 4 real (on 4 stars, including TGV-87) and 4 upside-down (on 4 stars, best per-season score 60.4). Simply
  dropping G1_rot would raise the per-season cutoff from 12.0 to 60.4 and TGV-87's kept row (36.2) would still miss, so
  the fix is not "drop the test" but letting the spin test ignore a period whose folded shape is a dip, as PR #73 did
  for planet transits. Same issue as the heartbeat-star line in the ledger (G1_rot fails fake heartbeats on their own
  flashes); numbers added there.
- **A pulsating star set the all-data cutoff again** (likely; already in the ledger from TTS-0086). TIC 420114776's
  0.24159 d wave and its fractions set the all-data cutoff to 195.8 (slice 2: 33.8). Planted 0.3%-deep pairs above it:
  5 of 10 (24-76%) here against 6 of 10 (31-83%) in slice 2; the ranges overlap, so the loss is not measured clearly in
  this slice. Numbers added to that line.
- **The ratio filter stops at n/m up to 10** (already in the ledger, TTS-0091 / TTS-0119): two stars here give 11/2 and
  13/2 of the pair's period (below the cutoff, so no checking cost this time). Numbers added to that line.

## Files

- `data/targets.csv` the 68-pair list (all searched; the north-pole list is finished).
- `data/search_real.jsonl.gz`, `data/search_null.jsonl.gz` search peaks; `data/triage.jsonl.gz` vetting rows;
  `data/signals.csv`; `data/cutoffs.json`; `data/inject.jsonl`, `data/inject_summary.json`; `data/known_answer.json`;
  `data/catalogues.csv`; `numbers.json`.
- Verdicts table runs `2026-12-01_doubly-eclipsing-north-cvz-s3_fcaacd` (real) and `..._58c6d1` (upside-down),
  tests `search.screened` and `deb.second_period`.
- The scripts ran from one work folder: s02 (real and null, 2 workers each) with s03 and k01 alongside (25 minutes);
  then s04 with s05 (30 fakes) alongside, s06, s07, s08. To regenerate the light curves, run s02 again: it reads them
  through `lccache`.
