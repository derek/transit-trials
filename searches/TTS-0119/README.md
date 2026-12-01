# TTS-0119: doubly eclipsing systems in the northern continuous-viewing zone (slice 2, 35 pairs)

**Result: clean negative.** None of the 30 eclipsing pairs we could measure shows a new second set of eclipses.
Six signals on five stars cleared the cutoff from the upside-down copy of the search, and every one is explained
without a second pair: four are whole-number multiples or fractions of the pair's own period (11x, 2/11, 1/2, 1/19),
one is a period NASA's pipeline already detects, and one sits right next to the pair's own period on a star whose
upside-down copy shows the same thing. 5 of the 35 pairs could not be measured. The known four-star system TGV-87
was found again at the same strength as on 30 Nov.

Run 1 Dec 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly run, on DIPLO 0.2.0 (the toolkit pinned in
`requirements.lock`). Second slice of the north-pole list started in [TTS-0086](../TTS-0086/); same scripts and frozen
rules (ported to the installed toolkit: only import paths, folder names, the sample name and the fake-signal seed, 119,
changed).

## In plain words

An eclipsing pair is two stars that pass in front of each other, so their light dips on a regular beat. Sometimes
the light also holds a second beat with an unrelated period. That usually means a second eclipsing pair sits in the
same spot: either a true four-star system (two pairs orbiting each other) or a separate star that just lines up on
the sky. We took each pair's known eclipses out of its light curve and searched what was left for a second regular
dip. We did exactly the same on an upside-down copy, which can't hold real dips, to learn how strong noise and
ordinary brightness waves can look.

## The sample

- The queue line was the 103 fainter north-CVZ pairs left by TTS-0086 ([`data/targets.csv`](data/targets.csv), T 10.4-16.5).
  Searching ran at about 2 stars a minute per direction today, so the search was stopped after 18 minutes to keep the
  hour: the **35 pairs searched both real and upside down** are in [`data/searched.csv`](data/searched.csv)
  (T 10.42-11.38, the 36 brightest except TIC 230114503, which had not finished). The other 68 are in
  [`data/not_yet_searched.csv`](data/not_yet_searched.csv) and go back in the queue.
- None of the 103 had a `deb.second_period` row in the verdicts table before the run (0 of 103).
- TGV-87 (TIC 441794509, T 12.2) is in the list but outside this slice. It was searched on its own as a known answer, as
  in TTS-0086.

## Method (unchanged from TTS-0075 / 0079 / 0083 / 0086, decided before looking)

1. TESS light curves through `lccache`. Fold at the catalogue period, divide by the folded median shape, drop the
   catalogue eclipse windows (1.5 times their width) ([`scripts/s02_search.py`](scripts/s02_search.py)).
2. The toolkit's periodic search (0.3-40 days) on what is left, and the same on the upside-down copy.
3. Periods within 0.3% of a ratio n/m (n, m up to 10) of the pair's period are dropped. The rest, above the frozen
   floor (`periodic_gates_v6` G0_stat), go through the frozen v6 tests that apply to a second pair (depth, S/N,
   single event, depth consistency, two seasons, spin, spot echo). Odd/even, secondary-eclipse and flatness tests
   are left out on purpose, because a second pair of stars is expected to fail them ([`scripts/s04_triage.py`](scripts/s04_triage.py)).
4. Cutoffs from the upside-down run with `pipeline.null_cutoffs`, copies handled by `pipeline.candidate_rows`, for
   both runs ([`scripts/s06_analyse.py`](scripts/s06_analyse.py)).
5. Catalogue checks for all 103 listed stars: TOI/CTOI/SPOC TCE periods, VSX and Gaia DR3 eclipsing binaries within
   120″ ([`data/catalogues.csv`](data/catalogues.csv); TOI list fetched 2026-12-01 07:17 UTC, SPOC TCE file dated
   2026-11-26, [`data/catalogue_fetched.json`](data/catalogue_fetched.json)). Every look-up answered.
6. Known answer TGV-87 ([`scripts/k01_known.py`](scripts/k01_known.py)): with pair B's eclipses (14.8175 d) removed, the
   search must find pair A at 4.6686 d.

`s08_numbers.py` recomputes every number below from the run's files into [`numbers.json`](numbers.json).

## Results

