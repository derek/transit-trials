# BB Men (TIC 141975903): Gaia DR4 does not support our "hidden third star" forecast

**Result: the forecast missed. Before Gaia's fourth data release (DR4, 2 Dec 2026) we wrote down that, if BB Men's
drifting eclipse times came from a third star on a ~5-year orbit, DR4 could show that orbit. DR4 has no orbit for
BB Men, and not even the "curving path" (acceleration) solution that DR3 had. A second, independent check also
goes against the forecast model: Gaia's own brightness readings from 2014-2019 let us time the eclipses before TESS
started, and in 2016 they arrive about 40 minutes away from where the forecast's timing model puts them. The
third-star reading of TTS-0091 loses its support; the eclipse-time drift itself is real but stays unexplained.**

Run 3 December 2026 (00:00 UTC) by Claude (model `claude-opus-5-5`) for the project, as the hourly run for ledger
line "Gaia focus B13". It is a one-star follow-up, not a sample search: there is no detection cutoff, no
upside-down run and no planted fakes.

## What we looked for (topic intro)

- **What:** BB Men is a contact binary: two stars so close they touch, going round each other every 0.2577 days
  (about 6 hours). On 30 November ([TTS-0091](../TTS-0091/README.md)) we found its eclipses arriving up to ~35
  minutes off a steady clock over 2018-2025, in a pattern that fitted a slow change of period plus a ~5-year
  (1,871-day) wobble of about 4 minutes (235 s).
- **Why:** one cause of such a wobble is a third star on a ~5-year orbit. It swings the pair back and forth, so the
  eclipse light has a little farther or nearer to travel. We wrote a forecast before DR4: an orbit of about 4-6 years
  and a sky wobble of roughly 2 thousandths of an arcsecond or more. A forecast written blind is a fair test. "No DR4
  orbit, or one with a very different period, would count against the wobble reading."
- **How:** look up BB Men in every DR4 table that lists companions (orbits, accelerations, multiple orbits), and
  check that the look-up really ran. Then use Gaia's own brightness readings (2014-2019) to time the eclipses in the
  years before TESS, and compare with what the forecast's timing model predicts for those years.

## What happened

1. **Same star in DR4.** DR4's cross-match to DR3 (`dr3_neighbourhood`) gives the same source id,
   5261762892438749696, as a probable match (`data/gaia_dr4/dr3_neighbourhood.csv`).
2. **No companion solution in DR4.** BB Men has no row in `nss_two_body_orbit`, `nss_acceleration_astro`,
   `nss_masses`, `nss_multiplicity` or `nss_non_linear_spectro` (ESA bulk Parquet files, read 2 Dec ~23:55 UTC), nor in
   `nss_multiple_orbits` and `nss_vim_fl` (ARI Heidelberg mirror). DR4's flag table says `non_single_star = 0`. To be
   sure the look-up worked: the orbit and acceleration files for BB Men's patch of sky were read in full (6,135 and
   4,547 rows, none for this star), and the same reader returns Metronome's DR4 orbit (621.8 d) as a positive
   control. DR3 had given BB Men an acceleration solution (a curving path across the sky, significance 20.8); DR4,
   with twice the time span, gives none.
3. **But its motion is still not a clean single-star motion.** DR4 fits BB Men with the plain 5-number model
   (position, parallax, motion), and the fit is poor: RUWE 4.24 (DR3: 3.2; about 1 is normal) and an unexplained
   extra scatter of 1.68 milliarcseconds (`data/gaia_dr4/all_source_astrometry.csv`). Gaia's team published no orbit
   or acceleration for it. Why is unmeasured: the star varies by 32% in brightness every 3 hours, which can upset
   position measurements, and Gaia's orbit pipeline may have rejected a solution. This keeps a companion possible, but
   it is not the orbit the forecast asked for.
