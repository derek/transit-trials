# TTS-0075: doubly eclipsing systems in the southern continuous-viewing zone (slice 1, 80 pairs)

**Result: clean negative.** None of the 63 eclipsing pairs we could measure shows a second, unrelated set of
eclipses above the cutoff from the upside-down copy of the search. Five signals did clear it, and all five are
explained: one is a NASA TESS candidate already known (TOI period 10.090 d) on a star whose catalogue eclipse
period is wrong, and four are a pulsating star's smooth waves, which show up just as strongly in the upside-down
copy. 17 of the 80 pairs could not be measured.

Run 29 Nov 2026 by Claude (model `claude-opus-5-5`) for Derek, as a scheduled discovery search.

## In plain words

An eclipsing pair is two stars that pass in front of each other, so the light dips on a regular beat. Sometimes
two such pairs sit together (four stars), or one pair has a third star or planet that also passes in front. Then
the light curve carries two beats at once: the pair's own eclipses and a second set at a different period. These
"doubly eclipsing" systems are rare and useful, because the two beats let astronomers weigh all the stars.

We took the pair's known eclipses out of each light curve and searched what was left for a second regular dip.

## The sample

- The 280 eclipsing pairs of the TESS eclipsing-binary catalogue (Prša et al. 2022) within 18° of the south
  ecliptic pole (ecliptic latitude below −72°), as used by the round-1 third-star search
  ([TTS-0002](../TTS-0002/), file `cvz_targets.csv`). TESS watches this patch of sky for months every year.
- This slice: the 80 brightest (TESS magnitude 5.2-10.1, median 9 sectors in the catalogue). The other 200 are in
  [`data/not_yet_searched.csv`](data/not_yet_searched.csv) and queued as slice 2.
- No star had been tested for a second eclipse period before (`deb.second_period` is a new test name).
- None of the 280 is in Kostov et al. (2022)'s list of 97 TESS quadruple-star candidates (VizieR J/ApJS/259/66,
  [`data/kostov2022.tsv`](data/kostov2022.tsv)), so the sample holds no known doubly eclipsing system to recover.

## Method (decided before looking at the results)

1. Light curves: TESS-SPOC full-frame light curves from the shared cache (`lccache`, toolkit `data.load`).
2. Fold at the catalogue period, divide by the folded median shape (10-minute phase bins), and drop the
   catalogue eclipse windows (1.5 times their listed width), so timing wobbles there cannot leave fake dips
   ([`scripts/s02_search.py`](scripts/s02_search.py)).
3. The toolkit's periodic search (`periodic.search`, 0.3-40 days) on what is left, and the same on the
   upside-down copy (the toolkit flips it before cleaning, so both are treated the same way).
4. Any period within 0.3% of a ratio n/m (n, m up to 10) of the pair's period is the pair itself and is dropped.
   The rest above the frozen floor (`periodic_gates_v6` G0_stat: 12 / 14.86) were vetted with the toolkit's
   `vet.measure` and the frozen v6 gates that apply to a second eclipsing pair: depth, S/N, no single event too
   strong, consistent depths, two seasons, not the star's spin, not a spot echo
   ([`scripts/s04_triage.py`](scripts/s04_triage.py)). Odd/even, secondary-eclipse and flatness gates were left
   out on purpose: a second pair of stars is expected to fail them.
5. Cutoffs from the upside-down run with `pipeline.null_cutoffs`, copies handled by `pipeline.candidate_rows`,
   for both runs ([`scripts/s06_analyse.py`](scripts/s06_analyse.py)).
6. Cheap catalogue checks for every star: TOI/CTOI/SPOC TCE periods, VSX within 120″, Gaia DR3 eclipsing
   binaries within 120″ ([`data/catalogues.csv`](data/catalogues.csv); list dates in
   [`data/catalogue_fetched.json`](data/catalogue_fetched.json)). No outages (80 of 80 measured on each).

## Results

