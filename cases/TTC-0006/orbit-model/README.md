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

## Assumptions to know about
- Mass-size and mass-brightness relations for the two cool stars (`scripts/priors.py`), with 8% and 0.3 mag freedom. Removing or doubling the freedom leaves the best fit unchanged (`data/sens_noprior.json`, `sens_loose.json`).
- Limb darkening fixed at (0.47, 0.19). Using solar values (0.30, 0.27) moves the third star's mass by 0.015 Suns (`data/sens_ld_sun.json`).
- Errors per window from the scatter outside eclipse, then scaled by 1.04 so the best fit has reduced chi-square 1.
- Point masses and Newtonian gravity only. Relativity and tides are far too slow to matter over 8 years.
- The Gaia comparison assumes the cool pair is 0.4 mag fainter in Gaia's band than in TESS's, relative to the bright star, and uses plain polynomial fits over Gaia's date range, not Gaia's real scan pattern.
- Sampling: 14,680 steps, 40 walkers, first half discarded (about 39 autocorrelation times left; split R-hat 1.01). `mcmc.py` now empties the sampler every 10 steps; before that fix a long run ran out of memory after about 6,800 steps (the saved chain was intact and the run was resumed).

## Not measured
SuperWASP (6 points), ASAS-SN (empty file from the server), ZTF (no coverage), Gaia epoch photometry (none in DR3). See `external_inputs` in `data/headline.json`.
