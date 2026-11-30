# TTS-0086: doubly eclipsing systems in the northern continuous-viewing zone (slice 1, 104 brightest pairs)

**Result: clean negative.** None of the 93 eclipsing pairs we could measure shows a new second set of eclipses
above the cutoff from the upside-down copy of the search. One star cleared the cutoff, TIC 420114772, and its
signal is not new: every period that passed is a simple fraction (7/5, 8/5, 9/5, 11/5, 13/5) of 0.2416 days, a
period NASA's own pipeline already lists about 25 times for this star. 11 of the 104 pairs could not be measured.
A known four-star system outside the slice (TGV-87) was searched the same way as a check, and its second pair was found strongly.

Run 30 Nov 2026 by Claude (model `claude-opus-5-5`) for Derek, as a hunt that uses neither of the two tests being
fixed that day (the flatness test G1_oot and the single-dip cutoffs). First slice of the north-pole list. The scripts
and frozen rules are the ones from the south-pole slices [TTS-0075](../TTS-0075/), [TTS-0079](../TTS-0079/) and
[TTS-0083](../TTS-0083/).

## In plain words

An eclipsing pair is two stars that pass in front of each other, so their light dips on a regular beat. Sometimes
the light also holds a second beat with an unrelated period. That usually means a second eclipsing pair sits in the
same spot: either a true four-star system (two pairs orbiting each other) or a separate star that just lines up on
the sky. We took each pair's known eclipses out of its light curve and searched what was left for a second regular
dip. We did exactly the same on an upside-down copy, which can't hold real dips, to learn how strong noise and
ordinary brightness waves can look.

## The sample

- The 104 brightest of the 207 TESS eclipsing-binary catalogue pairs (Prša et al. 2022) within 18° of the north
  ecliptic pole, the north-CVZ list of [TTS-0060](../TTS-0060/data/targets.csv) (column names changed to match the
  south slices; one duplicate row dropped): [`data/targets.csv`](data/targets.csv), TESS magnitude 3.4-10.4,
  ecliptic latitude 72.4-88.0°. The other 103 (T 10.4-16.5) are in
  [`data/not_yet_searched.csv`](data/not_yet_searched.csv) for slice 2.
- None had a `deb.second_period` row in the verdicts table before the run (0 of 104).
- None is in Kostov et al. (2022)'s list of 97 TESS quadruple-star candidates (VizieR J/ApJS/259/66, the copy in
  [TTS-0075](../TTS-0075/data/kostov2022.tsv)). One of them, TGV-87 (TIC 441794509), is in the north list's
  remainder; we used it as a known answer (below).

## Method (unchanged from TTS-0075 / 0079 / 0083, decided before looking)

1. TESS light curves from the shared cache. Fold at the catalogue period, divide by the folded median shape, drop the
   catalogue eclipse windows (1.5 times their width) ([`scripts/s02_search.py`](scripts/s02_search.py)).
2. The toolkit's periodic search (0.3-40 days) on what is left, and the same on the upside-down copy.
3. Periods within 0.3% of a ratio n/m (n, m up to 10) of the pair's period are dropped. The rest, above the frozen
   floor (`periodic_gates_v6` G0_stat), go through the frozen v6 tests that apply to a second pair (depth, S/N,
   single event, depth consistency, two seasons, spin, spot echo). Odd/even, secondary-eclipse and flatness tests
   are left out on purpose, because a second pair of stars is expected to fail them
   ([`scripts/s04_triage.py`](scripts/s04_triage.py)). So the flatness test being fixed that day plays no part.
4. Cutoffs from the upside-down run with `pipeline.null_cutoffs`, copies handled by `pipeline.candidate_rows`, for
   both runs ([`scripts/s06_analyse.py`](scripts/s06_analyse.py)).
