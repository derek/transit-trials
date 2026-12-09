# Blind tests

**In short.** A blind test measures how good our independent work is by writing the answer down before looking at the
real one, then scoring it by a rule that was fixed first. Written 3 Dec 2026 after two Gaia DR4 tests (PDS 70 on
2 Dec; Gaia 2421123474787861120 on the evening of 2 Dec) and one multi-star set (BH-DR4, running). The test on
2421123474787861120 scored 12 hits, 5 near, 1 miss, but it was not fully blind: the data pull also read ESA's own list of
exoplanet candidates, and the Hipparcos rows printed an HD name and a spectral type. This page fixes that, and the kit
in [`tools/blindkit.py`](../tools/blindkit.py) does the parts a person or a helper should not have to remember.

How many sealed grades are left on each set and group: [BLIND_GRADES_LEFT.md](BLIND_GRADES_LEFT.md) (refreshed with `tools/blind_grades_left.py`). Sealed grades are spent last, after DIPLO's exam ladder (planted fakes, then the open practice half).

Three patterns are in use. Pick one:

| Pattern | Use it when | Example |
|---|---|---|
| **A. One star, two stages** | Derek hands over one star and says "blind" | Gaia 2421123474787861120 (3 Dec) |
| **B. A set of anonymised stars** | We want counts (how often right) | BH-DR4, 60 orbits, key sealed by a separate thread |
| **C. The pipeline against settled answers** | Testing our own method | TTS-0057, 40 TOIs ([searches/TTS-0057](../searches/TTS-0057/README.md)) |

Rules for all three:

- **Write the answer first, seal it, then look.** The seal is a SHA-256 of the prediction file.
- **The scoring rule is fixed before the look.** No re-reading the rule after the answer is known.
- **Report every item, misses included**, with a 95% range on any fraction from fewer than about 200 trials (Wilson).
- **A blind sample is spent once its answers are seen star by star.** Don't tune a test on it afterwards; check any fix on fresh stars
  (same rule as [FRESH_SCORECARD.md](FRESH_SCORECARD.md) and the TTS-0057 note).
- **Unmeasured is not a miss and not a hit.** If DR4 has no value for a prediction, it is *unmeasured* and is left out
  of the counts and the Brier score, with its line kept in the report.
- **No answer keys in the repository.** It is public. Keys stay in the project files; the repository holds only the hash.

## Pattern A: one star, two stages

### Before Stage 1: set the walls

Say in the first line of the Stage 1 file what is off limits. The default is: no web search, no literature, no SIMBAD
or name look-ups, no ESA announcement or highlight pages, no candidate or verification lists, no other threads'
files or project memory about the star, no DR4 data of any kind.

### Stage 1: gather inputs with the blind-mode reader

```bash
python3 tools/blindkit.py resolve <DR3 source_id> --out stage1/
python3 tools/blindkit.py fetch-prior <DR3 source_id> --out stage1/
```

`resolve` does the id work first: the star's DR4 id (through DR4's `dr3_neighbourhood`), its DR2 id (through
DR3's `dr2_neighbourhood`, on Heidelberg's copy of the archive or ESA's), and every other source each cross-match
lists near it. **Both tables give `angular_distance` in milliarcseconds**; `resolve.json` and the printout give each
distance in mas and in arcsec, so a value like 1920 reads as "1.9 arcsec, a possible companion", not "far away"
(that misreading hid a 1.9 arcsec companion of the 5 Dec blind-test star at Stage 1). `fetch-prior` takes its DR2 id
from the same look-up (the nearest row) instead of assuming it equals the DR3 id, which was wrong for that star;
`--dr2-id` overrides it. The archive's query service is allowed for this one fixed id question and nothing else
(tested).

This reads DR3 `gaia_source` and `nss_two_body_orbit` and DR2 (with radial velocity) from ESA's bulk files, and the
Hipparcos rows from NASA's HEASARC copy. It **strips every column that names the star** (HD and HIP numbers,
Tycho, designations, spectral type) and every text value that contains a catalogue name, and prints what it
dropped. Every address goes through an allow-list; anything else is refused. Every read is logged to
`access_log.jsonl`, which goes next to the Stage 1 file so a reader can see what was opened.

