# TTS-0079: doubly eclipsing systems in the southern continuous-viewing zone (slice 2, 100 pairs)

**Result: clean negative.** None of the 94 eclipsing pairs we could measure shows a second, unrelated set of
eclipses above the cutoff from the upside-down copy of the search. Two signals did clear it, and both are
explained: one is NASA's known TESS candidate TOI-1229.01 on a star whose catalogue eclipse period is wrong, and
one is left-over shape from the pair's own eclipses (it sits near one third of the pair's period and shows up just
as strongly in the upside-down copy). 6 of the 100 pairs could not be measured.

Run 29 Nov 2026 by Claude (model `claude-opus-5-5`) for Derek, as a scheduled discovery search. Second slice of
[TTS-0075](../TTS-0075/), with the same scripts and the same frozen rules.

## In plain words

An eclipsing pair is two stars that pass in front of each other, so the light dips on a regular beat. Sometimes
two such pairs sit together (four stars), or one pair has a third star or planet that also passes in front. Then
the light curve carries two beats at once. These "doubly eclipsing" systems are rare and useful, because the two
beats let astronomers weigh all the stars. We took the pair's known eclipses out of each light curve and searched
what was left for a second regular dip.

## The sample

- The 200 pairs that TTS-0075 left for later (TESS eclipsing-binary catalogue, Prša et al. 2022, within 18° of
  the south ecliptic pole; [TTS-0075 `data/not_yet_searched.csv`](../TTS-0075/data/not_yet_searched.csv)).
- **Slice cut to fit the time box:** the search ran about twice as slow as planned (about 6 stars a minute across
  both runs), so it was stopped after 100 stars had finished in **both** the real and the upside-down run. This
  slice is exactly those 100 (TESS magnitude 10.13-11.29; [`data/targets.csv`](data/targets.csv)). The other 100
  are in [`data/not_yet_searched.csv`](data/not_yet_searched.csv) and go back in the queue. Six more stars had
  finished in the upside-down run only; they were dropped so both runs cover the same stars.
- None of these stars had been tested for a second eclipse period before (verdicts table, `deb.second_period`),
  and none is in Kostov et al. (2022)'s list of 97 TESS quadruple-star candidates (checked for all 280 in TTS-0075).

## Method (unchanged from TTS-0075, decided before looking)

1. TESS-SPOC full-frame light curves from the shared cache. Fold at the catalogue period, divide by the folded
   median shape, drop the catalogue eclipse windows (1.5 times their width) ([`scripts/s02_search.py`](scripts/s02_search.py)).
2. The toolkit's periodic search (0.3-40 days) on what is left, and the same on the upside-down copy.
3. Periods within 0.3% of a ratio n/m (n, m up to 10) of the pair's period are dropped. The rest above the frozen
   floor (`periodic_gates_v6` G0_stat) were vetted with the frozen v6 gates that apply to a second pair (depth,
   S/N, single event, depth consistency, two seasons, spin, spot echo); odd/even, secondary-eclipse and flatness
   gates are left out on purpose ([`scripts/s04_triage.py`](scripts/s04_triage.py)).
4. Cutoffs from the upside-down run with `pipeline.null_cutoffs`, copies handled by `pipeline.candidate_rows`,
   for both runs ([`scripts/s06_analyse.py`](scripts/s06_analyse.py)).
5. Catalogue checks for all 200 stars of the remainder (TOI/CTOI/SPOC TCE periods, VSX and Gaia DR3 eclipsing
   binaries within 120″; [`data/catalogues.csv`](data/catalogues.csv), list dates in
   [`data/catalogue_fetched.json`](data/catalogue_fetched.json)). No outages.

Only change to the scripts: `s05_inject.py` takes its worker count and its list of measured stars from
environment variables, so the fake-signal test could start on the first 48 measured stars while the search was
still running (all 45 fakes landed on stars in the final slice). The search and vetting code is unchanged.

## Results

