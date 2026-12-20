# Three-star model of TIC 55369219, HD 34001, 28 Nov 2026

Plain-language result: [`../REPORT.md`](../REPORT.md). Every number quoted on the case page is recomputed from the
raw outputs here by `scripts/collect.py` into `data/headline.json`.

## What the model does
It is TIC 300560295's model ([`../../TTC-0006/orbit-model/`](../../TTC-0006/orbit-model/README.md)), imported unchanged
(`photodyn.py`, `ecl.py`). It integrates three point masses with rebound (WHFast, 0.1-day steps), takes the
eclipsing pair's positions and speeds at each eclipse, moves them along their orbit inside the eclipse window,
corrects for light-travel time, and computes the light lost with two limb-darkened discs. The timing shifts are
therefore not fitted as "light-travel time plus a correction": both the light-travel part and the third star's
pull on the pair come out of the same gravity calculation.

What is new for HD 34001:
- **Gaia's double-lined orbit as a prior** (`common.py`): Gaia DR3 measured both stars' speeds (97.4 and 83.2
  km/s), which weighs the pair directly: (m1 + m2) sin^3 i = 2.416 Suns and a mass ratio of 0.854. The errors are
  doubled because Gaia assumed the pair's average speed was constant while the third star swings it by about
  11 km/s.
- **No brightness prior on the third star in the main fit.** TIC 300560295's fit tied each star's light to its mass.
  Here that assumption fights the eclipse shapes (about 6 sigma), so it is only a sensitivity test.
- **Pulsation check** (`pulsation.py`, `prep.py ... prewhiten`). See below.
- **Gaia DR3 back-check with Gaia's real viewing pattern** (`gaia_scan.py`), using the look times and scan
  directions in [`docs/gaia_dr4_n6_windows/gost_2026-11-28.csv`](../../../docs/gaia_dr4_n6_windows/).

## Order of the scripts
Set `T3_WORK` to a scratch folder. Bulk inputs are re-made, not stored.

| Step | Script | Output |
|---|---|---|
| 1 | `getlc_alt.py` | 30 sectors of SPOC 2-minute data (archive.stsci.edu refused connections on 28 Nov, so this reads the same files through MAST's download service, as TIC 300560295's `getlc_alt.py` did) |
| 2 | `prep.py` (also `prep.py 1`, `prep.py 3`, `prep.py 2 prewhiten`) | 327 eclipse windows (166 primary, 161 secondary), 6-minute bins |
| 3 | `pulsation.py` | `data/pulsation.json` |
| 4 | `inner.py` | the pair alone, fitted to sectors 29-33 (start values only) |
| 5 | `timing_search.py 100 200` | each window timed against the step-4 shape; N-body timing fits from 200 random outer orbits |
| 6 | `fit3.py <search json> 0 4` | full fits from the best distinct search answers |
| 7 | `fit_l3.py <fit> free 0.0 0.08 0.16` | third light free or held fixed (`data/third_light_fits.json`) |
| 8 | `best.py ...`, `errors.py` | `data/best_fit.json`, `data/best_fit_errors.json` |
| 9 | `multistart.py 501 8`, `polish.py ...` | restarts of the whole route and of the counter-rotating version (`data/restarts.json`) |
| 10 | `holdout.py 1 40` | predict-the-future test from scratch (`data/holdout.json`) |
| 11 | `sens_moved.py <mode> 1` (with `T3_WIN` / `T3_LD` as listed in the script) | `data/sensitivity_moved.json` |
| 12 | `brightness.py` | does the pair alone explain the system's brightness? (`data/brightness_check.json`) |
| 13 | `mcmc.py 9000 3`, `summary.py` | sampling; `data/posterior_summary.json`, `data/predictions.json`, `data/posterior_samples_thinned.csv` |
| 14 | `gaia_scan.py ../data/posterior_samples_thinned.csv 60` | Gaia DR3 back-check and DR4 loop forecast (`data/gaia_scan.json`) |
| 15 | `timing_table.py`, `figs.py`, `collect.py` | `data/eclipse_times.csv`, figures, `data/headline.json` |

`gaia.py` holds the shared Gaia calculations; `common.py` the set-up, priors and fitting helper.

## The pulsation question
Kliapets et al. 2025 (A&A 703, A240) list the star as a likely gamma Doradus / delta Scuti hybrid with signals at
0.50 and 8.59 cycles per day, from 7 sectors. In all 30 sectors of 2-minute data (`data/pulsation.json`):
- **0.50 cycles/day is exactly twice the orbit frequency** (0.50517 against 0.50517): the two stars' tidal
  stretching (ellipsoidal light change), 541 ppm. Once the orbit's harmonics are removed nothing stays there.
- **Nothing at 8.59 cycles/day**: the largest peak between 8.4 and 8.8 is 8 ppm, against a typical 2 ppm noise
  level in the combined periodogram, and none of the sector groups shows a coherent signal there.
- What is left is slow and wandering: 0.12-0.45 cycles/day (2-8 days), 50-230 ppm, changing from sector to
  sector (spots, or gamma Doradus-like changes), plus two weak steady signals at 4.83 (28 ppm) and 2.15 (24 ppm)
  cycles/day.
These slow changes tilt the baseline under a 4-hour eclipse by far less than the eclipse slopes. Measured effect:
removing each sector's five strongest signals before cutting the windows moves the third star's mass by 0.006
Suns and the outer period by 0.06 days (`sens_moved.py prewhiten`), and straight-line or cubic baselines move
them by under 0.01 Suns and 0.06 days.

## Assumptions to know about
- Limb darkening fixed at (0.25, 0.30); (0.35, 0.22) fits worse by 256 and moves the third star by 0.009 Suns.
- Errors per window from the scatter outside eclipse; the best fit has reduced chi2 1.18 (slow star changes the
  baselines do not catch), and all error bars are scaled by it.
- Point masses and Newtonian gravity; tides and relativity are far too slow over 7 years.
- The third star's light is not pinned down (see the report): the eclipse shapes prefer almost none, the system's
  total brightness at Gaia's distance suggests 19-37% extra light, Gaia DR3's curved path fits about 7%. The masses
  and orbits barely depend on it (third light held at 0.16 moves the third star by 0.008 Suns).
- `gaia_scan.py` uses predicted, not actual, Gaia look times (94% of predicted looks were real in DR3) and fits
  Gaia's published acceleration and jerk, whose formal errors are too small for this star (Gaia's own
  goodness-of-fit is 17.8); the beta range is from chi2 scaled so the best match counts as a fit.

## Not measured
The pulsation-timing test (whether the 4.83 cycles/day signal shifts with the third star's orbit, which would say
which star pulsates): at 28 ppm each sector's phase is uncertain by about 19 minutes, larger than the effect, so it
was not run.
