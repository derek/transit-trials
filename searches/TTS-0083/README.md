# TTS-0083: doubly eclipsing systems in the southern continuous-viewing zone (slice 3, last 100 pairs)

**Result: clean negative.** None of the 93 eclipsing pairs we could measure shows a new second set of eclipses
above the cutoff from the upside-down copy of the search. Two signals cleared the cutoff, and both are already
known: one is the known planet TOI-1232.01 (on a star whose catalogue "pair" looks like a neighbour's light), and
one is a second period that NASA's own pipeline already detects many times. 7 of the 100 pairs could not be measured.

Run 29 Nov 2026 by Claude (model `claude-opus-5-5`) for Derek, as a scheduled discovery search. Third and last slice
of the list started in [TTS-0075](../TTS-0075/) and continued in [TTS-0079](../TTS-0079/), with the same scripts
and the same frozen rules.

## In plain words

An eclipsing pair is two stars that pass in front of each other, so the light dips on a regular beat. Sometimes two
such pairs sit together (four stars), or one pair has a third star or planet that also passes in front. Then the
light curve carries two beats at once. We took each pair's known eclipses out of its light curve and searched what
was left for a second regular dip, and did exactly the same on an upside-down copy to learn how strong noise alone
can look.

## The sample

- The last 100 pairs of the TESS eclipsing-binary catalogue (Prša et al. 2022) within 18° of the south ecliptic
  pole that TTS-0075 and TTS-0079 had not searched ([TTS-0079 `data/not_yet_searched.csv`](../TTS-0079/data/not_yet_searched.csv),
  copied here as [`data/targets.csv`](data/targets.csv); TESS magnitude 11.3-15.2). This finishes the 280-pair list.
- None had been tested for a second eclipse period before (verdicts table, `deb.second_period`, checked before the
  run: 0 of 100), and none is in Kostov et al. (2022)'s list of 97 TESS quadruple-star candidates (checked for all
  280 in TTS-0075).

## Method (unchanged from TTS-0075 / TTS-0079, decided before looking)

1. TESS-SPOC full-frame light curves from the shared cache. Fold at the catalogue period, divide by the folded
   median shape, drop the catalogue eclipse windows (1.5 times their width) ([`scripts/s02_search.py`](scripts/s02_search.py)).
2. The toolkit's periodic search (0.3-40 days) on what is left, and the same on the upside-down copy.
3. Periods within 0.3% of a ratio n/m (n, m up to 10) of the pair's period are dropped. The rest above the frozen
   floor (`periodic_gates_v6` G0_stat) were vetted with the frozen v6 gates that apply to a second pair (depth, S/N,
   single event, depth consistency, two seasons, spin, spot echo); odd/even, secondary-eclipse and flatness gates are
   left out on purpose ([`scripts/s04_triage.py`](scripts/s04_triage.py)).
4. Cutoffs from the upside-down run with `pipeline.null_cutoffs`, copies handled by `pipeline.candidate_rows`, for
   both runs ([`scripts/s06_analyse.py`](scripts/s06_analyse.py)).
5. Catalogue checks for all 100 stars (TOI/CTOI/SPOC TCE periods, VSX and Gaia DR3 eclipsing binaries within 120″;
   [`data/catalogues.csv`](data/catalogues.csv), list dates in [`data/catalogue_fetched.json`](data/catalogue_fetched.json):
   TOI list fetched 2026-11-29 05:59 UTC). No outages.

Only changes to the scripts (none touch the search or vetting code): `s04_triage.py` can run in parts and append
(it was started on the stars already searched while the search finished; the two parts were merged, one row per
star and run, into `triage.jsonl`), the fake-signal seed is 83, and `s08_numbers.py` recomputes every number below
from the run's files into [`numbers.json`](numbers.json).

## Results