| Step | Real | Upside-down |
|---|---|---|
| Stars searched | 100 (94 measured, 6 not measured) | 100 (94 measured) |
| Signals vetted (not a ratio of the pair's period, above the floor) | 71 on 39 stars | see `data/triage.jsonl.gz` |
| Passed every gate | 23 | 18 (from 14 stars) |
| Above the upside-down cutoff | 2 | |

**Cutoffs** (highest upside-down signal that passed every gate): 43.64 per season, set by TIC 349832824 at
0.3455 d, and 71.71 for all data, set by TIC 300932479 at 0.4463 d. Both are higher than slice 1's (39.87 and
64.83): each slice sets its own from its own upside-down run, as the rules ask.

The two real signals above the cutoff:

- **TIC 140760434, 31.81 d (score 254, 0.8% deep, 11.6 h).** This is NASA's TESS candidate TOI-1229.01
  (31.8132 d; status "ambiguous planet candidate" at the follow-up working group) with many SPOC detections at
  the same period. The eclipse catalogue lists the star at 30.977 d, which is not its signal. So the "second"
  period is the star's only known one. Not new.
- **TIC 349832824, 0.3455 d (score 78).** The pair's period is 1.04073 d; one third of it is 0.34691 d, 0.4% away
  (just outside the 0.3% ratio window), and NASA's pipeline lists detections at 0.3466-0.3471 d. The upside-down
  copy of the same star has the same 0.3455 d signal (it sets the per-season cutoff). Left-over eclipse shape,
  not dips from another pair. Ruled out.

**Strongest unexplained signal below the cutoff:** TIC 300446210 at 2.7787 d (score 69.2 against 71.7, 0.13%
deep, 2.6 h) on a pair with period 7.866 d. NASA's pipeline already has a detection at 2.7867 d for this star
(SPOC TCE), and its upside-down copy also has signals that pass the gates (3.93 d, 0.71 d). Below the cutoff, so
not a detection; listed so it is not lost.

**Slice 1's leftover, TIC 350622185 at 2.6206 d** (below its cutoff in TTS-0075; the queue asked to look at it):
NASA's pipeline already lists SPOC detections at 2.62049 d for this star ([TTS-0075 `catalogues.csv`](../TTS-0075/data/catalogues.csv)),
so it is not a new period. Whether it is a second pair or a blend from a neighbour (VSX lists a spotted Gaia star
110″ away) is not settled here.

**Not measured (6):** too little data left after the pair's eclipses were removed. Recorded as `unmeasured`.

## How much could this search find?

45 planted second pairs (box-shaped dips 2-5 h long, 0.3%, 1% or 3% of the light, period 0.5-30 d) put into real
light curves of measured sample stars before the pair's own eclipses were removed; seeded
([`scripts/s05_inject.py`](scripts/s05_inject.py)). Search stage only (gates not applied, so these are upper
limits). 95% ranges are Wilson intervals; with 15 per depth they are wide.

| Depth | Above the all-data cutoff (71.7) | Above the per-season cutoff (43.6) |
|---|---|---|
| 0.3% | 5 of 15 (15-58%) | 6 of 15 (20-64%) |
| 1% | 8 of 15 (30-75%) | 10 of 15 (42-85%) |
| 3% | 6 of 15 (20-64%) | 9 of 15 (36-80%) |

Same weakness as slice 1: deep fakes are not found more often, because the toolkit's cleaning step drops points
far below the curve (logged in TTS-0075 and the ledger; a fix needs a testing-flow PR).

## Files

- `data/targets.csv` this slice; `data/not_yet_searched.csv` the other 100.
- `data/search_real.jsonl.gz`, `data/search_null.jsonl.gz` search peaks; `data/triage.jsonl.gz` vetting rows;
  `data/signals.csv`; `data/cutoffs.json`; `data/inject.jsonl`, `data/inject_summary.json`; `numbers.json`
  (every number above, recomputed from these files).
- Verdicts table runs `2026-11-29_doubly-eclipsing-south-cvz-s2_801ccd` (real) and `..._7946df` (upside-down),
  tests `search.screened` and `deb.second_period`.
- Scripts run in order s02 (real, null), s03, s05 (45, early), s04, s06, s07 from one work folder.
