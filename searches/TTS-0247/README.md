# TTS-0247: re-run of old flatness-only discards on DIPLO 0.15.0 (south-CVZ subgiants, TTS-0092 to TTS-0113)

**Result: no candidate. Of 37 old signals on 31 stars, 36 were searched again (1 star already on a published list was skipped) and all 36 were found again at the
same period. 34 still fail the flatness test (the "is the light flat between dips?" check, `G1_oot`). Two now pass flatness and every other cheap vetting
test except one: both are already logged by NASA's automatic search (a TCE), so neither is new, and they go on a follow-up list for the deeper tests.**
Run 7 Dec 2026, 7:38 to 8:30 PM Pacific, hourly run (re-run slot), queue file Q-0006.

## What this was
Past hunts on subgiant stars in the southern TESS continuous-viewing zone (TTS-0092 to TTS-0113) threw out 37 signals that failed only an early version of
the flatness test. DIPLO 0.8.0 made that test less strict because it was also discarding real planets. This run searches the same stars again
from scratch. Note: 0.8's flatness bar was chosen with planted fakes on these hunts' stars (not their real signals), so a pass here is not independent of that choice.
It used **DIPLO 0.15.0** (git 46117199, newest official release, `tools/hunt_diplo.py install`; the pin is also 0.15.0, `provenance.json`) and the cheap tests
`periodic_gates_v11`.

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`, `data/prefilter_sources.json`): 1 star was already on published lists and was not searched:
  TIC 55525572 (TOI 813.01 and a NASA planet of TOI-813, 83.89 d). Heidelberg Gaia copy, VizieR Harvard and SIMBAD Harvard answered; no list unmeasured.
  Stars with an automatic NASA detection (TCE) are searched anyway, and flagged.
- Search from scratch, 0.5-400 days, real and upside-down light curves, TESS-SPOC through `lccache` (`scripts/srch.py`): 30 stars, no errors.
- Cheap vetting tests on every peak, real and upside-down alike (`scripts/triage.py`: 314 real and 301 upside-down peaks); cutoffs from the
  upside-down run (`scripts/analyse.py` -> `data/numbers.json`). No upside-down signal passed the other tests, so the cutoffs stayed at the frozen
  12.0 (per-season score) and 14.86 (all-data score).
- Old vs new for every old signal (`scripts/record_rerun.py` -> `data/old_vs_new.csv`).
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2247, `scripts/inject_run.py`, `fakes.py`, `fakes_tmag.py`).
- TRICERATOPS and the deep tests were not run (hourly rule); the two near-passes are queued for them.

## Old vs new (`data/old_vs_new.csv`)
| Old signals | Count | What happened |
|---|---|---|
| On the 30 searched stars | 36 | |
| Found again at the same period | 36 | none unmeasured |
| Still fail flatness | 34 | one fails only flatness (TIC 140801683, 0.81 d: 119 against a limit of 3); 31 also fail the mirror test (is the dip real or a pulsation echo) |
| Pass flatness now, fail only "already a NASA automatic detection" | 2 | TIC 30311749 at 0.83677 d (136 ppm, flatness 7.6) and TIC 375056762 at 1.40009 d (63 ppm, flatness 1.1) |
| Pass every cheap test | 0 | |
| On stars already listed, not searched | 1 | TIC 55525572 (TOI 813.01) |

The two near-passes are both on stars with a NASA automatic detection at the same period (`prefilter.csv` notes: SPOC TCE). NASA's automatic search logged them, but they were never
listed as a candidate (not a TOI). Whether they are real is unmeasured: the deep tests (shape, pixel, LEO-Vetter) have not been run. **Lead to vet, tier unchanged: Unconfirmed signal at best, when in doubt downgrade.**

## The rest of the new search (`data/numbers.json`)
- 56 real signals on 30 stars scored above the cutoff; 26 match a NASA automatic detection. Of the 30 others on 18 stars, **0 passed every cheap test**: the first failure was
  flatness 27, secondary eclipse 2, odd/even 1 (a 173-day signal on TIC 30311749).

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 19 of 40 (48%, 95% range 33-63%); 12 also passed every cheap test (30%, 18-45%). Fakes of 2 Earth radii or more: 14 of 22.
- Brightness bins (0.5 mag, all stars Tmag 8.1 to 10): 8.0-8.5 found 4 of 4, 8.5-9.0 found 2 of 7 (95% range 8-64%), 9.0-9.5 found 8 of 11, 9.5-10.0 found 5 of 18 (13-51%).
  No bin fell under 1 in 4, so no star is called too faint to tell. Fakes were planted on 23 of the 30 stars.

## Verdicts table
Runs `2026-12-08_rerun-g1oot-subgiants-south-cvz_*` (old signals, real screening, upside-down). Old TTS-0092..0113 rows were not superseded: the old gate
was not wrong for every star (34 still fail), so they remain the record of the old method.

## Hunch
Hunch: none this run. 34 of 36 old signals still fail the fairer flatness test, mostly at periods under 1 day on pulsating or active subgiants (31 also fail the mirror test).

## Suggested test improvements
none