| Step | Real | Upside-down |
|---|---|---|
| Stars searched | 100 (93 measured, 7 not measured) | 100 (93 measured) |
| Signals vetted (not a ratio of the pair's period, above the floor) | 89 on 43 stars | see `data/triage.jsonl.gz` |
| Passed every gate | 20 | 14 (from 11 stars) |
| Above the upside-down cutoff | 2 | |

**Cutoffs** (highest upside-down signal that passed every gate): 23.32 per season, set by TIC 364395234 at 1.359 d,
and 72.06 for all data, set by TIC 141124793 at 0.5251 d. That star has a known RR Lyrae pulsating star 18″ away
(VSX, Gaia DR3 4651207723373952896, P 0.52507 d), whose light pulses strongly enough to set the cutoff upside down too.

The two real signals above the cutoff:

- **TIC 364395234, 14.254 d (score 222, 0.65% deep, 4.0 h).** This is the known planet TOI-1232.01 (14.25456 d;
  TESS and follow-up working-group disposition "confirmed planet") with many SPOC detections. The catalogue pair's
  1.37575 d eclipses match Gaia DR3 eclipsing binary 5289147741358156928 (G 14.7), 13″ away, so the "pair" is most
  likely a neighbour's light leaking into the aperture. Not new.
- **TIC 278956474, 2.8372 d (score 246, 1.6% deep, 2.4 h)** on a pair with period 5.488 d (VSX ASASSN-V
  J064541.25-570817.1, type EA). NASA's SPOC pipeline already lists about 26 detections at 2.8365-2.8377 d and more
  at 5.674 d (twice it), so the second period is already found by NASA. Whether it is a published second pair, or
  light from a neighbour, is not settled in this run; not a new detection. Worth a literature look in a later run
  (queued in the ledger).

**Strongest real signals below the cutoff:** TIC 141124793 at 0.5251 d (score 67.6) is the neighbouring RR Lyrae
star above; TIC 287328866 at 0.4808 d (score 66.9) has SPOC TCEs at 0.48083-0.48128 d already. Below the cutoff,
so not detections.

**Not measured (7):** too little data left after the pair's eclipses were removed. Recorded as `unmeasured`.

## How much could this search find?

45 planted second pairs (box-shaped dips 2-5 h long, 0.3%, 1% or 3% of the light, period 0.5-30 d) put into real
light curves of measured sample stars (the first 48 searched) before the pair's own eclipses were removed; seeded
([`scripts/s05_inject.py`](scripts/s05_inject.py)). Search stage only (gates not applied, so these are upper limits).
95% ranges are Wilson intervals; with 15 per depth they are wide.

| Depth | Above the all-data cutoff (72.1) | Above the per-season cutoff (23.3) |
|---|---|---|
| 0.3% | 11 of 15 (48-89%) | 14 of 15 (70-99%) |
| 1% | 14 of 15 (70-99%) | 15 of 15 (80-100%) |
| 3% | 12 of 15 (55-93%) | 13 of 15 (62-96%) |

Recovery is higher than in slice 2 (0.3%: 5/15 above the all-data cutoff there), but the ranges overlap at these
sample sizes, so this is not called a difference. These stars are fainter with fewer catalogue sectors (median 5.5), and the
per-season cutoff here is lower.

## Files

- `data/targets.csv` this slice (the whole remainder; nothing left to queue).
- `data/search_real.jsonl.gz`, `data/search_null.jsonl.gz` search peaks; `data/triage.jsonl.gz` vetting rows;
  `data/signals.csv`; `data/cutoffs.json`; `data/inject.jsonl`, `data/inject_summary.json`; `numbers.json`.
- Verdicts table runs `2026-11-29_doubly-eclipsing-south-cvz-s3_1ccdf9` (real) and `..._d0bbd1` (upside-down),
  tests `search.screened` and `deb.second_period`.
- Scripts run in order s02 (real, null) and s03 together, s05 (45, early, NPROC=1), s04 (two parts), s06, s07, s08
  from one work folder.
