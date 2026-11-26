# The shared search toolkit (`tools/transit`)

**In plain words:** every planet search in this project now runs the same tested code, in the
same order, with the same cutoffs. A new search picks a sample of stars and calls the toolkit;
it doesn't write its own search or vetting scripts. That way a bug fixed once is fixed for every
search, and every result can be compared with every other.

## The chain, in the order a signal flows through it

| Step | Module | What it does | Cost |
| --- | --- | --- | --- |
| 1. Data | `data` | Light curve and star numbers through the shared cache (`lccache`). An outage raises `Unavailable` and the star is recorded as *not measured* | < 1 s per star from cache |
| 2a. Search, repeating dips | `periodic` | Box search, two scores: per season (semi-coherent) and all data together (coherent), both over the whole period range. Up to 6 peaks per score, then the strongest signal is masked and the search repeated | ~15-30 s per star |
| 2b. Search, single dips | `single` | 2-15 h boxes slid over each sector, score = depth / measured scatter (SES) | < 1 s per star |
| 3. Cheap gates | `vet` + `tools/gates.py` (periodic), `sgates` (single) | Already known? (TOI/CTOI/TCE at every period ratio up to 10), odd/even, secondary, seasons, size, duration, asteroid (SkyBoT), common-mode, data quality... | seconds |
| 4. Deep tests | `pixels`, `star`, `fit`, `vetters` | Which star dims (difference images, faint-neighbour limit); the star's own size from Gaia + 2MASS; transit fit with free density; shape test; LEO-Vetter; TRICERATOPS | minutes, survivors only |
| 5. Verdicts | `record` | One row per star and test in the shared verdicts table, with code version and AI model | |
| 6. Report | `report` | A case folder: REPORT.md in plain language, results.json with every number | |

`pipeline` strings them together (`triage_star` marks `dup_of` on a signal that re-uses a stronger signal's dips, e.g. 3 of a planet's transits refolded at an unrelated period: it is judged with that signal, never as a new candidate); `inject` plants fake transits to measure what the chain recovers.

## Cutoffs

Never in the code. They are in frozen, versioned files in `calibration/`:

| File | Used for |
| --- | --- |
| `periodic_gates_v5.yaml` | repeating-dip gates (v5: 3-transit fix in G1_single); search cutoff per score type from the upside-down null |
| `single_transit_gates_v2.yaml` | single-dip gates; SES cutoff per duration class from the upside-down null |
| `deep_tests_v2.yaml` | pixel, density, shape and TRICERATOPS cutoffs; which tests can rule a signal out |

To change one, add a new version and register it (`python3 tools/frozen.py --add ...`).

## Honesty checks built in

- Every gate and deep test has a planted fake it must stop (`tests/test_toolkit_*.py`), and a
  "mutation canary": switching the gate off must let that fake through.
- Missing data, NaN, empty input and archive outages come out *not measured*, never *pass*.
- The search cutoffs come from running the identical search on upside-down light curves.
- Known answers: the chain must re-find TIC 38699429 and TIC 193980106 and reject TIC 278139343
  and TIC 353875121 (`searches/toolkit-validation-2026-11-26/`).
- Every verdict row carries the code version (git commit) and the AI model.

## Running a search

```bash
cd tools
python3 -m transit.pipeline search --tics my_sample.csv --out run/ --mask-above semi=S,coherent=C   # S, C from periodic_gates_v5
python3 -m transit.pipeline search --tics my_sample.csv --out run/ --invert                        # the null, same code
```
then vet and gate the peaks (`pipeline.triage_star`), run the deep tests on survivors
(`pipeline.deep_periodic` / `deep_single`), and record everything (`record.Recorder`). The
known-answer script `searches/toolkit-validation-2026-11-26/scripts/known_answers.py` is a
complete worked example of all six steps.

**Re-derive the null cutoff for every new sample** (different stars, different noise). The values in
the calibration files are for the samples named there.

## Website files

`report.write_case(..., site=dict(kind=..., run_id=..., date=..., overall=...))` also writes the
case's `case.yaml` (see `site/README.md`); a new search folder needs its entry in
`site/content/runs.yaml` (`report.run_entry(...)` builds one).

## Tests and CI

- Every pull request: `.github/workflows/ci.yml` runs `pytest tests`, `tools/frozen.py` and the website
  build with the hash-pinned `requirements.lock` and an empty data cache, and merges the PR if they pass. The fixtures are synthetic light curves and FITS cutouts
  built inside the tests, so no archive is needed.
- Every pull request is also scored by `tools/scorecard.py` (fast tier, ~4 min; `tests/test_scorecard.py`): no metric may get worse than
  `tests/scorecard_baseline.json`. Testing-flow PRs run the real-star deep tier first (`--deep`) and paste the before/after table (AGENTS.md).
- Weekly (Mondays) and on demand: `.github/workflows/known-answers.yml` re-runs the four known-answer
  stars on live data. An archive outage shows up as *unmeasured* in the job summary and does not fail
  the job; a wrong answer does.

## Known limits (26 Nov)

- **Shape test on faint stars:** with the standard light curve it often cannot rule out a larger body
  (*unmeasured*), e.g. TIC 38699429. PSF photometry from the cutouts would fix this; not built yet.
- **Fast rotators:** `periodic.prep` now divides out spot patterns faster than 3 d, separately in each 7-day stretch
  (`remove_rotation`). That cut the noise on TOI-2267's star (0.70 d) by about a quarter, but its three small planets are
  still missed: a second 0.49-d spot clock and its short seasons remain (being worked on separately).
- ~~TOI-7709.01 missed with no explanation~~ **Fixed (26 Nov).** The all-data (coherent) score used to start
  at a third of the star's typical season length; this star's seasons are 352, 26 and 78 days, so 20.92 d was
  never tried and the per-season score (4) was left to find it. The all-data score now covers every period:
  16.5 at 20.92 d, and the signal passes every gate. The 500-star upside-down run was repeated with the wider
  search: none of 559 upside-down signals passes the other gates, so the v5 cutoffs stand
  ([run folder](../searches/coherent-range-null-2026-11-26/README.md)). Cost: the search takes about twice as long.
- **The periodic cutoffs in `periodic_gates_v4.yaml` come from 500 stars.** Run the null on every new
  full sample before quoting a false-alarm rate.

## How long a candidate takes (measured 26 Nov)

About 8 minutes per repeating-dip candidate without TRICERATOPS (almost all of it the pixel test), and
13-47 minutes with it. TRICERATOPS now runs by default on every candidate the other deep tests did not rule out (`deep_periodic(run_triceratops='survivors')`), so budget the longer figure for survivors; pass `run_triceratops=False` only for a quick look, and `True` to run it even on a ruled-out signal. A single dip takes about 30 seconds. The search itself takes about 15-30 s per star (it doubled on 26 Nov when the all-data score was extended to every period).
Details per stage: [validation report](../searches/toolkit-validation-2026-11-26/REPORT.md#how-long-does-each-candidate-take),
numbers in `searches/toolkit-validation-2026-11-26/numbers.json`.
