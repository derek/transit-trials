# Which Gaia snapshots should catch each dip (Gaia focus A2, 28 Nov 2026)

**Result:** of 24 periodic cases, 7 have Gaia DR4 snapshots that should land inside a dip deeply enough for
pre-registered test N6 to see the dip if it is on the star: the planet candidates Ember, Goliath and Sprint, and
the eclipsing or triple stars Graze, Metronome, Stowaway and Trinity. For Goliath and the four stars the test can
also come out the other way (a missing dip would show). Ember has exactly one such snapshot: Gaia looked at the
star on **11 March 2018 at 09:57 UTC, 4 minutes after the predicted middle of a transit** (allowed range ±4.7
minutes, inside a 1.3-hour dip). If the dip is on Ember's star, that snapshot should be about 2.6% fainter than
the others, about 3.9 times one snapshot's noise. The other planet candidates' dips are too shallow for Gaia's
snapshots, or no snapshot is surely inside a dip, so N6 will say *unmeasured* for them. Nobody in the project has
seen Gaia DR4 (released 2 Dec 2026).

Files: [`n6_windows.csv`](n6_windows.csv) (one row per predicted Gaia look per dip, 2014-2020) and
[`n6_summary.csv`](n6_summary.csv) (one row per dip). A copy is in the project files at
`discovery-gaia-dr4/n6_windows.csv`.

## What N6 asks

Test N6 (frozen 26 Nov 2026 in `discovery-vetting-tests/prereg/02_new_tests.yaml`, project files):
*"When Gaia happened to look during a predicted transit, did the target itself dim?"* Gaia DR4 snapshots inside
the TESS transit window (schedule carried back with its error), in-transit mean against out-of-transit mean;
fail if the target shows under 1/3 of the TESS depth at more than 3 sigma; pass if it shows at least 2/3 at more
than 3 sigma; otherwise unmeasured. This folder makes the list of snapshots, so that on release day N6 is a
look-up. It sets no new threshold and changes no test.

## How it was made

