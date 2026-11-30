# The shared search toolkit (`transit`, from DIPLO)

**Since 30 Nov 2026 the toolkit is the pinned DIPLO version** (`diplo==0.1.0` in `requirements.lock`), installed
as the Python package `transit` (with `gates`, `vetting_gates` and `lccache`); it is no longer kept in `tools/`.
Paths below such as `tools/gates.py` name the module, now inside DIPLO. Changes are made in
[derek/diplo](https://github.com/derek/diplo) and reach this project by a pin bump ([SWITCH_TO_DIPLO.md](SWITCH_TO_DIPLO.md)).

**In plain words:** every planet search in this project now runs the same tested code, in the
same order, with the same cutoffs. A new search picks a sample of stars and calls the toolkit;
it doesn't write its own search or vetting scripts. That way a bug fixed once is fixed for every
search, and every result can be compared with every other.

## The chain, in the order a signal flows through it

| Step | Module | What it does | Cost |
| --- | --- | --- | --- |
| 1. Data | `data` | Light curve and star numbers through the shared cache (`lccache`). An outage raises `Unavailable` and the star is recorded as *not measured* | < 1 s per star from cache |
| 2a. Search, repeating dips | `periodic` | Box search, two scores: per season (semi-coherent, 0.5-100 d) and all data together (coherent, 0.5 d up to 400 d or half the data span, whichever is shorter: room for 3 dips). Up to 6 peaks per score at periods to 100 d plus 3 beyond, then the strongest signal is masked and the search repeated | ~15-30 s per star |
| 2c. Search, planets around both stars of a binary | `circumbinary` | Cuts out the binary's own eclipses, then box-searches on a clock corrected for the star's swing around its partner (see below) | ~30 s per star |
| 2b. Search, single dips | `single` | 2-15 h boxes slid over each sector, score = depth / measured scatter (SES) | < 1 s per star |
| 3. Cheap gates | `vet` + `tools/gates.py` (periodic), `sgates` (single) | Already known? (TOI/CTOI/TCE, NASA confirmed planets and published catalogues such as T16, at every period ratio up to 10), odd/even, secondary, seasons, size, duration, asteroid (SkyBoT), common-mode, data quality... | seconds |
| 4. Deep tests | `pixels`, `aperture`, `star`, `fit`, `vetters`, `gaia_checks`, `star_params`, `lamost`, `pma` | Which star dims (difference images, faint-neighbour limit); whether the missing light sits on the target or a pixel away (aperture-size test, recorded only); the star's own size from Gaia + 2MASS; transit fit with free density; how oval an orbit would explain a density mismatch (information only); shape test; LEO-Vetter; TRICERATOPS (final fit, one cadence, mean of repeated runs, inputs recorded; from `deep_tests_v7` neighbours the pixel test excluded are left out inside the tool, with the all-neighbours score kept beside it); NASA's full-frame detection reports (TESS-SPOC, information only); Gaia companion and variability flags and Gaia's own star size and temperature, LAMOST spectra, the Hipparcos-Gaia motion wobble (information only, [DATA_SOURCES.md](DATA_SOURCES.md)) | minutes, survivors only |
| 5. Verdicts | `record` | One row per star and test in the shared verdicts table, with code version and AI model | |
| 6. Report | `report` | A case folder: REPORT.md in plain language, results.json with every number | |

`pipeline` strings them together (`triage_star` marks `dup_of` on a signal that re-uses a stronger signal's dips, e.g. 3 of a planet's transits refolded at an unrelated period: it is judged with that signal, never as a new candidate); `inject` plants fake transits to measure what the chain recovers.

Three shared pieces every search uses, so that real and upside-down runs are judged the same way (method audit, finding 4):

- `pipeline.candidate_rows(rows)` turns a star's vetted rows into its list of candidates: the same signal seen by both search scores becomes one row (it passes if either score's row passes), and a signal that only re-uses a stronger signal's dips (`dup_of`) is set aside. Use it for the real run **and** the upside-down run; never write this step again in a search script.
- `pipeline.null_cutoffs(inv_rows_by_star, cal)` sets the search-score cutoffs from an upside-down run with that same rule, never below the frozen cutoff, and returns the upside-down signals that pass every other gate. Record those with `Recorder.null_survivor(...)` so the project's false-alarm count is one query (`python3 tools/tries.py` writes [TRIES.md](TRIES.md)).
- `holdout.run` (in `deep_periodic` with `deep_tests_v6`): fits the period and timing on half of the observed dips and looks for the other half where they must fall, both ways round. It is recorded and shown (`holdout.split_half`) and cannot change a verdict yet.