What leaked on 2 Dec, and what now stops it:

| Leak | Cause | Now |
|---|---|---|
| ESA's `gaia_exoplanet_candidates` row, which gives the name "Gaia-14" | "all tables for this star" bulk read | The reader has no "all tables" mode. DR4 tables must be named and each is checked against the list below. `Performance_verification/*` and anything with "candidate" in the address is refused (tested). |
| HD name and spectral type G3/G5V | Hipparcos rows read verbatim | `strip_identifiers` removes them; a test fails if it stops doing so |
| TIC and Hipparcos rows can carry HIP, HD, Tycho | same | same function; run it on any pre-DR4 table before looking at it |

The star's own TIC or HIP number is not a leak by itself, but looking it up in SIMBAD is. If Derek gives a Gaia id, the
Stage 1 author may use that id and nothing else that identifies it.

**DR4 tables a blind test may open** (the allow-list): `nss_two_body_orbit`, `nss_multiple_orbits`, `nss_masses`,
`nss_acceleration_astro`, `all_source_astrometry`, `all_source_photometry`, `all_source_rvs`, `ap_xp`, and ESA
DataLink epoch data (`EPOCH_ASTROMETRY`, `EPOCH_PHOTOMETRY`, `EPOCH_RV`). Since 5 Dec 2026 the bulk copy of epoch
astrometry (`Golden_sample/EpochAstrometryGoldenSample`) is allowed as a second source for that epoch data only, when
DataLink fails (it returned HTTP 500 during the 5 Dec blind test); no other `Golden_sample` folder is. One addition to the list the coordinator gave:
`dr3_neighbourhood`, an id-to-id cross-match with no names, because a star's DR4 number can differ from its DR3 number
(GJ 82's did, TTS-0156): always go through `dr3_to_dr4`, never assume the numbers are equal.

### Stage 1: write predictions the scorer can check

Prose for people, plus a `predictions.json` next to it for the scorer. Each prediction has:

```json
{"id": "P", "claim": "Inner period", "kind": "interval", "lo": 34.533, "hi": 34.555,
 "p": 0.8, "near_fraction": 0.0005, "dr4_column": "nss_two_body_orbit.period"}
{"id": "T", "claim": "A third, wider body exists", "kind": "event", "expected": true,
 "p": 0.4, "dr4_column": "nss_multiple_orbits (any outer orbit row)"}
```

- **A numeric interval** with the probability `p` that the DR4 value lands inside it (not "about", not "roughly").
- **The DR4 column it will be checked against**, written down before DR4 is opened. If you cannot name one, the claim
  is not testable and goes in the prose only.
- A yes/no claim has `kind: event` and `expected`.
- Rank competing explanations in the prose and give each its probability; the top one also goes in as an event.
- `score` refuses a file whose predictions lack an id, a probability strictly between 0 and 1, a column, or a valid range.

### Seal, post, commit, then wait for the go

```bash
python3 tools/blindkit.py seal STAGE1.md --test <name> --note "what is sealed"
python3 tools/blindkit.py seal predictions.json --test <name>
```

1. The command appends a row to [`blind_tests/SEALS.csv`](blind_tests/SEALS.csv) and prints the hash line.
2. **Post that line in the thread chat before the go.** The chat time is the first independent timestamp.
3. **Commit `SEALS.csv` and let it reach main** (a one-line PR, or on the thread's open PR). The first commit on main
   that holds the row is the second timestamp; GitHub writes it when it merges, so nobody running the test can set it.
4. Wait for Derek's go. Stage 2 starts only after it. (On 2 Dec the order was: write 01:26 UTC, go, DR4. Same here.)

Since 6 Dec 2026 the tool enforces step 3: `fetch-dr4 --test <name>` and `score --log <name>` refuse until every seal
of that test is on main (`python3 tools/blindkit.py proof <name>` shows each seal and the time it reached main). Two
earlier seals (the HIP 72 star and BH-DR4) were written into the registry after the answers were opened; the
evidence that their predictions came first is in [`blind_tests/SEAL_EVIDENCE.md`](blind_tests/SEAL_EVIDENCE.md).

`python3 tools/blindkit.py verify STAGE1.md` later says whether the file still matches. A changed prediction is a new
file name and a new, visible row; the tool refuses to reseal the same name.

### Stage 2: DR4, then scoring, then everything else

1. `python3 tools/blindkit.py fetch-dr4 <DR4 source_id> --test <name> --out stage2/ --epoch EPOCH_ASTROMETRY EPOCH_PHOTOMETRY`
   (the DR4 id is found through `dr3_to_dr4`, not by reusing the DR3 number).
2. Score with the fixed rule (next section) **before** reading anything else about the star.
3. Only then: ESA's announcement and candidate lists, SIMBAD, the literature look-up, other threads' work. Write down
   what these add, and flag clearly where the answer was already public (tier: *Known system*).
4. Report: the result in the first sentence, the scorecard with every item, then the access log.
5. Add the stated probabilities to the calibration log (below).

### The scoring rule (fixed here; changing it needs a new version of `blindkit.py`)

- **Hit:** the DR4 value is inside the predicted range (edges count as inside).
- **Near:** outside, but by no more than 1 DR4 standard error, or by no more than 10% of the nearest edge. A prediction
  may seal a tighter `near_fraction` (a period known to 0.01% should not get 10% slack).
- **Miss:** anything else.
- **Unmeasured:** DR4 has no value. Not counted.
- **Yes/no claims:** hit if it matches, otherwise miss; no "near".
- **Brier score:** the mean of (stated probability minus outcome) squared; a hit is 1, near and miss are 0. Always
  saying 50% scores 0.25; lower is better.

```bash
python3 tools/blindkit.py score predictions.json truth.json --log <test-name>
```

`truth.json` is `{"P": {"value": 34.5465, "sigma": 0.0014}, "T": {"value": true}}`, filled from the DR4 columns the
predictions named.

## The calibration log

[`blind_tests/CALIBRATION.csv`](blind_tests/CALIBRATION.csv) keeps every stated probability against what happened, across
tests. `python3 tools/blindkit.py calibration` prints the Brier score and a stated-vs-hit table with 95% ranges.

First entries (the five probabilities Stage 1 stated for 2421123474787861120, all hit): Brier 0.202, which beats 0.25
only a little. Stated 55%, 85%, 95%, 40%, 35%, all came true. PDS 70 (2 Dec) also read as too cautious. Five points
cannot show a trend: the 95% range for "5 of 5" is 57-100%. Read it as: the pattern is worth watching, not yet a rule.
PDS 70 is not in the log because its confidences were not written as numbers.

How to read it later: if hits happen far more often than the stated probabilities, we are over-cautious (the tests are
more informative than we credit); if far less, over-confident. Either way the fix is to the habit of stating
probabilities, never to the tests themselves.

## When the usual servers are down

| Need | First | If it fails |
|---|---|---|
| DR4 tables | ESA bulk Parquet (`fetch-dr4`) | Heidelberg TAP (but never the "all tables" shape) |
| DR3 `gaia_source` | ESA bulk CSV (`fetch-prior`; one file, streamed, about 30 s) | Heidelberg TAP |
| DR3 `nss_two_body_orbit` | ESA bulk CSV | Heidelberg TAP |
| DR2 radial velocity | ESA bulk CSV (`gaia_source_with_rv`) | none needed: it is a cross-check |
| Hipparcos | NASA HEASARC (`hipparcos`, `hipnewcat`), strip names | CDS VizieR, strip names |
| DR3 -> DR2 id (`resolve`, `fetch-prior`) | Heidelberg TAP, `dr2_neighbourhood` only | ESA TAP, same query; both down = unmeasured |
| Epoch astrometry | ESA DataLink (`fetch-dr4 --epoch EPOCH_ASTROMETRY`) | ESA bulk Parquet `Golden_sample/EpochAstrometryGoldenSample` (same rows; most stars, not all). `epoch_source.json` and the access log say which answered |
| Epoch photometry | ESA DataLink | unmeasured; say so |
| Epoch radial velocities | none worked on 2 Dec (no retrieval type found) | unmeasured |

ESA TAP returned 429 and CDS was down on 2 Dec. The bulk files and HEASARC answered on 2 Dec and in the live check of this kit on 3 Dec. A server outage is
**unmeasured, never a pass**.

### DIPLO would not install on the test machine

I could not reproduce it. On 3 Dec, in a fresh Python 3.13 environment on a cloud machine,
`pip install --require-hashes -r requirements.lock` followed by `diplo-setup` completed, `fbpca` included, and TRICERATOPS
imported. `fbpca==1.0` has no wheel on PyPI, so pip builds it on the spot; that build step is the likeliest thing to
fail on another machine (pip must fetch `setuptools` into a temporary build environment, which fails if pip points at an
index it cannot reach, for example the expired work indexes noted for Derek's Mac). Unverified. Two ways round it, neither
tested on the failing machine: install the build tools first and skip the isolated build (`pip install setuptools wheel`,
then `pip install --no-build-isolation fbpca==1.0`), or use `uv pip install --default-index https://pypi.org/simple`.
**Stage 1 does not need DIPLO**: the kit needs only numpy, pandas, pyarrow, requests and healpy (healpy only for
`dr3_to_dr4`). If the failure is seen again, keep the full pip error and add it to `docs/TROUBLESHOOTING.md` in
`derek/diplo` (its rule for install problems).

## Pattern B: an anonymised set of stars (BH-DR4 is the example)

Used when we want to know how often we are right, not just whether one call was. This section describes the set that
exists; the thread running it owns it and nothing here changes its files.

- **Two jobs, two sessions.** A *sealing* session draws the stars, anonymises them and writes the key. A *solving*
  session sees only `input/BT-NN/`. The solver never opens `sealed/answer_key.json`; the sealer does not solve.
- **Strip what identifies a star:** source ids, positions, names and solution-type labels. Keep the measurements
  (the BH-DR4 inputs hold orbit elements, epoch astrometry, mean G, colour, parallax).
- **Hash everything before solving.** `python3 tools/blindkit.py hashes <set folder>` writes `HASHES.txt` for every file,
  the key included. Register the key's hash in `blind_tests/SEALS.csv` and post it in chat before the solver starts.
  (BH-DR4's inputs and `HASHES.txt` were committed to `blind-test/BH-DR4/` in PR #387, so that hash already has a repository
  timestamp; its row and the 2421123474787861120 Stage 1 row were added to `SEALS.csv` on 3 Dec from the files as they
  were, and the key was not opened. Inputs and hashes go in the repository, never the key.)
- **Write one call per star as a prediction in the same format as pattern A** (an `event` with a probability and the
  column the key will be checked against), seal it, and only then ask for the key. Scoring and the calibration log are
  the same tools.
- **Report all stars, misses included, with the Wilson range**, and note what the sample cannot say (what kinds of
  stars it holds).
- **The set is spent after scoring** (TTS-0057 rule).
- **A set must not contain anything from a list the solver may read.** Check this before sealing: if the solver is
  allowed to see ESA's candidate or verification list, the stars cannot be drawn from it.

## Pattern C: the pipeline against settled answers (TTS-0057)

The older pattern, which still suits testing our own method rather than an astronomer's judgement:

- **A written pre-registration, hashed, whose hash seeds the random draw.** Nothing in it can change after the draw
  without changing the stars.
- **The method frozen to a commit**, run from a separate checkout so later fixes cannot leak in.
- **Pass marks written down first** (C1: keeps clearly more real planets than false positives; C2: no false positive at
  "Strong candidate").
- **A deviations log** (`DEVIATIONS.md`) with date and reason; every result is reported both ways when a deviation
  matters.
- **The answer key is sealed outside the repository**; its hash is in `HASHES.txt`.
- **A re-score after a fix is not a fresh blind test.** Say so in the headline; only a new sample counts.

TTS-0057 failed its own pass mark (C1), which is what such a test is for.

Its successor is **fresh blind set A** ([TTS-0195](../searches/TTS-0195/README.md), 5 Dec 2026): 140 never-used settled TOIs, sealed, graded once per release (0.8, then 0.9) by [GRADING.md](../searches/TTS-0195/GRADING.md).

Then **fresh blind set B** ([TTS-0199](../searches/TTS-0199/README.md), 6 Dec 2026): 158 never-used TOIs, 78 planets confirmed both by TFOPWG and in the NASA Exoplanet Archive and 80 TFOPWG false positives, sealed, graded once per release and mode (0.10, 0.11, 0.13; `given` and `search` modes) by [GRADING.md](../searches/TTS-0199/GRADING.md).

Then **fresh blind set C** ([TTS-0209](../searches/TTS-0209/README.md), 6 Dec 2026): 108 TOIs for the redesigned
restless-star change only.

Then **fresh blind set D** ([TTS-0228](../searches/TTS-0228/README.md), 7 Dec 2026): 281 TOIs grouped by planet size
(group `single`, for the search-mode fix) and planets on multi-planet stars (group `multi`, for Peel), each group graded
once per mode by [GRADING.md](../searches/TTS-0228/GRADING.md). It used up every never-used confirmed planet.

Then **fresh blind set E** ([TTS-0231](../searches/TTS-0231/README.md), 7 Dec 2026): 261 TOIs, the first set built with
the used-versus-lightly-touched rule below. 192 confirmed planets (112 lightly touched, 80 development half, none never
named) and 69 false positives, in groups `giant`, `small` and `multi` with ten grades each per mode
([GRADING.md](../searches/TTS-0231/GRADING.md)). Only the `giant` group has the stars to show a small change.

Then **fresh blind set F** ([TTS-0271](../searches/TTS-0271/README.md), 9 Dec 2026): the first set from outside the TESS list.
386 sealed Kepler objects (186 confirmed planets, 200 false positives) and an open 155-star development half, drawn before
any Kepler reader exists, so the work that builds the reader cannot leak into the exam. About 1,400 planets and 3,300 false
positives stay undrawn as the supply for later sets. Same reusable grading (ten per group and mode).

### Reusable grading (from 7 Dec 2026)

**In plain words.** A sealed set used to be spent by one grade. What spends it is not the scoring but people reading
which stars failed: the next fix is then shaped by those stars, and a second grade on them flatters it. If only
totals ever come out, the same stars can grade several changes. Derek chose this on 7 Dec 2026, when no never-used
confirmed planet was left and one grade per set had become the limit on DIPLO's science pace. It applies to sets C
and D (their `DEVIATIONS.md`) and to every later set. The idea is the "reusable holdout" used for machine-learning
leaderboards (Dwork and others 2015; Blum and Hardt 2015).

- **Ten grades per group and mode.** Every run of a set's `score.py` counts, a failed or repeated one too.
  [`tools/blind_budget.py`](../tools/blind_budget.py) counts them and refuses the eleventh (tested). Quote "grade N of
  10" next to every result.
- **Per-star results are sealed.** They are written to the set's `sealed/per_star/` folder in the project files and
  nobody opens them, or works out which stars flipped, while the group is active.
- **Totals only, against marks written first.** The plan with its pass marks is registered before the run, as before.
- **A failed grade is fixed on other stars** (a retired set, the development half), never by trying variants against
  the sealed set: each try is a grade.
- **Retirement.** A group is retired when its budget is used, when anyone opens its per-star results, or when the
  **wear check** fails: whenever a newer sealed set exists, a release graded on both is compared, and an older set
  that does better with 95% ranges that do not overlap is retired. `python3 tools/blind_budget.py retire <set folder>
  <group>-<mode> "why"` records it; `status` lists what is left. A retired group is never graded again, and only then
  may its stars be studied.
- **What it cannot promise.** Ten is a judgement, not a proof. Totals still tell a little each time, so a result on
  a much-used group weighs less than one on a fresh group, and the wear check is the guard.

### What counts as used (from 7 Dec 2026)

**In plain words.** A sealed set draws only stars the project has not used. Through set D, "used" meant "named
anywhere": in the repository, the project files or the verdicts table. That is safe but wasteful. An audit on
7 Dec 2026 found that of 1,286 stars with a confirmed planet on NASA's TOI list, 720 were really used, 317 were named
nowhere (sets A to D drew from these) and **249 were only lightly touched**: named because a list was matched
against them or because a different kind of study ran on them (eclipse or transit timing, a Kepler cross-check, a Gaia
look-up). The transit search and its vetting tests never ran on those, and no setting was chosen with them. For
false positives the counts are 650, 609 and 60. Derek chose to free the lightly touched stars for a set E.

- [`tools/blind_use.py`](../tools/blind_use.py) sorts every named star into **used** or **lightly touched**. Both of
  its lists are allow-lists: the places whose work was only a list match or a timing study, and the verdict-table
  test families that do not judge a transit. Anything not on a list means *used*, so a new search folder or a new
  test can only make a star used, never free it by accident (tested).
- A lightly touched star may enter a sealed set. It is **always reported apart** from never-used stars, like the
  development half, and the set's rules say how many of each it holds.
- Adding a place or a test family to the allow-lists needs a reason in the file and a line here; it is never done
  to make a particular set bigger.
- What it cannot promise: the allow-list of places is by folder, and one project folder (`discovery-tess-planets`)
  holds both timing work and old searches. Stars searched there have verdict rows and are caught by the row check;
  a star searched there with no verdict row would slip through. None is known.
- The counts above are before a set's own filters (period, size, enough TESS data, confirmed in the NASA Exoplanet
  Archive), which kept about three quarters of set D's pool: expect roughly 190 planets.

`python3 tools/blind_use.py count <each earlier set's inputs folder>` prints the totals and never a star.

### A fresh set every month, when there are enough new answers (from 6 Dec 2026)

Each science release uses up part of a sealed set, and after set C almost no never-used settled TOIs are left. New
answers keep arriving: the TESS follow-up team settles TOIs every week, and the NASA Exoplanet Archive confirms planets.
So a monthly scheduled task ("Seal a fresh blind set", [SCHEDULE.md](SCHEDULE.md)) does this, with no one watching:

1. **Count first, open nothing.** Copy the newest set's `scripts/build_inputs.py` and `draw.py` into a scratch folder
   (not the repo) and run only the eligibility count: TOIs now confirmed twice (CP/KP in the TOI list *and* in the
   Exoplanet Archive's confirmed table at the same period) or settled false positives (TFOPWG FP), minus every star the
   project has used (the same exclusion scan as set C, across every project folder, the verdicts table and both
   repositories, plus every earlier set's sample and frozen inputs).
2. **Too few: stop.** Under 40 planets or under 40 false positives eligible: write one line with the counts and the
   date to `/mnt/project-files/blind-test/SUPPLY.md` and stop. Nothing is drawn, so nothing is spent.
3. **Enough: build the next set the same way as set B.** Take the next search number and the next letter (set D,
   FBS-D, blind ids FB4-NNN). Copy the newest set's PREREGISTRATION.md, list what differs at the top (supply, strata,
   size), and commit and push the rules with `prereg/HASHES.txt` **before** drawing. Draw, seal the key in
   `/mnt/project-files/blind-test/FBS-<letter>/sealed/` (never in the repo; never opened except by its `score.py`),
   register the seal in `docs/blind_tests/SEALS.csv`, write GRADING.md and open one results PR (sample with blind ids
   only, counts, hashes; runs.yaml entry; a line in this list above).
4. **Which release it grades is not decided here.** The set says only which data groups it covers. A science thread
   names its set and its bar in its plan before running anything, as now; the first thread to register a plan on a
   group spends that group for its release.

The same walls hold as for every set: DIPLO is never run on the set while it is built, no star or answer is named in
the repo, and a re-score after a fix is not a fresh test.

## What this kit does not do

- It does not check that a Stage 1 author *obeyed* the walls on the web or in memory; that is by honest disclosure
  at the top of the Stage 1 file, as on 2 Dec. The access log covers only what went through the kit.
- The DataLink path (`--epoch`) could not be tested when this was written: this session's network does not reach
  `gea.esac.esa.int` (the request failed before it got an answer). It uses the same request as the day-one scripts, with
  the retrieval type checked against the allow-list. Run it once on a finished test star before trusting it.
- DataLink `EPOCH_RV` is on the allow-list in case ESA adds it; it is untested, because it did not work on 2 Dec.
- The reader reads Parquet by HTTP range requests; if ESA changes the folder names, `fetch-dr4` stops with an error
  rather than returning an empty table, and that error is *unmeasured*.
