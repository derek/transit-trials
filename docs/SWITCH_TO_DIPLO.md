# Switching Transit Trials to DIPLO

Transit Trials stops using its own copy of the toolkit and installs one exact DIPLO version instead. This file is
the checklist for that switch: what has to be true first, what the switch pull request changes, and how to go
back. The rules behind it are in [DECISIONS.md](DECISIONS.md) (28-30 Nov 2026): the switch happens at a 0.x
release (the first is 0.1.0), and only when DIPLO gives the same results.

## 1. Before the switch (all must be true)

| # | Check | How it is checked | Where it stands |
| --- | --- | --- | --- |
| 1 | The code is the same in both repositories, apart from the version line | `python3 scripts/drift.py <transit-trials folder>` in derek/diplo prints "identical"; DIPLO's DRIFT.md has no open rows except the version line | **done**: identical apart from the version line on 0.1.0rc10 = 0.1.0 (30 Nov, against main after PR #279) |
| 2 | Every science fix merged in Transit Trials is in DIPLO | a DRIFT.md row for each PR that changed `tools/transit`, `tools/gates.py`, `tools/vetting_gates.py`, `tools/lccache.py` or `calibration/` | **done**: single-dip (PR #269), Recorder fix (PR #278) and shape test v8 (PR #279) are in 0.1.0rc10; the pulsating-star fix will be built in DIPLO first |
| 3 | Every existing case gets the same verdict and the same outcome on every test | GitHub workflow **DIPLO case re-runs**, started with the exact DIPLO version: "16 of 16 cases give the same verdict" (a case that did not run is *not measured* and blocks the switch) | **done**: 0.1.0rc10, 16 of 16 the same, TOI-7879.01 included (run 46383979595, 30 Nov) |
| 4 | The deep scorecard on DIPLO matches the one on the toolkit, star for star | `python3 tools/scorecard.py --deep --markdown` with DIPLO installed and the in-repo toolkit moved aside, compared with the same run on main | **done**: 0.1.0rc10 (= 0.1.0 code) with the toolkit moved aside, 28 of 28 lines identical to main and to the baseline (30 Nov) |
| 5 | DIPLO's own checks pass | the release PR's install checks (Linux, Intel Mac, Apple-silicon Mac), the real-star check and the latest nightly run (TIC 38699429 end to end, ten known answers) | **done**: every check on the 0.1.0 release PR (derek/diplo #11) green, including TIC 38699429 and the ten known answers (pi Men c now Weak candidate, the same as here after PR #279) |
| 6 | Derek tested 0.1.0 on his own Mac | DIPLO `docs/RELEASE_TEST.md`; Derek merges the 0.1.0 release PR himself | **done**: Derek's Mac test on 0.1.0rc10, the same code as 0.1.0 (30 Nov, about 2 AM PT: TOI-270 Vetted, FPP 3.8%), and he merged 0.1.0 (30 Nov, 7:02 AM PT) |

## 2. What the switch pull request changes

One testing-flow pull request in derek/transit-trials, opened after 0.1.0 is on PyPI, with the deep scorecard
table in its body (every line the same as on main).

- **Pin one exact DIPLO version.** Add `diplo==0.1.0` with its hashes to `requirements.lock` (and to whatever
  CI and the scheduled runs install). Never a range: each later DIPLO upgrade is its own testing-flow pull
  request with a deep scorecard, nothing worse.
- **Remove the in-repo copy:** `tools/transit/`, `tools/gates.py`, `tools/vetting_gates.py`, `tools/lccache.py`.
  DIPLO installs modules with these same names (`transit`, `gates`, `vetting_gates`, `lccache`), so every
  `from transit import ...` and `import lccache` in `tools/` keeps working unchanged. Leaving the old files in
  place would let `sys.path.insert(0, 'tools')` load them instead of DIPLO, so they go in the same pull
  request. `tools/cometgates.py` and the other tools are Transit Trials' own and stay.
- **Frozen cutoffs.** DIPLO ships the same frozen files inside the package. `calibration/` stays in Transit
  Trials (it also holds cutoffs DIPLO does not use, and `tools/frozen.py` checks it). Add a test that DIPLO's
  shipped copies are byte for byte the files in `calibration/REGISTRY.csv`, so the two can never drift.
- **Scorecard and baselines.** `tests/scorecard_baseline.json` and the ratchet stay as they are; the switch must
  leave every line the same. `tools/scorecard.py` and `tools/fresh_scorecard.py` import `transit` and need no
  change beyond the pin.
- **What counts as a testing-flow change** (`tools/release.py` `METHOD_PATHS`, `tools/ci_scope.py`,
  AGENTS.md): the DIPLO pin in `requirements.lock` takes the place of the removed toolkit paths, so a version
  bump runs the full suite and tags a release.
- **Provenance.** Each run's `provenance.json` and verdicts `code_version` record the DIPLO version
  (`transit.__version__`) next to the Transit Trials commit.
- **Tests.** Tests that read `tools/transit` source files directly are pointed at the installed package
  (DIPLO already did the same for its copies; see DIPLO's DRIFT.md, "DIPLO only, on purpose").
- **Runbook and docs, in the same pull request:** `AGENTS.md` (the toolkit is the pinned DIPLO; fix it in
  derek/diplo), `docs/TOOLKIT.md`, `docs/PROCESS_GUIDE.md` (log the change), `docs/data-cache.md`,
  `docs/STANDALONE.md`, and the hourly runbook `ops/hourly/RUNBOOK.md` (install from `requirements.lock`; the
  shared cache stays `/mnt/project-files/shared-data/`, set by the same `LCCACHE_*` variables as now).
- **Scheduled jobs** ([SCHEDULE.md](SCHEDULE.md)): the discovery search, the nightly suite on main and the
  monthly fresh-star scorecard install from `requirements.lock`, so they pick up the pin with no other change.
  Check each row once after the switch and note the date.
- **Where science changes go after the switch:** derek/diplo, as a pull request there with the deep scorecard
  (run in Transit Trials against the new DIPLO version), then a pin bump here. Update DECISIONS.md and both
  AGENTS.md files to say so.

## 3. After the switch

- Watch the first discovery search and the first nightly suite; both must finish green.
- Re-run **DIPLO case re-runs** once on the pinned version as a last check.
- Close the DRIFT.md process in derek/diplo (the file stays as a record).

## 4. The way back

The switch is one merge commit on main. To return to the in-repo toolkit, revert that merge on a new branch
and open it as a pull request (main takes no direct pushes):

```
git revert -m 1 <merge commit of the switch PR>
```

Nothing is lost: the toolkit files come back exactly as they were, and the frozen cutoffs, baselines and
verdicts table are never changed by the switch.