`inject.physical_draw` and `inject.transit` plant fakes with a realistic shape (limb-darkened, any crossing point up to the star's edge, mostly small); the box fakes stay for comparison with earlier runs.

## Already known? Extra catalogues

`known.EXTRA_LISTS` adds lists that ExoFOP's TOI/CTOI lists don't cover: NASA's confirmed planets (Exoplanet
Archive `pscomppars`, refreshed daily; about 3,100 host stars are not TOI hosts) and the T16 Planet
Hunt (Roth et al. 2026, ApJS 284, 19): 11,143 repeating and 411 single-dip candidates from TESS year 1,
of which only 19 were CTOIs on 2026-11-26. Its two tables are downloaded once from Harvard Dataverse
(doi:10.7910/DVN/CWEUGW) into the shared cache (`lists/t16_roth2026/`, refreshed yearly). A T16 star
counts as a known host, and its period joins the n/m <= 10 period match. If a list can't be loaded the
answer is *not measured*, never "new". To add a catalogue, append `(name, loader)`; a loader returns
columns `tic, period, t0, label` and `attrs['fetched_utc']` (see `load_t16`), with a planted-star test.

## Amateur follow-up selection

`followup` picks stars an amateur telescope could check from the ground (cutoffs in
`calibration/followup_v1.yaml`): `followup.stars(df)` before a search (TESS mag 12.5 or brighter,
optionally Dec -30 or higher for northern observers), and `followup.signal(tmag, depth_ppm, dur_h)` after
it (at least 3,000 ppm, at most 6 h, and ExoClock's ground S/N of 6 with a 12-inch telescope). It is a
choice of which stars to look at and a label for case pages, never a test that rules a signal out.

## Planets around both stars (`circumbinary`)

A planet that circles both stars of a close pair does not cross its star on a steady beat. The star it
crosses is itself swinging around its partner, so each crossing comes up to a day or more early or late
and lasts longer or shorter. The ordinary repeating-dip search cannot stack such dips, and looking for
each dip on its own leaves each one too weak (that is how the first circumbinary hunt missed the known
planet TOI-1338 b).

`circumbinary.search` first measures the binary from its own eclipses (period re-fitted, eclipse times,
and the eccentricity implied by where the second eclipse falls), cuts the eclipses out and divides out
the binary's smooth brightness wave. It then moves every timestamp by where the star was at that
moment, `u = t - A s(t)`, for a grid of trial "swing sizes" A. On that corrected clock the crossings
are evenly spaced and all the same length again, so the ordinary box search can add them up. Physics
caps the swing size (`full_swing`), so the search cannot shift dips freely to manufacture a signal.

Each peak is then measured on the ordinary clock (`circumbinary.vet`). The unit of evidence is the
*passage*: one trip of the planet across the line of sight. Around a fast binary one passage can hold
several crossings a few hours apart, and a single flare or glitch can fill all of them, so crossings
within a passage are counted once. The gates in `calibration/circumbinary_gates_v1.yaml`
(`circumbinary.gate`) then ask for: a star that is not already a TOI/CTOI host; not a strictly periodic
signal at a whole or half multiple of a SPOC TCE on the star (those are found with no clock correction
and are the TCE again); at least 3 passages, 3 of them each showing their own dip; no single passage
carrying the signal; at most a third of the predicted passages empty; crossings spread over the
binary's cycle (leftovers of the binary's own eclipses always fall at the same binary phase); and a
combined signal above the upside-down null of the same sample (51.7 with 3-4 passages, 19.38 with 5
or more).

