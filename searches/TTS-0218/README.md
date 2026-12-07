# TTS-0218: re-run of old flatness-only discards on DIPLO 0.9.0 (subgiants, young stars, hot stars in the north)

**Result: no candidate. 18 of the 20 old signals were found again and all 18 still fail; the other 2 were not
measured.** 17 of the 18 still fail the flatness test (the light between dips is not flat, mostly because these stars
pulse). The 18th, a tiny 89 parts-per-million dip every 1.247 days on TIC 150390490, now passes every cheap test, but it
is not on that star: it is light from a known eclipsing pair of stars 99 arcseconds away (ASASSN-V J062554.07-643339.7,
period 1.2469 days), and NASA's own pipeline already placed the dip 98.7 arcseconds off the star. Run 6 Dec 2026,
2:38-3:20 PM Pacific, hourly run (re-run slot).

## What this was
Four November hunts threw out 20 signals on 19 stars whose **only** failed test was the flatness test `G1_oot`:
slightly swollen older stars in the southern all-year TESS field (TTS-0076, 1 signal), young stars in moving groups
(TTS-0077, 3 signals) and hot A/F stars in the northern all-year field (TTS-0078 and TTS-0082, 16 signals). DIPLO 0.8.0
(`periodic_gates_v10`) made that test less strict (the leftovers between dips may now be up to 10% of the dip, not 3%)
because it was throwing out real planets. This is the third slice of the ledger list "Re-runs on the new DIPLO"
(`/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv`; slice: `data/old_signals.csv`). The pinned DIPLO
is now 0.9.0; its cheap tests are still `periodic_gates_v10` (0.9.0 changed only a deep test, the star's size).

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`): all 19 stars are "unlisted" (no TOI, CTOI, known planet,
  Gaia DR4 candidate list, eclipsing-pair list or SIMBAD planet/eclipsing type within 5 arcsec). 18 of 19 are NASA SPOC
  automatic detections (TCEs, a note only, not a list); TIC 394137224 is a VSX spotted (rotating) star. Which copy
  answered: `data/prefilter_sources.json` and the `copies_used` column (TIC positions VizieR Harvard, Gaia Heidelberg,
  SIMBAD Harvard).
- Search from scratch, 0.5-400 days, on the pinned DIPLO 0.9.0 (`scripts/srch.py`, copied from TTS-0215), on each
  light curve and on the same light curve turned upside down. TESS-SPOC light curves through `lccache` (shared cache,
  MAST).
- Cheap vetting tests `periodic_gates_v10` on every peak, real and upside-down alike (`scripts/triage.py`); cutoff from
  the upside-down run (`pipeline.null_cutoffs`, `scripts/analyse.py`), never below the frozen one. Gaia: ESA's quick
  query service answered HTTP 503 during vetting and `lccache` used ESA's queued service instead (same Gaia DR3 data).
- Old vs new for each old signal: `scripts/record_rerun.py` -> `data/old_vs_new.csv`.
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2218) in these stars' own light curves
  (`scripts/inject_run.py`; `scripts/fakes.py` -> `data/fakes.json`; `scripts/fakes_tmag.py` -> `data/fakes_by_tmag.json`).
- The one signal that passed the cheap tests: SPOC's difference-image offsets from the bulk TCE files
  (`transit.known`), and VSX and the TESS eclipsing-pair catalogue within 130 arcsec (VizieR Harvard) -> `data/lead_150390490.json`.
  DIPLO's deep tests were started on it (`scripts/deep_lead.py`, no TRICERATOPS) and stopped once the neighbour
  was found; no deep-test result is reported.
- The scripts ran in a scratch folder that is not kept; its outputs are here gzipped (`data/search*.jsonl.gz`,
  `data/triage*.jsonl.gz`, `data/inject.jsonl`).

## Old vs new, signal by signal (`data/old_vs_new.csv`)
Flatness value: must be under 3 (or its red-noise version under 3 with leftovers under 10% of the dip on v10).
"NASA list" = SPOC TCE at the same period (the `G0b_tce` test).

| Star | Old search | Period (d) | Old flatness | New flatness | New failed tests |
|---|---|---|---|---|---|
| TIC 150390490 | TTS-0076 | 1.24694 | 3.4 | 2.7, passes | NASA list only; **dip comes from an eclipsing pair 99 arcsec away** (below) |
| TIC 145923579 | TTS-0077 | 0.62662 | 64.0 | 64.0 | flatness, mirror, size, duration |
| TIC 394137224 | TTS-0077 | 82.811 | 44.2 | not found again | unmeasured (no peak near 82.8 d; strongest peaks 17.1 and 8.0 d, SDE under 11) |
| TIC 1698462156 | TTS-0077 | 0.69641 | 10.6 | 6.8 | flatness, mirror, single dip, size, duration |
| TIC 219751969 | TTS-0078 | 0.57590 | 593.7 | 593.7 | NASA list, flatness, mirror |
| TIC 219751969 | TTS-0078 | 0.74044 | 457.6 | 452.7 | NASA list, flatness, mirror |
| TIC 219788862 | TTS-0078 | 0.50013 | 72.3 | 79.5 | NASA list, flatness, mirror |
| TIC 219861551 | TTS-0078 | 0.59339 | 810.4 | 810.4 | NASA list, flatness, mirror |
| TIC 219871477 | TTS-0078 | 0.60068 | 125.1 | 114.6 | NASA list, flatness, mirror |
| TIC 229954300 | TTS-0078 | 0.90168 | 246.0 | 458.8 | NASA list, second dip, flatness, mirror, depth consistency |
| TIC 233051005 | TTS-0078 | 1.38454 | 340.0 | 340.0 | NASA list, flatness, mirror |
| TIC 233093355 | TTS-0078 | 0.51804 | 53.4 | 54.9 | NASA list, flatness, mirror |
| TIC 233712251 | TTS-0078 | 0.50094 | 246.7 | 246.7 | NASA list, flatness |
| TIC 236766358 | TTS-0078 | 0.71946 | 186.2 | 474.7 | NASA list, second dip, flatness, mirror |
| TIC 258773721 | TTS-0078 | 0.58785 | 535.6 | 535.6 | NASA list, flatness, mirror |
| TIC 441804114 | TTS-0078 | 0.52069 | 41.7 | 46.8 | NASA list, flatness, mirror |
| TIC 230133460 | TTS-0082 | 0.72148 | 9.7 | 9.7 | NASA list, flatness, mirror |
| TIC 233127429 | TTS-0082 | 0.62458 | 59.7 | not vetted | unmeasured (peak found again at 0.6246 d, SDE 15.5, but not among the peaks the vetting step picked) |
| TIC 256298427 | TTS-0082 | 0.67852 | 48.6 | 48.6 | NASA list, flatness, mirror |
| TIC 258870043 | TTS-0082 | 0.98363 | 31.9 | 31.9 | NASA list, flatness, mirror |

Most of these are hot stars that pulse every half day or so: the "dip" is one side of a smooth wave, which is why the
flatness and mirror tests fail with values tens to hundreds of times the limit. The 10% bar of 0.8.0 is irrelevant here.

### TIC 150390490: a neighbour's eclipses (`data/lead_150390490.json`)
TIC 150390490 is a bright (TESS magnitude 8.3), slightly evolved F star (1.76 solar radii). Its 1.24694-day dip is
89 ppm deep, which on this star would be about 1.8 Earth radii, and it now passes every cheap test (flatness 2.7) except
"already a NASA detection". It is not on the TOI list, and the reason is clear: in all 7 SPOC detections at this period
(sectors 1 to 96) NASA's difference image puts the dip **98.7 +- 2.5 arcsec** from the star. 99.4 arcsec away sits
ASASSN-V J062554.07-643339.7 (TIC 150361911, TESS magnitude 12.2), listed in VSX as an eclipsing pair with period
1.2469 days and in the TESS eclipsing-pair catalogue (Prsa et al. 2022) at twice that, 2.4939 days. A 12th-magnitude
pair eclipsing by a few percent, leaking a little light into the target's pixels, gives a dip of this size. **Ruled out
(neighbour's eclipses).** A side note: the target's Gaia DR3 RUWE is 10.6, a sign it is itself a close pair of stars;
that does not change this verdict.

## Upside-down run and cutoff (`data/numbers.json`)
213 upside-down peaks and 207 real peaks were vetted. **No upside-down signal passed every other test** (0 of 213, 95%
range under 2%), so the cutoffs stay at the frozen values (12.0 per season, 14.86 all data). Above them: 54 real signals
on 17 stars; 28 match a NASA detection (14 stars) and the other 26 (9 stars) all fail a cheap test (first failure:
flatness 16, second dip 5, signal-to-noise 3, odd/even 2). None of them fails only the flatness test on v10, and none
passes every cheap test.

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 17 of 40 (43%, 95% range 29-58%); passed every cheap test too: 9 of 40 (12-38%).
  Of the 17 found, 3 failed the flatness test first (18%, 6-41%), 2 the second-dip test, 2 the seasons test, 1 the mirror test.
- By brightness (TESS magnitude): 5.5-6.0: 2 of 5; 6.0-6.5: 0 of 2; 6.5-7.0: 1 of 4; 7.0-7.5: 0 of 3; 7.5-8.0: 7 of 10;
  8.0-8.5: 7 of 12; 10.0-10.5: 0 of 4. These are bright stars, so "too faint" here means "too much pulsing or spot
  noise": small planets are hard to see on them.
- Bins under 1 in 4 are **unmeasured for this search**: TIC 233093355, TIC 229954300 and TIC 394137224.
  TIC 233051005, TIC 233127429 and TIC 219871477 drew no fakes (random choice of star), so their sensitivity is not
  measured either.

## Verdicts table
Runs `2026-12-06_rerun-g1oot-subgiant-young-af-north_590e20` (old signals, new tests; TIC 150390490 gets a
`pixel.host` fail row for the neighbour), `_1ebe8c` (real screening) and `_08d9a0` (upside-down). The old
`vet.oot_chi2` rows of the 8 stars that had a single old signal (TIC 150390490, 219788862, 219871477, 233093355,
441804114, 230133460, 256298427, 258870043) are marked superseded (the 3% bar was replaced as too strict). The other
stars' old rows are left as they were: `vd.supersede` can pick only a whole star in a run, and on those stars it would
also hide other signals' rows. TRICERATOPS: not needed (nothing survived).

## Hunch
Hunch: none this run. The one signal that passed was already explained by NASA's own centroid measurement, which is a
lesson for the tests (below), not a hunch about the sky.

## Suggested test improvements
- **Use NASA's centroid offset as a cheap test (hunch).** DIPLO already reads SPOC's difference-image offset
  (`tce_dicco_msky`) for every TCE but no cheap test uses it, so a signal that NASA had already placed 98.7 +- 2.5
  arcsec off the star (39 standard errors) passed every cheap test here and needed a manual look-up to rule out. Evidence:
  1 of 1 signal in this run that passed the cheap tests (`data/lead_150390490.json`); one star, so a hunch. Cost: none
  measured on upside-down data (0 of 213 upside-down peaks passed the other tests, so there is nothing for it to wrongly
  remove here); it could only act on stars that have a TCE at the same period. The pixel test in the deep tier would
  probably have caught it too, at a few minutes per star.
- Flatness: no new weakness. 3 of 17 found fakes still fail flatness first (6-41%), within the range of earlier
  re-runs (TTS-0215: 4 of 24).