| Step | Real | Upside-down |
|---|---|---|
| Stars searched | 80 (63 measured, 17 not measured) | 80 (63 measured) |
| Signals vetted (not a ratio of the pair's period, above the floor) | 39 | see `data/triage.jsonl.gz` |
| Passed every gate | 16 | 20 (from 7 stars) |
| Above the upside-down cutoff | 5 | |

**Cutoffs** (highest upside-down signal that passed every gate): 39.87 for the per-season score, 64.83 for the
all-data score. Both are set by TIC 309658221, a pulsating star whose waves score high either way up. Without
it the next highest would be 54.3 (TIC 278861826); we report it but use the rule as written.

The five real signals above the cutoff:

- **TIC 280095254, 10.090 d (score 165).** This is a known TESS candidate (TOI and many SPOC detections at
  10.090 d). The catalogue lists this star as an eclipsing pair at 10.293 d, but folding at 10.293 d shows no
  dip at all (deepest 0.016%), while 10.090 d shows a 0.23% dip. So the catalogue period is wrong, and the
  "second" signal is the star's only known one. Not new.
- **TIC 309658221, 0.307, 0.324, 0.370 and 0.384 d (scores 54-123).** The upside-down copy of the same star
  has signals at exactly 0.3075, 0.324, 0.370 and 0.384 d too. A signal that is as strong upside down is a
  smooth wave (this star pulsates), not dips. Ruled out.

**Strongest unexplained signal below the cutoff:** TIC 350622185 at 2.6206 d (score 39.0 against 39.87; 0.37%
deep, 1 h long) in a near-contact pair with period 1.1686 d. Half its light curve was masked as eclipse windows
and most of the dip points come from the later years. It is below the cutoff, so it is not a detection; it is
listed here so it is not lost.

**Not measured (17):** after the pair's eclipses were removed, too little clean data was left (near-contact pairs
whose eclipse windows cover about half the orbit, or whose shape changes between sectors). They are recorded as
`unmeasured`, never as a pass or fail.

## How much could this search find?

60 planted second pairs (box-shaped dips 2-5 h long, 0.3%, 1% or 3% of the light, period 0.5-30 d, into real
light curves of measured sample stars before the pair's own eclipses were removed; seeded,
[`scripts/s05_inject.py`](scripts/s05_inject.py)). Counted at the search stage only (right period among the
peaks above the cutoff; gates not applied, so these are upper limits). 95% ranges are Wilson intervals.

| Depth | Found above the all-data cutoff (64.8) | Above the per-season cutoff (39.9) |
|---|---|---|
| 0.3% | 9 of 20 (26-66%) | 11 of 20 (34-74%) |
| 1% | 9 of 20 (26-66%) | 12 of 20 (39-78%) |
| 3% | 8 of 20 (22-61%) | 8 of 20 (22-61%) |

Most misses have periods above about 10 days. Deeper fakes were not found more often: the toolkit's cleaning
step drops points more than 20 times the noise below the curve (right for planets, wrong here), so a 3% second
pair on a bright star is mostly thrown away. That is logged as a toolkit issue in docs/PROCESS_GUIDE.md; changing
it needs a testing-flow PR. The high cutoff from one pulsating star also costs sensitivity.

## Files

- `data/targets.csv` sample (catalogue rows); `data/not_yet_searched.csv` the other 200.
- `data/search_real.jsonl.gz`, `data/search_null.jsonl.gz` search peaks; `data/triage.jsonl.gz` vetting rows.
- `data/signals.csv` real signals with gate outcomes; `data/cutoffs.json`; `data/inject.jsonl`,
  `data/inject_summary.json`; `numbers.json` (every number above, recomputed from these files).
- Verdicts table runs `2026-11-29_doubly-eclipsing-south-cvz-s1_f79be9` (real) and `..._7c81e6` (upside-down),
  tests `search.screened` and `deb.second_period`.
- Scripts were run in order s02 (real, null), s03, s04, s05, s06, s07 from one work folder holding `targets.csv`.
  Shared-cache note: the shared look-up folder was over its 0.5 GB cap (0.98 GB, mostly `index/`), so this run set
  `LCCACHE_SHARED_CAP_GB=1.2`; the first attempt's failed rows were discarded and re-run.
