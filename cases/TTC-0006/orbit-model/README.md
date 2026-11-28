# Three-star gravity model of TIC 300560295 (26 Nov 2026)

Plain-language result: [`../REPORT.md`](../REPORT.md). Headline numbers, each computed from the raw outputs here: `data/headline.json`.

## What the model does
`scripts/photodyn.py` integrates three point masses (rebound, WHFast, 0.1-day steps, checked against IAS15 to 0.6 s), takes the eclipsing pair's relative position and velocity at each eclipse window, moves it along its Kepler orbit inside the window, corrects for light-travel time, and computes the light lost with `scripts/ecl.py` (two limb-darkened discs; agrees with `batman` to 1e-8). Nothing is approximated as "light-travel time plus a correction".

## Order of the scripts
Set `T3_WORK` to a scratch folder. Bulk inputs are re-made, not stored.

| Step | Script | Output |
|---|---|---|
| 1 | `getlc.py` | 42 sectors of SPOC 2-minute data through `lccache` |
| 2 | `events.py`, `events_sec.py` | per-eclipse time, depth and width (`data/*_eclipse_fits.csv`) |
| 3 | `prep.py` | 169 normalised eclipse windows, 6-minute bins (`data/windows.npz`) |
| 4 | `search.py` | coarse search for the outer orbit from times and depths, 160 random starts |
| 5 | `fit3.py` | least-squares fit of the full model (`data/best_fit.json`); `fit3.py ... l3=0.10!` gives the fixed-third-light fits |
| 6 | `multistart.py` | 11 restarts of the full fit from random outer orbits (`data/multistart.json`) |
| 7 | `mcmc.py a 520`, then `mcmc.py b <seconds> resume` on a copy of chain a; `summary.py b` | sampling (`data/posterior_samples_thinned.csv`, `data/posterior_summary.json`) |
| 8 | `holdout.py` | predict-the-future test and no-third-star fits (`data/holdout.json`) |
| 9 | `gaia_check.py` | Gaia and GALAH back-cast (in `posterior_summary.json`) |
| 10 | `sens.py` | limb darkening and prior sensitivity (`data/sens_*.json`) |
| 11 | `longterm.py`, `figs.py` | depth forecast, 30,000-year integration, figures |

## Extra tests, 28 Nov 2026
Run with `T3_WORK` holding `windows.npz` (steps 1-3; `getlc_alt.py` is a stand-in for `getlc.py` that fetches the same files through MAST's download service, used because archive.stsci.edu refused connections that day).

| Script | Output |
|---|---|
| `holdout_scratch.py 1 24` | predict-the-future test from scratch, seeds 1-24 (`data/holdout_scratch.json`). Replaces the hold-out part of `holdout.py`, which started from the full-data best fit |
| `sens_moved.py <control|noprior|loose> <seed>` | sensitivity fits started away from the best fit (`data/sensitivity_moved.json`, forecasts from each in `data/sens_moved_forecasts.json`). `data/sens_noprior.json` and `sens_loose.json` did not move from their start and count as not measured |
| `wide_period.py <periods> a` | outer period held fixed from 2 to 16 years (`data/wide_period_scan.json`) |
| `gaia_band_share.py` | the bright star's share of Gaia's light and the loop size (`data/gaia_band_share.json`) |
| `eclipse_forecast.py` | time and depth of every eclipse, Aug 2026 to Feb 2031 (`data/eclipse_forecast_2026-2031.csv`) |

`fitlc.py` limits the cool stars to at least 0.5 Suns and their brightness ratio to at least 0.2. `sens_moved.py` widens these; without the dwarf-star assumption the larger cool star's mass runs to whatever lower limit is set.

## Assumptions to know about
- Mass-size and mass-brightness relations for the two cool stars (`scripts/priors.py`), with 8% and 0.3 mag freedom. Doubling the freedom moves the masses by less than their errors; removing it leaves periods, tilts, sizes and eclipse forecasts unchanged but the pair's mass split unmeasured and the third star at 1.21 Suns (`data/sensitivity_moved.json`; the earlier `sens_noprior.json` and `sens_loose.json` never left their start).
- Limb darkening fixed at (0.47, 0.19). Using solar values (0.30, 0.27) moves the third star's mass by 0.015 Suns (`data/sens_ld_sun.json`).
- Errors per window from the scatter outside eclipse, then scaled by 1.04 so the best fit has reduced chi-square 1.
- Point masses and Newtonian gravity only. Relativity and tides are far too slow to matter over 8 years.
- The Gaia comparison assumes the cool pair is 0.4 mag fainter in Gaia's band than in TESS's, relative to the bright star, and uses plain polynomial fits over Gaia's date range, not Gaia's real scan pattern.
- Sampling: 14,680 steps, 40 walkers, first half discarded (about 39 autocorrelation times left; split R-hat 1.01). `mcmc.py` now empties the sampler every 10 steps; before that fix a long run ran out of memory after about 6,800 steps (the saved chain was intact and the run was resumed).

## Not measured
SuperWASP (6 points), ASAS-SN (empty file from the server), ZTF (no coverage), Gaia epoch photometry (none in DR3). See `external_inputs` in `data/headline.json`.
