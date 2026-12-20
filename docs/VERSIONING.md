# Versions: releases of the repository, and a version on every case

Two kinds of version number, so a reader can tell exactly which method produced a result and whether a case has
changed since they last looked.

## 1. Releases of the whole repository (the method version): v1.0, v1.1, v2.0 ...

A release is a dated snapshot of everything in the repository: the code, the frozen cutoffs, the tests and every
case. Releases are **automatic** (`.github/workflows/release.yml`, `tools/release.py`): after each merge to
`main`, if a file that can change how a signal is found, measured or judged changed since the last release, the
next version is tagged and a GitHub release is published, with notes listing the merged pull requests (method
changes first). Results-only merges make no release; they are covered by the latest one.

| Change since the last release | New number | Example |
|---|---|---|
| A method file changed: `tools/transit/`, `tools/gates.py`, `tools/vetting_gates.py`, `tools/cometgates.py`, `tools/lccache.py` or `calibration/` (the "testing-flow" files of AGENTS.md) | minor, automatic: v1.0 → v1.1 | `deep_tests_v6` replaces `deep_tests_v5` |
| A change to what the tiers mean, or a rebuild of the search that makes earlier results not comparable | major: v1.x → v2.0. Add a heading `## v2.0` with notes at the top of `CHANGELOG.md` in that pull request; the release takes its number and notes from it | a new tier ladder |
| New cases, new searches, re-scores, website or docs changes only | none | |

`python3 tools/release.py plan` shows what a release made now would be, without making it.

`CHANGELOG.md` holds hand-written notes for the releases that deserve more than a list of pull requests: the
first release, major steps, or any method change worth explaining in plain words. A `## v1.1` heading written in
a pull request is used as the top of that release's notes (and a heading for a version above the next minor one
starts a release even without a method file change).

**Releases stay on GitHub.** A GitHub release can be edited or deleted. Zenodo (permanent copies with a DOI)
archives a release only if this repository is switched on in Zenodo's GitHub settings, and it is off (Derek,
28 Nov 2026). Switching it on makes every later release a permanent public record that cannot be deleted, so only
Derek does it, for example just before a release worth citing. Zenodo would read the record's title, authors and
licence from `.zenodo.json`. TIC 38699429's separate Zenodo data record is not affected.

## 2. A version on every case: 1.0, 1.1, 2.0 ...

Each `case.yaml` keeps a `versions:` list, oldest first. The number goes up only when something a reader would
cite changes:

| Change to the case | New case version | Example |
|---|---|---|
| The verdict (tier) changes | major: 1.x → 2.0 | Vetted → Ruled out |
| A headline number changes but the verdict does not: a new TRICERATOPS score, a refitted period, size or depth, a test result that flips | minor: 1.0 → 1.1 | FPP re-scored with 20 runs |
| Wording, pictures, links, follow-up dates, layout | none | |

Each entry says which method version scored it (`pipeline`), so the case page can say "scored with method
v1.0". That is normally the latest release (`python3 tools/release.py latest`). A case scored in a pull request
that itself changes the method names the version that pull request will release (`python3 tools/release.py
plan`); the page shows it as "not yet released" until the release exists.

```yaml
versions:   # case versions, oldest first (docs/VERSIONING.md); the last entry is the current version
  - {version: "1.0", date: 2026-11-28, verdict: survives, pipeline: v1.0, why: "First numbered version.", doi: 10.5281/zenodo.24621292}
```

- `version`: "MAJOR.MINOR" in quotes. Each entry is higher than the one before; the major number goes up exactly
  when the verdict differs from the entry before.
- `verdict`: the verdict of that version; the last entry's must be the case's current verdict.
- `pipeline`: a released method version, one named in `CHANGELOG.md`, or the next one.
- `date`: on or after the last `history:` date and the case's `scores_updated`, so a verdict change or a new
  score always comes with a new version.
- `doi` (optional): when that exact version of the case was archived (for example on Zenodo).
- `why`: one plain sentence on what changed.

The build refuses a case that breaks any of these rules. `python3 site/tools/new_case_ids.py` gives a new case
its first version, 1.0, with the latest released method version.

A case version is not the same as a release: a case can move from 1.0 to 1.1 between two releases, and many
releases can pass with a case staying at 1.0. A Zenodo record of one case (TIC 38699429's, for example) carries that
case's version, so when the case changes, a new version of the Zenodo record can be uploaded under the same
record, with Derek's go-ahead.
