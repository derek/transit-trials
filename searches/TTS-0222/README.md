# TTS-0222: re-run of old flatness-only discards on DIPLO 0.11.0 (young stars in the Pleiades, Taurus and Sco-Cen)

**Result: no candidate. 23 of the 24 old signals were found again and all 23 still fail; the 24th was not measured.**
Every one of the 23 still fails the flatness test (the light between dips is not flat), with values 8 to 235 times
the noise against a limit of 3, so DIPLO 0.8.0's fairer flatness bar makes no difference here: these young stars are
covered in spots and pulse, and the "dips" are parts of those waves. Run 6 Dec 2026, 6:39-7:10 PM Pacific,
hourly run (re-run slot), queue file Q-0004.

## What this was
A 30 November hunt of young stars ([TTS-0087](../TTS-0087/), Pleiades, Taurus and the Scorpius-Centaurus groups) threw
out 24 signals on 17 stars whose **only** failed test was the flatness test `G1_oot`. DIPLO 0.8.0
(`periodic_gates_v10`) made that test less strict (leftovers between dips may now be up to 10% of the dip, not 3%)
because it was throwing out real planets. This is the next slice of the list "Re-runs on the new DIPLO"
(`/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv`; this slice: `data/old_signals.csv`). The pinned
DIPLO is now 0.11.0; its cheap tests are still `periodic_gates_v10` (0.9.0-0.11.0 changed only deep tests: exposure
time and the star's size).

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`): all 17 stars are "unlisted" (no TOI, CTOI, known planet,
  Gaia DR4 candidate list, eclipsing-pair list or SIMBAD planet/eclipsing type within 5 arcsec). Several are NASA SPOC
  automatic detections (a note only) or VSX variable stars (spotted or pulsating), as the `notes` column says. Which copy
  answered: `data/prefilter_sources.json` (TIC positions VizieR Harvard; Gaia DR4 lists Heidelberg and ESA; SIMBAD Harvard).
- Search from scratch, 0.5-400 days, on the pinned DIPLO 0.11.0 (`scripts/srch.py`, copied from TTS-0218), on each
  light curve and on the same light curve turned upside down. TESS-SPOC light curves through `lccache` (shared cache
  first, MAST).
- Cheap vetting tests `periodic_gates_v10` on every peak, real and upside-down alike (`scripts/triage.py`: 203 real and
  177 upside-down peaks); cutoff from the upside-down run (`pipeline.null_cutoffs`, `scripts/analyse.py`), never below
  the frozen one.
- Old vs new for each old signal: `scripts/record_rerun.py` -> `data/old_vs_new.csv`.
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2222) in these stars' own light curves
  (`scripts/inject_run.py`; `scripts/fakes.py` -> `data/fakes.json`; `scripts/fakes_tmag.py` -> `data/fakes_by_tmag.json`).
- The scripts ran in a scratch folder that is not kept; its outputs are here gzipped (`data/search*.jsonl.gz`,
  `data/triage*.jsonl.gz`, `data/inject.jsonl`).

## Old vs new, signal by signal (`data/old_vs_new.csv`)
Flatness value: must be under 3 (or its red-noise version under 3 with leftovers under 10% of the dip on v10).
"NASA list" = SPOC TCE at the same period (the `G0b_tce` test).

| Star | Period (d) | Old flatness | New flatness | New failed tests |
|---|---|---|---|---|
| TIC 5536869 | 1.11346 | 53.3 | 53.3 | flatness, mirror |
| TIC 46533458 | 0.63621 | 20.2 | 20.2 | flatness |
| TIC 61139371 | 0.56179 | 15.1 | 15.1 | NASA list, flatness, mirror |
| TIC 67828699 | 0.77785 | 25.5 | 24.3 | flatness, mirror |
| TIC 122162363 | 23.69188 | 246.7 | not found again | unmeasured (strongest vetted peaks at 122, 147 and 67 d; none within 1% of 23.69 d or its half or double) |
| TIC 125737046 | 0.75598 | 87.4 | 87.4 | NASA list, flatness, mirror |
| TIC 147883533 | 0.69064 | 89.6 | 89.6 | flatness, size, duration |
| TIC 148087359 | 0.58448 | 58.6 | 58.6 | flatness |
| TIC 253085110 | 0.63978 | 137.3 | 168.2 (at 0.64205) | odd/even, flatness |
| TIC 261993378 | 1.54646 | 40.5 | 40.5 | flatness, size, duration |
| TIC 295777692 | 2.69696 | 41.0 | 55.2 (at half, 1.35193) | odd/even, flatness, spin, mirror |
| TIC 304425262 | 0.69794 | 235.5 | 235.5 | NASA list, flatness, mirror, size, duration |
| TIC 304425262 | 2.56071 | 77.6 | 77.6 | flatness, mirror, size, duration |
| TIC 304425262 | 3.02534 | 70.6 | 70.6 | flatness, mirror, size, duration |
| TIC 311380607 | 0.52127 | 31.5 | 31.5 | flatness, mirror, size, duration |
| TIC 311380607 | 0.61605 | 28.5 | 27.5 | flatness, mirror, size, duration |
| TIC 311380607 | 0.70388 | 9.6 | 24.4 (at 0.71065) | NASA list, flatness, mirror, size, duration (matched the same peak as the next row, 1% apart) |
| TIC 311380607 | 0.71065 | 24.4 | 24.4 | NASA list, flatness, mirror, size, duration |
| TIC 346626294 | 0.61506 | 30.3 | 30.3 | flatness, mirror |
| TIC 385509282 | 0.55971 | 38.0 | 38.0 | flatness, mirror |
| TIC 405461432 | 0.83048 | 8.1 | 8.1 | flatness |
| TIC 440681425 | 0.52806 | 50.7 | 50.7 | flatness, mirror |
| TIC 440681425 | 0.64540 | 36.2 | 36.2 | flatness |
| TIC 440681425 | 0.76276 | 34.9 | 34.9 | flatness |

The smallest new flatness value is 8.1, nearly three times the limit, so no setting of the 0.8.0 "10% of the dip" bar
was close to letting any of these through. Most are periods under a day with depths of 50-1,500 parts per million on
stars a few tens of millions of years old: the shape of fast spot rotation and pulsation, not of a planet crossing.

## The rest of the new search (`data/numbers.json`)
- No upside-down signal passed the other cheap tests (0 of 177 upside-down peaks), so the cutoffs stayed at the frozen
  12.0 (per-season score) and 14.86 (all-data score).
- 66 real signals on 14 stars scored above the cutoff; 15 of them match a NASA automatic detection. Of the 51 others,
  **none passed every cheap test** (first failed test: flatness 34, second dip 11, odd/even 5, too weak once measured 1).
  Five of them fail only the flatness test even on v10 (the five listed in `still_g1oot_only_on_v10`, flatness 8-168).
- TIC 122162363 (HR Lup, a VSX SX Arietis variable) is dominated by long, deep variations (a 146.5-day peak 37,000 ppm
  deep fails odd/even); its old 23.7-day signal is not among the new peaks: **unmeasured**, not cleared.

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 11 of 40 (28%, 95% range 16-43%); passed every cheap test too: 2 of 40 (5%, 1-17%).
  Of the 11 found, 5 failed the flatness test first (45%, 21-72%) and 4 the size test (fakes of 2-3 Earth radii on hot,
  large stars, where the fitted size comes out too big); both that passed were on TIC 46533458.
- By brightness (TESS magnitude) the bins hold only 1 to 12 fakes each, and on these bright, restless stars "too faint"
  really means "too much spot or pulsation noise". Bins where under 1 in 4 came back are **unmeasured for this search**:
  TIC 122162363, 125737046, 147883533, 148087359, 253085110, 295777692 and 405461432. TIC 261993378 and 385509282 drew
  no fakes (random choice of star), so their sensitivity is not measured either. So "nothing found" holds, weakly, for
  the other 8 stars only, and says little about planets smaller than about 3 Earth radii.

## Verdicts table
Runs `2026-12-07_rerun-g1oot-young-moving-groups-s2_fa9125` (old signals, new tests), `_c6b3f8` (real screening) and
`_fb3eda` (upside-down). The screening was first recorded by mistake under the previous re-run's sample name
(`2026-12-07_rerun-g1oot-subgiant-young-af-north_e5a171` and `_211462`, copied with the script); those two runs are
marked superseded with `vd.supersede()` and the same rows re-recorded under the right name. The old `vet.oot_chi2` rows
of the 6 stars that had a single old flatness row (TIC 5536869, 46533458, 147883533, 148087359, 253085110, 261993378)
are marked superseded (the 3% bar was replaced as too strict); the other stars' old rows are left as they were, because
`vd.supersede` can pick only a whole star in a run and would also hide other signals' rows. TRICERATOPS: not needed
(nothing survived).

## Hunch
Hunch: none this run. The result is what TTS-0087 already said about these stars: their light is dominated by spots and
pulsation, which the relaxed flatness bar was never meant to let through.

## Suggested test improvements
- **Restless young stars hide small planets (likely; joins finding F-0010).** On these 17 young stars only 11 of 40
  planted 1-4 Earth-radius fakes were found (28%, 16-43%), against 17 of 40 (29-58%) on the mixed sample of TTS-0218,
  and 5 of the 11 found were then lost at the flatness test (45%, 21-72%), against 3 of 17 there. Cost of loosening
  flatness further: on this run it would not let any real old signal through (smallest real flatness 8.1), and 0 of 177
  upside-down peaks passed the other tests, so no false alarm is measured either way; the open question is the
  cleaning of spotty stars, which is F-0010's suggestion (a cleaning that protects the dip), not the bar. No new finding file.
