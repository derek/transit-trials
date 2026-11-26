# Runbook for AI helpers working in transit-trial

Read this before changing anything. The process is in [docs/PROCESS_GUIDE.md](docs/PROCESS_GUIDE.md); this file is the short list of rules.

## Never
- **Never loosen a threshold to make a candidate pass.** Cutoffs live in frozen files in `calibration/`. To change one, add a new version file (`*_vN.yaml`), register it with `python3 tools/frozen.py --add <file> "<why>"`, and say why in the commit. Never edit a registered file or a registry row.
- **Never count an outage, timeout, empty input or missing value as a pass.** It is `unmeasured`, and an unmeasured gate can't let a candidate through.
- **Never call a candidate a planet.** It is a candidate until confirmed in a refereed paper. No "b" names.
- **Never submit anything outside the project** (ExoFOP, VSX, journals, email) without Derek's explicit go-ahead.
- **Never put private material on the website.** The site at https://derek.io/transit-trial/ is public even though the repo is private; anything in `case.yaml` or `site/content/` gets published.
- **Never commit secrets** (for example `ADS_API_TOKEN`; read it from the environment) or files over 5 MB. Bulk data stays on local disk; write down how to regenerate it.
- **Never force-push main**, and never rewrite someone else's history.
- **Never copy a headline number from a summary.** Recompute it from raw output and name the source file.
- **Never hand-edit or delete** files in the shared cache or the verdicts table. Superseded results are marked with `vd.supersede()`, not edited.

## Always
- Get data through `lccache` ([docs/data-cache.md](docs/data-cache.md)); check the cache before downloading.
- Write one verdicts row per star and test ([docs/verdicts.md](docs/verdicts.md)), and include your model id in `code_version` ([docs/MODELS.md](docs/MODELS.md)).
- Set detection cutoffs from an upside-down (null) run of the same search on the same sample.
- Make every new gate fail once on purpose, and add it to `tests/`.
- Write `provenance.json` next to each run's output (`tools/provenance.py`).
- Cross-match TOIs, CTOIs and SPOC TCEs before vetting, at period ratios n/m up to 10, and quote the list's `fetched_utc`.
- Look up a TIC star's Gaia data with `lc.gaia_for_tic(tic)`. The TIC's GAIA column holds **DR2** ids, which are not always the same number in DR3 (TIC 193980106); using it as a DR3 id fails silently.
- Explain results in plain language: Derek is not an astronomer. Keep the tone science-focused, as on the site: "ruled out", not courtroom words.

## Before you commit
```bash
pytest tests                    # known answers, go-red, canaries, stability, frozen cutoffs
python3 tools/frozen.py
git pull --rebase origin main   # several threads commit here
# commit only your own case folder / files on a new branch, push the branch, open a PR
```

## How changes reach main (auto-merge)
- `main` is protected: nothing lands without a pull request whose **`tests`** check passed (`.github/workflows/ci.yml`: full `pytest tests`, `tools/frozen.py`, website build). Direct pushes to main are refused.
- When `tests` passes, CI merges the PR itself (merge commit) and redeploys the website. You don't merge by hand.
- Open the PR with `gh api repos/derek/transit-trial/pulls -f title=... -f head=<branch> -f base=main -f body=...` (`gh pr create` uses GraphQL, which is blocked in Claude sessions).
- To keep a PR from merging (it needs Derek's eyes, e.g. anything with a `publication` date or a first public claim), open it as a **draft** (`-F draft=true`) or add the label **`hold`**. Mark it ready / remove the label to let it merge.
- If CI fails, fix the branch and push again; CI re-runs and merges once green. Never skip or weaken a test to get green.

## Where things go
- One find = `cases/<TIC id>/` (REPORT.md in plain language, plus scripts, data, figures or a link to the search folder).
- Every case folder also gets a `case.yaml`: it is what puts the case on the website ([site/README.md](site/README.md)). The site build rejects a case with no failed test shown for a ruled-out verdict, a fact without a source, or a "b" name. A case found by someone else (a NASA TOI, a published claim) sets `origin` and lists its `sources`; a case sent outside the project sets `publication`, which needs Derek's go-ahead date.
- One search that produced several cases = `searches/<name>-<date>/`. Every search folder also gets an entry in `site/content/runs.yaml` (or is added to an existing run's `folders` list): the site build fails without it.
- Shared code = `tools/` (one module per job, not one-off scripts). Cutoffs = `calibration/`. Tests = `tests/`.
- Transit searches use the shared toolkit `tools/transit` ([docs/TOOLKIT.md](docs/TOOLKIT.md)); fix or extend it there, with a test, instead of copying code into a search folder. Its report step writes `case.yaml` for the website too.