4. **Eclipse times from Gaia's brightness readings (new test).** DR4 includes Gaia's 74 single brightness readings
   of BB Men (G band, Aug 2014 - Nov 2019). We fitted them with BB Men's light-curve shape from TESS sector 61, with
   only a time shift free (`scripts/s02_gaia_timing.py`). We tied the clock to TTS-0091's using sector 61 and checked
   it on sector 62: 66.0 s early against TTS-0091's 66.4 s. Results, as seconds late against TTS-0091's steady clock
   (`data/gaia_timing.json`):

   | Gaia readings | Mid-date | Measured | Forecast model (slow change + 1,871-d cycle) | Slow change only | Steady period |
   |---|---|---|---|---|---|
   | first half (37) | 2016.1 | **+1,561 +- 40 s** | +3,999 s | +4,326 s | -39 s |
   | second half (37) | 2018.6 | **+985 +- 68 s** | +972 s | +1,167 s | +237 s |
   | all (74) | 2017.3 | +1,272 +- 55 s | +2,170 s | +2,633 s | +89 s |

   The second half overlaps TESS's first year (2018-19, where TESS measured about +650 to +960 s), and it agrees: the
   method works. Gaia DR4's own eclipsing-binary fit gives +1,309 +- 68 s at 2017.4, the same as our +1,272 s. In
   2016 the forecast model is off by about **2,400 s (40 minutes)**: much more than the errors (about 1 minute,
   including the ~41 s jitter that starspots add). So the timing model behind the forecast does not hold before
   2018. The "+-" errors here are statistical only; the method spread is the 37 s difference between our fit and
   Gaia's own catalogue fit.
5. **Information only (chosen after seeing the Gaia times, so not a test):** refitting the TESS times plus the two
   Gaia epochs, the 1,871-day cycle no longer fits (chi-square 546 for 38 degrees of freedom), and the best cycle moves
   to 2,633 days (476 s; 55 for 37). That period was picked from 3,000 tried on 43 points, so it means little; a
   smooth cubic curve does almost as well (134 for 39) (`data/refit_with_gaia.json`, `scripts/s03_refit.py`).

## What it means

- Both checks the forecast set up came out against it: no DR4 orbit, and the timing model fails when carried back
  to 2016. The third-star explanation of TTS-0091 is **not supported**. BB Men stays what the catalogues say: a known
  contact binary whose period is changing. Changing periods are common in contact binaries (gas flowing between the
  two stars, magnetic cycles), so the drift needs no third star.
- Still open, not claimed: DR4's poor single-star fit (RUWE 4.2) and DR3's acceleration. A dedicated thread could
  fit DR4's individual position measurements (`epoch_astrometry`) directly, as ledger line B5 plans for our triples.
  This is queued as a low-priority line, not a lead.
- Score for the DR4 forecast tally: **missed** (forecast: an orbit of ~4-6 years; DR4: none). The Gaia DR4 checks of
  2 Dec (wave 2, `docs/gaia_dr4_predictions.md`) had already scored the missing orbit; this run confirms it from
  ESA's bulk files with a positive control, and adds the eclipse timing from Gaia's brightness readings, which is new.

## Suggested test improvements

None. (A side note for the toolkit, not a test change: timing eclipses in Gaia's single brightness readings worked
with only 74 points, to about 1 minute, and agreed with TESS where both overlap. It could extend other eclipse-timing
cases back to 2014.)

## Files

- `scripts/s01_dr4_lookup.py`: DR4 table look-ups from ESA's bulk files (needs `discovery-gaia-dr4/dayone/bulk_dr4.py`
  from the project folder); output in `data/gaia_dr4/*.csv`. `nss_multiple_orbits` and `nss_vim_fl` were asked on the
  ARI mirror (empty answers, not saved).
- `data/gaia_dr4/epoch_photometry_5261762892438749696.csv.gz`: DR4 epoch photometry (ESA DataLink, 2 Dec 23:58 UTC).
- `scripts/s02_gaia_timing.py`: eclipse timing in the Gaia readings and the TTS-0091 models' predictions. Needs the
  TESS 2-minute SPOC light curves of sectors 61 and 62 (MAST `tess2023018032328-s0061-0000000141975903-0250-s_lc.fits`
  and the sector-62 file from MAST's sector-62 download script; not committed, 1.9 MB each).
- `scripts/s03_refit.py`: the after-the-fact refit (information only).
- `scripts/s04_record.py`: verdicts rows, run `2026-12-03_tts0160-bbmen-dr4-forecast_82c3d8` (sample
  `tts0160-bbmen-dr4-forecast`): DR4 id match (info), DR4 companion tables (fail against the forecast), DR4 RUWE
  (info), DR4 orbit vs forecast (unmeasured: no orbit), backward timing forecast (fail, 40-minute miss).
