# Gaia DR4 Search 1, GA0 stage, on GitHub Actions

Search 1 looks for repeating dips in Gaia DR4's own brightness measurements (epoch photometry) of the
57,165 stars in TESS's continuous-viewing zones (`stars/tier1_ncvz.csv.gz`, `stars/tier1_scvz.csv.gz`).
GA0 is the first, cheapest stage: for each star it runs the same box search on the real light curve and on the
upside-down copy. The upside-down results set the detection cutoff for the later gates (GA0b-GA8).

The frozen plan, later gates and logs live in the project files (`discovery-gaia-dr4/`). This folder holds
copies of the code needed to run GA0 elsewhere:

- `s1_ga0_run.py`: the runner (same as `discovery-gaia-dr4/scripts/s1_ga0_run.py`, plus `SHARD`/`NSHARD`).
- `lib/bulk_dr4.py`, `lib/gaiats.py`, `lib/wobble_gates.py`: unchanged copies from the project files.

It moved here on 4 Dec 2026 because the cloud machine that ran it shuts down when idle.
Run it from the Actions tab ("Gaia DR4 Search 1"); each of the 16 pieces uploads `ga0-NN.jsonl`.
Data source: ESA's Gaia DR4 bulk files (cdn.gea.esac.esa.int, `Photometry/EpochPhotometry`).
Output is resumable: re-running with an existing output file skips the stars already in it.

## v2 (5 Dec 2026): cleaned light curves and planted transits
The first run's upside-down control reached SNR 1300 because of stray points, so its 0 survivors meant little.
`docs/gaia_dr4_s1/prereg_s1_v2_addendum.yaml` (written before the run) adds a cleaning step that treats real and
upside-down copies the same (`lib/clean_v2.py`) and a check that puts fake transits into real light curves
(`s1_v2_run.py`, `s1_v2_analyze.py`; workflow "Gaia DR4 Search 1 v2"). The files above are not edited.
