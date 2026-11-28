# Versions: releases of the repository, and a version on every case

Two kinds of version number, so a reader can tell exactly which method produced a result and whether a case has
changed since they last looked.

## 1. Releases of the whole repository (the method version): v1.0, v1.1, v2.0 ...

A release is a dated snapshot of everything in the repository: the code, the frozen cutoffs, the tests and every
case. Each GitHub release is archived on Zenodo automatically, which gives it a permanent DOI that a paper or a
data record can cite. **A release cannot be taken back once Zenodo has archived it, so only Derek publishes one,
or an AI helper after Derek's explicit go-ahead for that release.**

When the number goes up:

| Change since the last release | New number | Example |
|---|---|---|
| A change that can move a verdict or a score: a new or replaced frozen cutoff file in `calibration/`, a new or removed test or gate, a change to how a signal is found, measured or scored (the "testing-flow" PRs of AGENTS.md), a new tier rule | minor: v1.0 → v1.1 | `deep_tests_v6` replaces `deep_tests_v5` |
| A change to what the tiers mean, or a rebuild of the search that makes earlier results not comparable | major: v1.x → v2.0 | a new tier ladder |
| New cases, new searches, re-scores, website or docs changes only | no new method number needed; they go into the next release whenever it is cut | |

Releases are cut when there is something worth archiving, not on a timer. A results-only release (new cases, no
method change) may still be cut as the next minor number, so the archived snapshot includes them.

`CHANGELOG.md` holds the notes, newest first, in plain language: what changed in the method and why, and which
cases moved. The heading of the next release says *unreleased*, for example `## v1.1 (unreleased)`; the site
build reads this file to know which method versions exist and which are released.

### How to cut a release

1. Make sure the work meant to be in it has merged and `main` is green.
2. In a PR (a docs-only "results" PR): change the top heading of `CHANGELOG.md` from `## v1.1 (unreleased)` to
   `## v1.1 (YYYY-MM-DD)`, finish its notes, and bump the case versions of any case whose verdict or numbers
   changed since its last version (section 2). Let it merge.
3. Ask Derek. With his go-ahead, create the GitHub release on the merge commit: tag `v1.1`, title
   `Transit Trials v1.1`, notes = that CHANGELOG section. Zenodo archives it within minutes; the DOI appears on
   the Zenodo record and on the release.
4. In a follow-up PR: add `## v1.2 (unreleased)` at the top of `CHANGELOG.md`, and record the DOI next to the
   released heading, for example `## v1.1 (2026-12-05) · DOI 10.5281/zenodo.NNNNNNN`.

Zenodo reads the record's title, authors and licence from `.zenodo.json` at the top of the repository.

## 2. A version on every case: 1.0, 1.1, 2.0 ...

Each `case.yaml` keeps a `versions:` list, oldest first. The number goes up only when something a reader would
cite changes:

| Change to the case | New case version | Example |
|---|---|---|
| The verdict (tier) changes | major: 1.x → 2.0 | Vetted → Ruled out |
| A headline number changes but the verdict does not: a new TRICERATOPS score, a refitted period, size or depth, a test result that flips | minor: 1.0 → 1.1 | FPP re-scored with 20 runs |
| Wording, pictures, links, follow-up dates, layout | none | |

Each entry says which method version scored it (`pipeline`), so the case page can say "scored with method
v1.0". Between releases, a case re-scored on `main` names the *unreleased* version at the top of `CHANGELOG.md`
(the page shows it as "not yet released" until that release is cut).

```yaml
versions:   # case versions, oldest first (docs/VERSIONING.md); the last entry is the current version
  - {version: "1.0", date: 2026-11-28, verdict: survives, pipeline: v1.0, why: "First numbered version.", doi: 10.5281/zenodo.24621292}
```

- `version`: "MAJOR.MINOR" in quotes. Each entry is higher than the one before; the major number goes up exactly
  when the verdict differs from the entry before.
- `verdict`: the verdict of that version; the last entry's must be the case's current verdict.
- `pipeline`: a method version listed in `CHANGELOG.md`.
- `date`: on or after the last `history:` date and the case's `scores_updated`, so a verdict change or a new
  score always comes with a new version.
- `doi` (optional): when that exact version of the case was archived (for example on Zenodo).
- `why`: one plain sentence on what changed.

The build refuses a case that breaks any of these rules. `python3 site/tools/new_case_ids.py` gives a new case
its first version, 1.0, with the current method version.

A case version is not the same as a release: a case can move from 1.0 to 1.1 between two releases, and many
releases can pass with a case staying at 1.0. A Zenodo record of one case (Ember's, for example) carries that
case's version, so when the case changes, a new version of the Zenodo record can be uploaded under the same
record with Derek's go-ahead.