1. **Gaia's look times** (`gost.py`, `gost_2026-11-28.csv`): one query to ESA's Gaia Observation Forecast Tool
   (GOST) for all 25 case stars, using their Gaia DR3 positions (`cases_gaia.json`, from `lc.gaia_for_tic`).
   GOST answers for 2014-07-25 10:31 to 2025-01-15, so it covers all of DR4 (25 Jul 2014 10:30 to 20 Jan 2020
   22:00 UTC, [cosmos.esa.int/web/gaia/dr4](https://www.cosmos.esa.int/web/gaia/dr4)); probes at both ecliptic
   poles get looks from the first hour of DR4. Only looks inside the DR4 span are used: 72 to 149 per star.
   Times are converted from GOST's barycentric TCB to TDB (18.6 s), the time scale of TESS.
2. **Checked against real Gaia snapshots** (`dr3_check/`): for 8 stars with public Gaia DR3 epoch photometry,
   GOST's times for the DR3 span match the real snapshot times to about 20 seconds, 318 of 339 predicted looks
   (94%, 95% range 91 to 96%) are in DR3, and 6 of 324 DR3 snapshots had no prediction. So expect DR4 to lack
   about one predicted look in sixteen; on release day only snapshots DR4 actually has are used.
3. **Each dip's schedule and its error** (`ephem.py`, `inputs.yaml`, `ephem.json`): measured the same way for
   every case from the TESS light curves in the shared cache (per sector the best of SPOC 2-minute, SPOC
   full-frame, QLP; Stowaway and Sprint, which have no pipeline light curve, from cutout photometry as in their
   cases). The dip's time is measured in each sector (weak sectors merged until the dip is 7 sigma), a straight
   line through those times gives the period and start time with their errors, and the errors are scaled up
   when the times scatter more than their error bars. Starting values and their sources are in `inputs.yaml`.
4. **Compared with the catalogue timing**: for TOIs, the ExoFOP TOI list (fetched 2026-11-28 09:47 UTC); for
   Ember and Decoy, the case's own fit. Both are carried back; each snapshot uses the larger of the two errors,
   plus the gap between the two predictions. The period differences, in units of their combined error, are in
   `n6_summary.csv` (`P_diff_sigma`): 14 comparisons; 7 agree within 1 sigma, 6 within 1 to 2.3 sigma, and Mask differs by -5.6 sigma (a triple-star candidate whose eclipse times swing, which no straight-line schedule follows; the gap between the two schedules is added to its allowed range).
5. **Triples and eclipse-timing swings**: a linear schedule cannot follow the eclipse-timing swings caused by a
   third star, so twice the fitted swing amplitude is added to the allowed range (Metronome 9.8 min, Jitter
   126 min, Trinity 77 min, Carousel 37 min from `searches/TTS-0002/stellar-retest-2026-11-26/data/etv_headline.json`;
   Sway 10 and Mask 18 min from their case pages). Carousel's depths come from its three-star model by date
   (`cases/TTC-0006/orbit-model/data/depth_forecast.csv`): its shallow eclipse had not started before 2016.
6. **Each snapshot is labelled** (`windows.py`): *in_dip* only if it is inside the dip for every timing the errors
   allow (3 sigma, plus the method gap, plus any timing swing); *out_of_dip* if outside for all of them;
   *unsure* otherwise; *window_too_wide* if the allowed range is as wide as the dip itself. Only *in_dip*
   snapshots may count for N6; *unsure* and *window_too_wide* are unmeasured, never a pass
   (`tests/test_gaia_n6_windows.py` makes this rule fail on purpose).
7. **How deep, and can N6 decide?** Expected depth from the fitted dip shape at that moment (and the smallest
   depth anywhere in the allowed range). Snapshot noise from Gaia DR3 as in `docs/gaia_dr4_expectations/` (A1):
   `phot_g_mean_flux_error / flux * sqrt(n_obs) / 3`; the star's own variability inflates it, so for eclipsing
   stars it is far too large. `snr_full_depth` = mean in-dip depth over the noise of the in-dip minus
   out-of-dip difference. Under the frozen rule a pass needs the dip at more than 3 sigma, and a fail (dip
   missing) needs 1/3 of the depth to stand at 3 sigma, so the full depth at 9 sigma.

## Results per dip

| Case | Dip | Gaia looks in DR4 | Surely in a dip | Unsure / window too wide | Allowed timing range (± min) | Dip length (h) | Expected depth in those looks | Signal / noise | N6 forecast |
|---|---|---|---|---|---|---|---|---|---|
| Graze (TTC-0001) | primary | 120 | 4 | 1 / 0 | 18 | 3.3 | 2.36% | 14.2 | decisive either way |
| Graze (TTC-0001) | secondary | 120 | 7 | 0 / 0 | 13 | 3.2 | 1.89% | 14.9 | decisive either way |
| Metronome (TTC-0002) | primary | 86 | 6 | 2 / 0 | 14 | 3.9 | 3.37% | 69.6 | decisive either way |
| Metronome (TTC-0002) | secondary | 86 | 2 | 0 / 0 | 14 | 3.9 | 2.96% | 36.2 | decisive either way |
| Stowaway (TTC-0003) | primary | 133 | 3 | 0 / 0 | 3 | 5.2 | 5.60% | 40.0 | decisive either way |
| Stowaway (TTC-0003) | secondary | 133 | 5 | 0 / 0 | 2 | 5.2 | 3.95% | 36.1 | decisive either way |
| Jitter (TTC-0004) | primary | 96 | 0 | 0 / 2 | 196 | 6.2 |  |  | unmeasured: the timing window is wider than the dip |
| Jitter (TTC-0004) | secondary | 96 | 0 | 0 / 2 | 226 | 6.2 |  |  | unmeasured: the timing window is wider than the dip |
| Trinity (TTC-0005) | primary | 88 | 1 | 2 / 0 | 94 | 7.7 | 11.27% | 58.3 | decisive either way |
| Trinity (TTC-0005) | secondary | 88 | 10 | 11 / 0 | 94 | 8.9 | 7.02% | 107.8 | decisive either way |
| Carousel (TTC-0006) | primary | 85 | 1 | 1 / 0 | 58 | 2.6 | 0.52% | 2.5 | unmeasured expected: even the full dip would be under 3 sigma |
| Carousel (TTC-0006) | secondary | 85 | 1 | 2 / 0 | 81 | 3.0 | 0.00% | 0.0 | unmeasured expected: even the full dip would be under 3 sigma |
| Ember (TTC-0007) | transit | 116 | 1 | 0 / 0 | 8 | 1.3 | 2.56% | 3.9 | can pass (full dip above 3 sigma) but a missing dip could not reach the fail line |
| Duet (TTC-0008) | TOI-7930.01 | 81 | 0 | 0 / 0 | 45 | 1.6 |  |  | unmeasured: no snapshot is surely inside a dip |
| Duet (TTC-0008) | TOI-7930.02 | 81 | 0 | 1 / 0 | 35 | 2.0 |  |  | unmeasured: no snapshot is surely inside a dip |
| Marathon (TTC-0009) | transit | 93 | 0 | 1 / 0 | 362 | 12.3 |  |  | unmeasured: no snapshot is surely inside a dip |
| Swing (TTC-0010) | transit | 102 | 0 | 0 / 0 | 54 | 1.6 |  |  | unmeasured: no snapshot is surely inside a dip |
| Scorch (TTC-0011) | transit | 149 | 1 | 5 / 0 | 111 | 4.2 | 0.01% | 0.1 | unmeasured expected: even the full dip would be under 3 sigma |
| Solo (TTC-0012) | - | 102 | - | - | - | - | - | - | not periodic |
| Pebble (TTC-0013) | transit | 79 | 0 | 1 / 0 | 62 | 3.1 |  |  | unmeasured: no snapshot is surely inside a dip |
| Shadow (TTC-0014) | transit | 109 | 0 | 0 / 0 | 52 | 2.6 |  |  | unmeasured: no snapshot is surely inside a dip |
| Blaze (TTC-0015) | transit | 91 | 1 | 4 / 0 | 103 | 5.0 | 0.11% | 1.0 | unmeasured expected: even the full dip would be under 3 sigma |
| Decoy (TTC-0016) | transit | 88 | 1 | 1 / 0 | 89 | 4.0 | 0.13% | 0.6 | unmeasured expected: even the full dip would be under 3 sigma |
| Coinflip (TTC-0017) | transit | 84 | 2 | 2 / 0 | 23 | 1.5 | 0.06% | 0.6 | unmeasured expected: even the full dip would be under 3 sigma |
| Stray (TTC-0018) | transit | 89 | 0 | 5 / 0 | 51 | 3.4 |  |  | unmeasured: no snapshot is surely inside a dip |
| Sway (TTC-0019) | primary | 93 | 5 | 6 / 0 | 23 | 1.7 | 0.19% | 2.6 | unmeasured expected: even the full dip would be under 3 sigma |
| Mask (TTC-0020) | primary | 89 | 0 | 0 / 0 | 37 | 2.0 |  |  | unmeasured: no snapshot is surely inside a dip |
| Dusk (TTC-0021) | transit | 104 | 0 | 4 / 0 | 67 | 4.8 |  |  | unmeasured: no snapshot is surely inside a dip |
| Outpost (TTC-0022) | transit | 117 | 1 | 1 / 0 | 117 | 5.1 | 0.15% | 1.2 | unmeasured expected: even the full dip would be under 3 sigma |
| Goliath (TTC-0023) | transit | 135 | 7 | 6 / 0 | 38 | 3.0 | 1.10% | 15.2 | decisive either way |
| Sprint (TTC-0024) | transit | 110 | 8 | 6 / 0 | 28 | 2.4 | 0.66% | 8.0 | can pass (full dip above 3 sigma) but a missing dip could not reach the fail line |
| Whisper (TTC-0025) | transit | 72 | 0 | 1 / 1 | 33 | 0.9 |  |  | unmeasured: the timing window is wider than the dip |

Ruled-out cases (Swing, Decoy, Stray) are listed as controls: their dips were traced to other stars, so the target
itself should not dim. Solo has one dip and no measured period, so no schedule can be carried back.

## Limits

- GOST gives predicted looks; DR4 may lack about 6% of them (step 2) and has its own data-quality flags.
- A snapshot lasts under a minute (nine CCD crossings in about 40 s), so it is treated as one instant.
- Depths are TESS-band depths. Gaia's G band is bluer: for a planet the depth changes little (limb darkening),
  for eclipsing stars it can change a lot.
- Where only two or three timing groups exist (Duet, Scorch, Dusk, Outpost, Whisper and others, see the `note`
  column), the error bar cannot be checked against the scatter; for TOIs the catalogue's error is used where larger.
- The ephemeris is linear. A planet with timing variations would drift; none of the candidates shows them in TESS.

## Re-run

```bash
python3 docs/gaia_dr4_n6_windows/gost.py docs/gaia_dr4_n6_windows/gost_targets.csv gost.csv   # optional: fresh GOST query
python3 docs/gaia_dr4_n6_windows/ephem.py docs/gaia_dr4_n6_windows/inputs.yaml ephem.json        # about 2-4 h when light curves must be downloaded
python3 docs/gaia_dr4_n6_windows/windows.py docs/gaia_dr4_n6_windows/inputs.yaml ephem.json \
    docs/gaia_dr4_n6_windows/gost_2026-11-28.csv docs/gaia_dr4_n6_windows/cases_gaia.json n6_windows.csv n6_summary.csv
(cd docs/gaia_dr4_n6_windows/dr3_check && python3 check.py)
python3 docs/gaia_dr4_n6_windows/case_forecasts.py   # numbers for the case pages' dated N6 forecasts
```

## Forecasts on the case pages (28 Nov 2026)

`case_forecasts.py` turns the two tables into `cases/<case>/predictions/gaia_dr4_snapshots.json` for Graze,
Metronome, Trinity and Ember, which back their dated "What we expect to see" forecasts (Graze P3, Metronome P2,
Trinity P2, Ember P2). Goliath (P3), Sprint (P2) and Stowaway (P3) already had a snapshot forecast and were left
as written. It sets no threshold: the pass and fail lines are N6's. Note that `mean_depth_in_dip_ppm` in
`n6_summary.csv` is the cautious depth (the smallest the timing range allows); the forecasts quote the
best-estimate mean next to it.
Run from the repository root. `provenance.json` records the inputs, code version and model.