Validation and limits: [searches/TTS-0028](../searches/TTS-0028/REPORT.md). Two fixes for lone strong events (masking them, capping each
point's weight) were tested on the 282 binaries and not adopted:
[report](../searches/TTS-0028/capped-experiment-2026-11-28/REPORT.md).
In short: it needs three or more passages in the data, assumes the planet circles steadily in the
binary's plane, and loses planets whose period is a whole multiple of the binary's.

## Cutoffs

Never in the code. They are in frozen, versioned files in `calibration/`:

| File | Used for |
| --- | --- |
| `periodic_gates_v6.yaml` | repeating-dip gates (v5: 3-transit fix in G1_single; v6: starspot-echo gate G1_echo); search cutoff per score type from the upside-down null |
| `single_transit_gates_v2.yaml` | single-dip gates; SES cutoff per duration class from the upside-down null |
| `single_transit_gates_v3.yaml` | single-dip gates v3 (29 Nov, never used): SES cutoff sized by the number of stars searched; quiet-star C10 cut 5.0 |
| `single_transit_gates_v4.yaml` | single-dip gates, current (30 Nov): v3 rules with six searches pooled (`sgates.ses_cutoffs`, never below the own null); 24.5 under 6 h for a 400-star search |
| `prereg_null_v1.yaml` | `prereg.run`, test `null.prereg`: fixed-period noise test for a signal whose ephemeris was public before the data; only data after the prediction; beside the whole-range null, never instead of it for a blind find |
| `pma_v1.yaml` | when a bright star's motion changed between Hipparcos and Gaia (an unseen companion); information only |
| `lamost_v1.yaml` | when a LAMOST spectrum disagrees on temperature or surface gravity, or shows the star's speed changing; information only |
| `circumbinary_gates_v1.yaml` | circumbinary gates; combined-signal cutoff from the upside-down null of the 282 binaries |
| `star_params_v1.yaml` | when our star size or temperature disagrees with Gaia DR3's own; information only |
| `gaia_flags_v1.yaml` | Gaia DR3 flags shown for survivors (RUWE, double image, orbits, eclipsing binaries, RV scatter, variability); information only |
| `deep_tests_v6.yaml` | pixel, density, shape and TRICERATOPS cutoffs (mean of 20 runs on the final fit; FPP and NFPP both needed to validate); which tests can rule a signal out; the aperture-size test's settings (recorded only, cannot change a verdict); the Gaia tests that rule a signal out on a clear warning but never hold one back (`rule_out_tests`); the held-out check's settings (`holdout`, recorded only: v6 is v5 plus this) |
| `deep_tests_v7.yaml` | as v6, plus `triceratops.drop_pixel_excluded`: a neighbour is left out of TRICERATOPS's nearby-star scenarios only if the pixel test passed, fitted that star worse than the target by Δχ² > 25, and the Gaia and TIC entries are clearly the same star (2", 0.5 mag); 5 extra runs with every neighbour in are recorded (`vetters.pixel_drops`) |
| `deep_tests_v8.yaml` | as v7, plus `density_match.profile`: the density test is judged from a profile of the transit fit over density (`fit.density_profile`) instead of the sampler's ± error, which depended on the starting guess for small planets. The `tools/transit` / `diplo` command uses v8 (it used v6 before, so it also picks up v7's TRICERATOPS neighbour step) |
| `kepler_v2.yaml` | Kepler/K2 second look at survivors (information only; v1 kept for the record) |

To change one, add a new version and register it (`python3 tools/frozen.py --add ...`).

## Honesty checks built in

- Every gate and deep test has a planted fake it must stop (`tests/test_toolkit_*.py`), and a
  "mutation canary": switching the gate off must let that fake through.
- Missing data, NaN, empty input and archive outages come out *not measured*, never *pass*.
- The search cutoffs come from running the identical search on upside-down light curves.
- Known answers: the chain must re-find TIC 38699429 and TIC 193980106 and reject TIC 278139343
  and TIC 353875121 (`searches/TTS-0013/`).
- Every verdict row carries the code version (git commit) and the AI model.

## Running a search

```bash
cd tools
python3 -m transit.pipeline search --tics my_sample.csv --out run/ --mask-above semi=S,coherent=C   # S, C from periodic_gates_v6
python3 -m transit.pipeline search --tics my_sample.csv --out run/ --invert                        # the null, same code
```
then vet and gate the peaks (`pipeline.triage_star`), run the deep tests on survivors
(`pipeline.deep_periodic` / `deep_single`), and record everything (`record.Recorder`). The
known-answer script `searches/TTS-0013/scripts/known_answers.py` is a
complete worked example of all six steps.

**Re-derive the null cutoff for every new sample** (different stars, different noise). The values in
the calibration files are for the samples named there.

## Installing it elsewhere (DIPLO)