5. Catalogue checks for all 104 stars: TOI/CTOI/SPOC TCE periods, VSX and Gaia DR3 eclipsing binaries within 120″
   ([`data/catalogues.csv`](data/catalogues.csv); list dates in [`data/catalogue_fetched.json`](data/catalogue_fetched.json):
   TOI list fetched 2026-11-29 05:59 UTC, SPOC TCE file dated 2026-11-26). Every look-up answered, with no outages.
6. New in this slice: a known-answer check ([`scripts/k01_known.py`](scripts/k01_known.py)). TGV-87 (TIC 441794509, T 12.2)
   is a quadruple-star candidate in Kostov et al. (2022): pair A at 4.6686 d (3.0% deep), pair B at 14.79 d. The
   catalogue lists it at 14.8175 d (pair B). With pair B's eclipses removed, the search must find pair A.

The scripts are the same as TTS-0083's, with only the paths, the sample name and the fake-signal seed (86) changed.
`s04_triage.py` ran in two parts: it started while the last searches finished, and the 7 records it missed were
vetted in a second part. That gave one row per star and run, 186 in all. `s08_numbers.py` recomputes every number
below from the run's files into [`numbers.json`](numbers.json).

## Results

| Step | Real | Upside-down |
|---|---|---|
| Stars searched | 104 (93 measured, 11 not measured) | 104 (93 measured) |
| Signals vetted (not a ratio of the pair's period, above the floor) | 93 on 39 stars | see `data/triage.jsonl.gz` |
| Passed every test | 39 (on 15 stars) | 33 (on 15 stars) |
| Above the upside-down cutoff | 5, all on TIC 420114772 | |

**Cutoffs** (the highest upside-down signal that passed every test): **171.9** per season and **412.9** for all
data. The all-data cutoff was set by TIC 420114772 itself (its upside-down copy also shows the 0.338 d signal), and the per-season cutoff by TIC 255921197 at 0.4271 d. These
cutoffs are much higher than in the south slices (72.1 all-data in TTS-0083). This sample is bright, and several
stars carry strong short brightness waves at 0.3-0.6 days (TIC 420114772, 233195058, 255921197) that look just as
strong upside down. That costs sensitivity (see below).

**The one star above the cutoff:**

- **TIC 420114772** (T 10.0; about 7,000 K and 1.7 times the Sun's size per Fetherolf et al. 2023; catalogue pair period 3.235 d).
  Five periods passed: 0.3382, 0.3865, 0.4349, 0.5315 and 0.6281 d, scores 670-1,563, "dips" 0.4-0.5 h long and
  about 0.1% deep. They are exactly 7/5, 8/5, 9/5, 11/5 and 13/5 of **0.24159 d**, below the 0.3 d edge of our search. NASA's
  SPOC pipeline already lists 26 detections at 0.2415-0.2416 d for this star (and one at 0.43485 d), so this is
  not a new period. Papers pointing at the star ([`data/literature/TIC420114772/`](data/literature/TIC420114772/),
  `tools/literature.py`, 30 Nov 2026 00:25 UTC; SIMBAD timed out, so that part is not measured): it has a 0.0483 d
  (20.7 cycles per day) brightness wave of 0.17% in Fetherolf et al. (2023, J/ApJS/268/4), the beat of a pulsating star
  of this temperature. It is in Dholakia et al. (2025)'s catalogue of pulsating stars whose beat drifts because they
  orbit a companion (2025MNRAS.536.2313D). It is classed "EA" in Gao et al. (2025, J/ApJS/276/57). This run does not
  settle whether 0.2416 d is pulsation or a second pair. Not a detection; queued as a low-value check.

**Strongest real signals below the cutoff:** TIC 233195058 at 0.3397 d (score 158; again 7/5 of a 0.24266 d period
SPOC already detects many times), TIC 255921197 at 0.3203 d (score 147; SPOC TCEs at 0.4444 d) and TIC 359676320 at
2.7368 d (score 143). Below the cutoff, so not detections.

**A known planet recovered in passing:** TIC 269701147 is **HD 191939**, a known multi-planet star that the
eclipsing-binary catalogue lists as a pair at 8.880 d (the period of its planet b). With those dips removed, the
search found 28.580 d (score 119) at the period of its planet c, and that signal passed every test. It is below the
all-data cutoff, so this search would not have reported it on its own.

**Not measured (11):** too little data left after the pair's eclipses were removed and the light curve cleaned.
Recorded as `unmeasured` in the verdicts table.

## Known-answer check: TGV-87

[`data/known_answer.json`](data/known_answer.json): the real search found **4.6687 d at a score of 544**, the strongest peak,
above this slice's all-data cutoff of 412.9. The upside-down copy has nothing near 4.67 d above the floor (its
strongest peak scores 35.5, at 0.333 d). So a known second pair of this depth is found. TGV-87 is not in the slice, so this
check does not change the slice's numbers.

## How much could this search find?

45 planted second pairs (box-shaped dips 2-5 h long, 0.3%, 1% or 3% of the light, period 0.5-30 d) were put into the
real light curves of measured sample stars before the pair's own eclipses were removed. They are seeded
([`scripts/s05_inject.py`](scripts/s05_inject.py)). This is the search stage only (the tests are not applied, so
these are upper limits). The 95% ranges are Wilson intervals; with 15 per depth they are wide.

| Depth | Found above the floor | Above the all-data cutoff (412.9) | Above the per-season cutoff (171.9) |
|---|---|---|---|
| 0.3% | 15 of 15 (80-100%) | 2 of 15 (4-38%) | 8 of 15 (30-75%) |
| 1% | 12 of 15 (55-93%) | 4 of 15 (11-52%) | 4 of 15 (11-52%) |
| 3% | 13 of 15 (62-96%) | 4 of 15 (11-52%) | 5 of 15 (15-58%) |

The search sees most planted pairs, but the high cutoffs set by brightness waves throw most of them away. At 0.3% deep,
2 of 15 cleared the all-data cutoff here against 11 of 15 in TTS-0083. Those ranges (4-38% and 48-89%) do not
overlap. This slice can only rule out strong second pairs.

## Suggested test improvements

- **Brightness waves set the cutoff in bright samples** (likely). In this slice, 3 of the 15 upside-down stars that
  pass every test carry 0.3-0.6 d waves. Two of them set the cutoffs. Those cutoffs are 412.9 all-data and 171.9 per season, against
  72.1 and 23.3 in TTS-0083. Planted 0.3% second pairs above the all-data cutoff: 2/15 (4-38%) here against 11/15
  (48-89%) there ([`data/inject_summary.json`](data/inject_summary.json), TTS-0083 `data/inject_summary.json`).
  The obvious fix is to fit out and remove the strongest brightness waves before the residual search. The ledger
  already has a pulsation pre-whitening idea for A/F-star planet hunts. Apply it identically to the real and
  upside-down copies, and score it on the planted pairs. Its cost in extra upside-down passes is not measured here.
  This is a search change, so it needs a testing-flow PR. Copied to the ledger findings.

## Files

- `data/targets.csv` this slice; `data/not_yet_searched.csv` the other 103 north-CVZ pairs (slice 2, queued).
- `data/search_real.jsonl.gz`, `data/search_null.jsonl.gz` search peaks; `data/triage.jsonl.gz` vetting rows;
  `data/signals.csv`; `data/cutoffs.json`; `data/inject.jsonl`, `data/inject_summary.json`; `data/known_answer.json`;
  `data/catalogues.csv`; `data/literature/`; `numbers.json`.
- Verdicts table runs `2026-11-30_doubly-eclipsing-north-cvz-s1_955651` (real) and `..._c5eafb` (upside-down),
  tests `search.screened` and `deb.second_period`.
- The scripts ran from one work folder in this order: s02 (real and null) with s03 alongside, then s04 (two parts) with
  s05 (45 fakes, NPROC=2) alongside, k01, s06, s07, s08. To regenerate the light curves, run s02 again: it reads them
  through `lccache`.
