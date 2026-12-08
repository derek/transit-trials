# TTS-0252: re-run of old flatness-only discards on DIPLO 0.15.0 (ultra-short-period K/M dwarfs and A/F dwarfs, TTS-0122 and TTS-0125)

**Result: no candidate. Of 34 old signals on the 27 stars we searched again, 21 were found again at the same period and all 21 still fail the flatness test ("is the light flat between dips?", `G1_oot`) or a harder test; 13 were not found again, so they are unmeasured, not passes. No signal passed every cheap vetting test.**
Run 8 Dec 2026, about 9:40 to 10:50 PM Pacific on 7 Dec, hourly run (re-run slot), queue file Q-0007.

## What this was
Two earlier hunts (TTS-0122: ultra-short-period dips around nearby K/M dwarfs; TTS-0125: A/F dwarfs in the northern continuous-viewing zone) threw out 37 signals on 30 stars that failed only an early version of the flatness test. DIPLO 0.8.0 made that test fairer because it was also discarding real planets. This run searches the same stars again from scratch.
It used **DIPLO 0.15.0** (git 46117199, newest official release via `tools/hunt_diplo.py install`; the pin is also 0.15.0) and the cheap tests `periodic_gates_v11`. Note: 0.8's flatness bar was chosen with planted fakes, not these stars' real signals, so a pass here would not be independent of that choice. No signal passed anyway.

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`, `data/prefilter_sources.json`): 3 stars were already on published lists and were not searched (`data/already_listed.csv`): TIC 307210830 (L 98-59, TOIs and NASA planets), TIC 352617553 (Wolf 1069, NASA planet), TIC 467119250 (G 192-15, NASA planets). Heidelberg Gaia copy, VizieR Harvard and SIMBAD Harvard answered; no list unmeasured. Stars with an automatic NASA detection (TCE) were searched anyway and flagged.
- Search from scratch, 0.5-400 days, real and upside-down light curves, TESS-SPOC through `lccache` (`scripts/srch.py`): 27 stars, no errors.
- Cheap vetting tests on every peak above signal-to-noise 8, real and upside-down alike (`scripts/triage.py`: 312 real and 319 upside-down peaks); cutoffs from the upside-down run (`scripts/analyse.py` -> `data/numbers.json`). No upside-down signal passed the other tests, so the cutoffs stayed at the frozen 12.0 (per-season score) and 14.86 (all-data score).
- Old vs new for every old signal (`scripts/record_rerun.py` -> `data/old_vs_new.csv`).
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2252, `scripts/inject_run.py`, `fakes.py`, `fakes_tmag.py`).
- TRICERATOPS and the deep tests were not run (hourly rule); nothing needs them.

## Old vs new (`data/old_vs_new.csv`)
| Old signals | Count | What happened |
|---|---|---|
| On the 27 searched stars | 34 | |
| Found again at the same period (or 1/2, 2x) | 21 | all 21 still fail a cheap test |
| Not found again | 13 | **unmeasured** (all in TTS-0122's USP sample; the old period is not among this search's vetted peaks). Not a pass, not proof they were noise. |
| Pass flatness now | 0 | the closest, TIC 233075690 at 0.753 d, fails only flatness: 69.8 against a limit of 3 |
| Pass every cheap test | 0 | |
| On stars already listed, not searched | 3 | |

Most of the 21 also fail the mirror test (is the dip real or a pulsation echo) and 9 match a NASA automatic detection at the same period.

## The rest of the new search (`data/numbers.json`)
- 71 real signals on 19 stars scored above the cutoff; 29 match a NASA automatic detection. Of the 42 others on 15 stars, **0 passed every cheap test**: first failure flatness 24, secondary eclipse 13, odd/even 5. All but two of them are under 5 days.
- Two new signals fail only flatness (TIC 93716498 at 0.547 d, 227 ppm; TIC 273589987 at 0.719 d, 285 ppm); a flatness failure is a fail, so they are not leads.

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 20 of 40 (50%, 95% range 35-65%); 12 also passed every cheap test (30%, 18-45%). Fakes of 2 Earth radii or more: 11 of 18.
- Brightness bins (0.5 mag): no bin fell under 1 in 4, so no star is called too faint to tell. The random draw put 23 of the 40 fakes on stars of Tmag 8.5-9.0 (found 8, 19-55%); other bins hold 1-5 fakes each, so their ranges are wide.

## Verdicts table
Runs `2026-12-08_rerun-g1oot-usp-kmdwarfs-afdwarfs_*` (old-vs-new rows). The real and upside-down screening rows were written by `analyse.py --record` under the sample label `rerun-g1oot-subgiants-south-cvz` (a label copied from TTS-0247 that I did not catch in time; runs `..._0f4171` and `..._d479e6`). The rows are correct for this search (source `searches/TTS-0252`); only the label is wrong, and the table cannot be edited. Old TTS-0122/0125 rows were not superseded: 21 of the signals still fail, so they remain the record of the old method.

## Hunch
Hunch: none this run. 13 of 34 old signals did not come back at all, , and why is not measured; nothing here is specific enough to test.

## Suggested test improvements
none