The toolkit is the stand-alone package DIPLO ([STANDALONE.md](STANDALONE.md)): `pip install "diplo[leo]"`, or
here the pinned version from `requirements.lock`. An installed
copy carries the frozen cutoff files inside it (`transit/_calibration`); every module finds them through
`transit.paths.CAL_DIR`, which in this repository is `calibration/`. Load cutoffs through it, never through a
path built from `__file__`. Outside the repository the version stamp is the package version, not a commit.

## Website files

`report.write_case(..., site=dict(kind=..., run_id=..., date=..., overall=...))` also writes the
case's `case.yaml` (see `site/README.md`); a new search folder needs its entry in
`site/content/runs.yaml` (`report.run_entry(...)` builds one).

## Tests and CI

- Every pull request: `.github/workflows/ci.yml` runs `pytest tests`, `tools/frozen.py` and the website
  build with the hash-pinned `requirements.lock` and an empty data cache, and merges the PR if they pass. The fixtures are synthetic light curves and FITS cutouts
  built inside the tests, so no archive is needed.
- Every pull request is also scored by `tools/scorecard.py` (fast tier, about 10 min on 4 cores, in its own CI job; `tests/test_scorecard.py`; skipped for PRs that change only cases, reports, docs or the website): no metric may get worse than
  `tests/scorecard_baseline.json`. Testing-flow PRs run the real-star deep tier first (`--deep`) and paste the before/after table (AGENTS.md).
- Weekly (Mondays) and on demand: `.github/workflows/known-answers.yml` re-runs the four known-answer
  stars on live data. An archive outage shows up as *unmeasured* in the job summary and does not fail
  the job; a wrong answer does.

## Known limits (26 Nov)

- **Shape test on faint stars:** with the standard light curve it often cannot rule out a larger body
  (*unmeasured*), e.g. TIC 38699429. PSF photometry from the cutouts would fix this; not built yet.
- **Fast rotators:** `periodic.prep` divides out spot patterns faster than 3 d, separately in each 7-day stretch
  (`remove_rotation`), up to three per stretch (TOI-2267 is two stars with 0.70-d and 0.49-d spot clocks), and
  on a star spotted in at least half its stretches it halves the running-median window when that is still at
  most half a spin. TOI-2267's three signals are now found and pass. What remains: a planet whose period is a
  whole multiple of the spin is removed with the spots; under the shorter window a 1.5-hour dip loses about a
  tenth of its depth; on stars spinning faster than about half a day nothing extra is done
  ([report](../searches/TTS-0027/README.md)).
- **Long orbits (20-400 d) are found but often score below the cutoff.** Until 27 Nov the search stopped at
  100 days. It now goes to 400 days, which finds more long-period planets (planted fakes at 20-200 d: 29 of 40
  found, was 21; known 20-200 d TOIs: 41 of 49, was 38), but at long periods a few chance dips in the noise score as high as a real planet with 3-5
  dips, so many of the new finds stay under the all-data cutoff (passing: 14 of 40, unchanged). A score that
  ignores the single strongest dip helped little in a first try ([report](../searches/TTS-0053/README.md)).
- **The periodic cutoffs in `periodic_gates_v4.yaml` come from 500 stars.** Run the null on every new
  full sample before quoting a false-alarm rate.

## How long a candidate takes (measured 26 Nov)

About 8 minutes per repeating-dip candidate without TRICERATOPS (almost all of it the pixel test), and
13-47 minutes with it. TRICERATOPS now runs by default on every candidate the other deep tests did not rule out (`deep_periodic(run_triceratops='survivors')`), so budget the longer figure for survivors (with `deep_tests_v5` the score is the mean of 20 runs: about 40 minutes for TIC 38699429.01 on 27 Nov, 100 s per run); pass `run_triceratops=False` only for a quick look, and `True` to run it even on a ruled-out signal. A single dip takes about 30 seconds. The search itself takes about 15-30 s per star (it doubled on 26 Nov when the all-data score was extended to every period); on long-baseline stars the 27 Nov extension to 400 days adds more, plus up to 3 more peaks per score to vet (500-star upside-down run: about 3.5 hours on 4 cores).
Details per stage: [validation report](../searches/TTS-0013/REPORT.md#how-long-does-each-candidate-take),
numbers in `searches/TTS-0013/numbers.json`.