| Step | Real | Upside-down |
|---|---|---|
| Stars searched | 35 (30 measured, 5 not measured) | 35 (30 measured) |
| Signals vetted (not a ratio of the pair's period, above the floor) | 30 on 15 stars | 57 on 12 stars |
| Passed every test | 7 (on 6 stars) | 4 (on 3 stars) |
| Above the upside-down cutoff | 6 (on 5 stars), all explained below | |

**Cutoffs** (the highest upside-down signal that passed every test): **20.0** per season (TIC 299091036 at 0.9639 d) and
**33.8** for all data (TIC 199708835 at 0.5326 d). These are far lower than slice 1's 171.9 / 412.9, where bright
pulsating stars set them, and close to the south slices (23.3 / 72.1 in TTS-0083).

**The six signals above the cutoff, and why none is a second pair:**

| Star | Period (d) | Score | Explanation |
|---|---|---|---|
| TIC 256516208 | 39.293 | 75.6 | 11 times the pair's 3.5725 d period (ratio 10.999). Our ratio filter stops at 10. |
| TIC 236714379 | 0.37019 | 65.3 | 2/11 of the pair's 2.03598 d period (matches to 0.004%). |
| TIC 235718636 | 0.75026 | 52.2 | NASA's SPOC pipeline already lists 0.7502 d for this star: not new. Which star it comes from was not checked. |
| TIC 233120979 | 2.98162 | 47.3 | Half the pair's 5.96309 d period after the period was refined. |
| TIC 233120979 | 0.31384 | 42.8 | 1/19 of the pair's period (matches to 0.003%). |
| TIC 299091036 | 0.97761 | 21.1 (per season) | 0.57% from the pair's 0.97206 d period (V2276 Cyg). Its upside-down copy passes at 0.964-0.965 d too, so this is the pair's own leftover. |

**Below the cutoff:** TIC 230017324 at 9.6925 d (score 27.4) passed every test but is a ratio of the pair's period
after refinement and below the cutoff.

**Not measured (5):** TIC 256368884, 359552377, 377192675, 21126323 and 441804888: too little data left after the
pair's eclipses were removed and the light curve cleaned. Recorded as `unmeasured` in the verdicts table.

## Known-answer check: TGV-87

[`data/known_answer.json`](data/known_answer.json): the real search found **4.6687 d at a score of 543.8**, the strongest
peak, the same as in TTS-0086 on DIPLO's predecessor. It is far above this slice's cutoff of 33.8.

## How much could this search find?

30 planted second pairs (box-shaped dips 2-5 h long, 0.3%, 1% or 3% of the light, period 0.5-30 d) were put into the
real light curves of measured sample stars before the pair's own eclipses were removed, seeded
([`scripts/s05_inject.py`](scripts/s05_inject.py), [`data/inject_summary.json`](data/inject_summary.json)). This is the
search stage only (the tests are not applied, so these are upper limits). 95% ranges are Wilson intervals; with 10 per
depth they are wide.

| Depth | Found above the floor | Above the all-data cutoff (33.8) |
|---|---|---|
| 0.3% | 6 of 10 (31-83%) | 6 of 10 (31-83%) |
| 1% | 9 of 10 (60-98%) | 9 of 10 (60-98%) |
| 3% | 10 of 10 (72-100%) | 8 of 10 (49-94%) |

With the low cutoff, almost every planted pair that the search sees also clears the bar. At 0.3% deep, 6 of 10 here
against 2 of 15 (4-38%) in slice 1, where pulsating stars raised the cutoff.

## Suggested test improvements

- **The ratio filter stops at n/m up to 10** (likely; already in the ledger findings from TTS-0091). In this slice 3 of the
  6 signals above the cutoff are ratios with 11 or 19 in them (11x, 2/11, 1/19 of the pair's own period;
  [`data/signals.csv`](data/signals.csv)). All three were explained by hand, so no harm was done here, but they cost
  checking time. Cost of widening the filter (how many real second-pair periods would then be thrown away by chance)
  is not measured. Numbers added to the existing ledger line.

## Files

- `data/targets.csv` the 103-pair queue list; `data/searched.csv` this slice (35); `data/not_yet_searched.csv` the other 68.
- `data/search_real.jsonl.gz`, `data/search_null.jsonl.gz` search peaks; `data/triage.jsonl.gz` vetting rows;
  `data/signals.csv`; `data/cutoffs.json`; `data/inject.jsonl`, `data/inject_summary.json`; `data/known_answer.json`;
  `data/catalogues.csv`; `numbers.json`.
- Verdicts table runs `2026-12-01_doubly-eclipsing-north-cvz-s2_3a9469` (real) and `..._2090e6` (upside-down),
  tests `search.screened` and `deb.second_period`.
- The scripts ran from one work folder: s02 (real and null, 2 workers each) with s03 and k01 alongside, stopped after
  18 minutes and trimmed to the stars finished in both directions; then s04 with s05 (30 fakes) alongside, s06, s07, s08.
  To regenerate the light curves, run s02 again: it reads them through `lccache`.
