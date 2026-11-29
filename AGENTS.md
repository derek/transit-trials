# Runbook for AI helpers working in transit-trials

Read this before changing anything. The process is in [docs/PROCESS_GUIDE.md](docs/PROCESS_GUIDE.md); this file is the short list of rules.

## Never
- **Never loosen a threshold to make a candidate pass.** Cutoffs live in frozen files in `calibration/`. To change one, add a new version file (`*_vN.yaml`), register it with `python3 tools/frozen.py --add <file> "<why>"`, and say why in the commit. Never edit a registered file or a registry row.
- **Never count an outage, timeout, empty input or missing value as a pass.** It is `unmeasured`, and an unmeasured gate can't let a candidate through.
- **Never call a candidate a planet**, and never call anything "validated" (that needs peer review or a professional team). It is a candidate until confirmed in a refereed paper. No "b" names. Use the tier ladder in [docs/PROCESS_GUIDE.md](docs/PROCESS_GUIDE.md#tier-ladder-27-nov-2026): Strong candidate, Vetted, Weak candidate, Unconfirmed signal, Ruled out.
- **Never submit anything outside the project** (ExoFOP, VSX, journals, email) without Derek's explicit go-ahead. The way to share a Strong candidate is [docs/SHARING.md](docs/SHARING.md).
- **Never write a paper on your own initiative** (Derek, 27 Nov 2026). Draft one only when Derek asks for that paper. The existing drafts were moved out of the public repo on 27 Nov 2026 (Derek's copies are in the project files, `papers-private/`); leave them as they are.
- **Never put private material on the website or in the repo.** The repo and the site at https://derek.io/transit-trials/ are both public: anything committed is published. Paper drafts and other unpublished material stay out of the repo.
- **Never commit secrets** (for example `ADS_API_TOKEN`; read it from the environment) or files over 5 MB. Bulk data stays on local disk; write down how to regenerate it.
- **Never force-push main**, and never rewrite someone else's history.
- **Never copy a headline number from a summary.** Recompute it from raw output and name the source file.
- **Never tune on a fresh scorecard set** ([docs/FRESH_SCORECARD.md](docs/FRESH_SCORECARD.md), 29 Nov 2026): don't score a pull request on the active set, add it to the ratchet baseline, or look at its stars or per-star results while designing or choosing a gate.
- **Never hand-edit or delete** files in the shared cache or the verdicts table. Superseded results are marked with `vd.supersede()`, not edited.

## Always
- Run the literature look-up on every new case before its PR: `python3 tools/literature.py <TIC> --case cases/TTC-NNNN --out cases/TTC-NNNN/literature` (needs `ADS_API_TOKEN`). Read every hit, write the relevant ones into case.yaml `literature:` with their ids and a `says:` line, and record what was searched and when. The site build fails on a case without a `literature:` block or without `literature/literature_lookup.json` for its star (Derek, 28 Nov 2026). "Nothing found" is unmeasured, never proof a find is new.
- Get data through `lccache` ([docs/data-cache.md](docs/data-cache.md)); check the cache before downloading.
- Write one verdicts row per star and test ([docs/verdicts.md](docs/verdicts.md)), and include your model id in `code_version` ([docs/MODELS.md](docs/MODELS.md)).
- Run TRICERATOPS on every survivor: any candidate that the star, fit, pixel and LEO-Vetter tests did not rule out (step 7 of [docs/PROCESS_GUIDE.md](docs/PROCESS_GUIDE.md)). `tools/transit` `deep_periodic` does this by default; it skips only candidates already ruled out. Report FPP and NFPP together.
- Set detection cutoffs from an upside-down (null) run of the same search on the same sample. Build each star's candidate list with `pipeline.candidate_rows` and the cutoff with `pipeline.null_cutoffs`, for both runs; record upside-down signals that pass every other gate with `Recorder.null_survivor`.
- Make every new gate fail once on purpose, and add it to `tests/`.
- Make every sensitivity test show what moved: start it away from the best fit, and call a result identical to the start *unmeasured*.
- Start a hold-out fit from scratch, never from a fit that saw the held-out data.
- Report every comparison you computed, misses included, and quote the spread between methods next to the statistical error.
- Write `provenance.json` next to each run's output (`tools/provenance.py`).
- Cross-match TOIs, CTOIs and SPOC TCEs before vetting, at period ratios n/m up to 10, and quote the list's `fetched_utc`.
- Before writing that NASA did not detect a signal, check NASA's second list too: the TESS-SPOC full-frame detection reports at MAST (`known.ffi_check`, test `known.ffi_tce`). The bulk TCE lists cover 2-minute targets only.
- Look up a TIC star's Gaia data with `lc.gaia_for_tic(tic)`. The TIC's GAIA column holds **DR2** ids, which are not always the same number in DR3 (TIC 193980106); using it as a DR3 id fails silently.
- Treat real and upside-down (null) data identically at every step: the same clipping, masks, gates and the same rule for copies (`dup_of`). A step applied to one and not the other makes the cutoff meaningless ([docs/METHOD_AUDIT.md](docs/METHOD_AUDIT.md) finding 4).
- When a result on a particular star prompts a change to a test, say so: put `motivated_by: <star>` in the new calibration file and add a row to [docs/MOTIVATED_BY.md](docs/MOTIVATED_BY.md). That star's result under the new test is then reported next to its result under the old one, and a signal that only passes because of a rule decided after seeing it is a lead until new data confirms it.
- Quote a 95% range next to every fraction from fewer than about 200 trials (Wilson interval; for a zero count, "under 3/N"). Don't call a change an improvement on a difference smaller than that range.
- Quote a false-positive probability as the mean and range of repeated runs, with the line "assumes the dip is real and a typical target".
- When a gate is replaced because it was too strict, mark the rows that failed only that gate with `vd.supersede()` and queue those signals for vetting again.
- Open every report and reply with the result, in the first sentence: it may be read aloud.
- Explain results in plain language: Derek is not an astronomer. Keep the tone science-focused, as on the site: "ruled out", not courtroom words.

## Standing decisions, schedule and recovery
Derek's standing choices, with dates and reasons, are in [docs/DECISIONS.md](docs/DECISIONS.md); read it before starting work. The short version:
- **Zenodo:** flag Derek whenever a case or result looks worth a Zenodo record; **Derek uploads himself**. No ExoFOP. No outreach to astronomers without his go-ahead.
- **Words:** say "vetting tests"; keep courtroom words out of new text. Use each case's code name (`code_name` in case.yaml) next to its catalogue id.
- **Runs:** cheapest gates first; log every new or changed step in docs/PROCESS_GUIDE.md in the same PR; for runs over 10 minutes, ask Derek once on a decision card (Now / In 3 hours / Tonight from 8 PM Pacific / Helper's choice); no answer in 30 minutes, or nobody watching, means helper's choice: now if someone or something is waiting on it, else tonight ([docs/DECISIONS.md](docs/DECISIONS.md)).
- **Website:** case pages open with the real sky and TESS pictures, then plain-language cards built from case.yaml; visual changes stay website-only PRs; show Derek samples before rolling out a new look.
- **Be careful (28 Nov 2026):** before saying a fix "is in PR N", check PR N is still open and contains the commit (if it merged, open a new PR). Before asking for review, read the whole built page, including text the build writes itself (captions, cards), and check it for contradictions.
- Every scheduled job is listed in [docs/SCHEDULE.md](docs/SCHEDULE.md): add, change or remove its row when you create, change or finish one. What lives outside the repo and how to rebuild it (verdicts table, shared cache, ledger, Zenodo bundles): [docs/RECOVERY.md](docs/RECOVERY.md).

## Before you open a PR: classify it (the "never get worse" rule)
Validation scores may only stay the same or improve. The scorecard (`tools/scorecard.py`, baseline in `tests/scorecard_baseline.json`) counts known TOIs kept, planted fake planets found, false alarms on upside-down light curves and the settled-TOI answer key.
- **Testing-flow PR**: anything that changes how a signal is found, measured or judged: `tools/transit/`, `tools/gates.py`, `tools/vetting_gates.py`, `tools/cometgates.py`, `tools/lccache.py` data handling, or a new `calibration/` file. Before opening it, run the deep tier locally on your branch: `python3 tools/scorecard.py --deep --markdown` (about 2.5-3 hours on 4 cores since the long-period lines were added on 27 Nov, real light curves; run it in the background). Paste the before/after table in the PR body. If any number is worse, don't open the PR: fix it, or, if you believe a trade-off is right, open it as a **draft** and ask Derek. If the archive is down the deep tier says *unmeasured*: wait and re-run, never open the PR on a partial scorecard.
- **Results PR**: cases, search folders, reports, `site/`, docs only. No deep testing. CI runs every test except the four slow simulated-search tests (scope `quick`, a few minutes), because these files can't change their result; a search folder that `tools/` or the slow tests read still gets the full suite.
- **Website-only PR** (every changed file is under `site/`, or is `tests/test_site.py`): CI runs only the website tests, the frozen-cutoff check and the site build (`tools/ci_scope.py` decides). Locally, run `pytest tests/test_site.py` instead of the full suite.
- Every other PR runs the full suite in CI, with the scorecard fast tier (`tests/test_scorecard.py`) in its own job beside the rest. Any metric worse than the baseline fails `tests`, so the PR can't merge. A nightly full run on main catches anything the shortcuts above wrongly skip.
- **CI scopes** (`tools/ci_scope.py`, 28 Nov): `site`, `quick` or `full`, from the files the PR changes. A **draft** PR gets the `quick` tests while you work on it and the full suite when marked ready, so iterate as a draft and push once when it is done: every push cancels and restarts the run. Adding or removing a label other than `hold` no longer re-runs CI.
- When your PR improves a number, raise the bar in the same PR: `python3 tools/scorecard.py --deep --update-baseline` (refused if anything is worse). Never edit `tests/scorecard_baseline.json` by hand; CI also checks it is no lower than the copy on main.
- Adding a scorecard case or metric is a testing-flow change: add it, record its first value with `--update-baseline`, and say why in the commit.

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
- Open the PR with `gh api repos/derek/transit-trials/pulls -f title=... -f head=<branch> -f base=main -f body=...` (`gh pr create` uses GraphQL, which is blocked in Claude sessions).
- The PR body of a testing-flow PR carries the before/after scorecard table (see above).
- To keep a PR from merging (it needs Derek's eyes, e.g. anything with a `publication` date or a first public claim), open it as a **draft** (`-F draft=true`) or add the label **`hold`**. Mark it ready / remove the label to let it merge.
- If CI fails, fix the branch and push again; CI re-runs and merges once green. Never skip or weaken a test to get green.
- **Fixed CI quirk (27 Nov, PR #104):** a website-only PR used to run the full suite (~20 min) when main had moved, because the scope step diffed against the base sha recorded when the PR opened. It now diffs the pull request's own changes (`git diff HEAD^1 HEAD`). A long `tests` check on a site-only PR opened before that fix is the full suite, not a hang.
- **GitHub Actions minutes are a budget.** On 27 Nov the Actions budget ran out, so CI could not run until Derek raised it (the account is on GitHub Pro). If jobs fail to start or are refused with a billing or spending-limit message, that is not a test failure: don't push again to retry, tell Derek once.

## Where things go
- One find = `cases/TTC-NNNN/`, named after its case number (REPORT.md in plain language, plus scripts, data, figures or a link to the search folder).
- Every case gets a **case number** (`number: TTC-0001`, Transit Trials Case, four digits, in the order cases were added, never reused; the folder `cases/TTC-0001/` and the page `cases/ttc-0001/` carry it) and a **code name** (`code_name:`): one short, descriptive word that hints at what it is (Ember: a sub-Neptune round a red dwarf; Trinity: a triple star). Both are shown next to the catalogue id (TIC 38699429), never instead of it. Names must be unique (the build checks) and must not sound like a confirmed planet name. For a new case, `python3 site/tools/new_case_ids.py --next-case` prints the folder name to use; then `python3 site/tools/new_case_ids.py` adds the number, a suggested code name (replace it with a better one if you can) and the first `history:` entry. The build fails on a case without them.
- Each case also keeps a **case version** (`versions:`, oldest first, each `{version, date, verdict, pipeline, why}`): "2.0" when the verdict changes, "1.1" when a headline number changes (a new score, a refit), nothing for wording. `pipeline` is the method version that scored it: the latest release (`python3 tools/release.py latest`). The repository gets numbered **releases** (v1.0, v1.1, ...) automatically: a merge that changes a testing-flow file tags the next version (`.github/workflows/release.yml`). For a major step (v2.0) or notes worth writing, add a `## vN.N` section at the top of `CHANGELOG.md` in the PR. Releases stay on GitHub; never switch the repository on in Zenodo (that makes every release permanent) without Derek. Rules: [docs/VERSIONING.md](docs/VERSIONING.md).
- Each case also keeps a **verdict history** (`history:`, oldest first, each `{date, verdict, why}`; add an entry whenever the verdict changes), a **worth-following-up** step (`follow_up:`, required unless ruled out) and, if it has TRICERATOPS scores, `scores_updated:` (the date of the newest run shown).
- The project's display name is **Transit Trials**. Since 28 Nov 2026 the repository is `derek/transit-trials` and the site is https://derek.io/transit-trials/. Folder names inside the repo (`tools/`, `cases/`, ...) and the `transit-trial` wording in old records stay as they are.
- Every case folder also gets a `case.yaml`: it is what puts the case on the website ([site/README.md](site/README.md)). The site build rejects a case with no failed test shown for a ruled-out verdict, a fact without a source, or a "b" name. A case found by someone else (a NASA TOI, a published claim) sets `origin` and lists its `sources`; a case sent outside the project sets `publication`, which needs Derek's go-ahead date.
- One search = `searches/TTS-NNNN/`, named after its **search number** (Transit Trials Search, four digits, in the order searches were run; `python3 site/tools/new_case_ids.py --next-search` prints the next one). Its run in `site/content/runs.yaml` carries the same `number:`, and its page is `searches/tts-nnnn/`. Folders renamed on 28 Nov 2026 are listed old -> new in `docs/renamed_folders.csv` (`tools/case_ids.renamed(path)`); older notes, verdict-table `source` values and frozen calibration files still quote the old paths. Every search folder also gets an entry in `site/content/runs.yaml` (or is added to an existing run's `folders` list): the site build fails without it. Start its funnel with "Stars searched" so it counts in the homepage's stars-per-day figure. The entry is checked against `site/search.schema.json` and the folder's `provenance.json` against `site/provenance.schema.json` (exact model id); add a row to `searches/README.md` too ([site/README.md](site/README.md#adding-a-search)).
- A new outside archive used by `tools/` gets an entry in `site/content/sources.yaml` (the Data page) in the same PR; the build fails on a web host no entry claims.
- Working files that many runs edit at once (hourly ledger, Gaia DR4 plan, verdicts table) stay in the project folder; `tools/backup_state.py` copies them nightly into `ops/` ([ops/README.md](ops/README.md)). Don't edit `ops/` copies by hand. The hourly runbook's one true copy is `ops/hourly/RUNBOOK.md`.
- Shared code = `tools/` (one module per job, not one-off scripts). Cutoffs = `calibration/`. Tests = `tests/`.
- Transit searches use the shared toolkit `tools/transit` ([docs/TOOLKIT.md](docs/TOOLKIT.md)); fix or extend it there, with a test, instead of copying code into a search folder. Its report step writes `case.yaml` for the website too.
