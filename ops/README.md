# ops/: the project's working files, kept in git

In plain words: some files that the searches use every day live in the shared project folder
(`/mnt/project-files/`) rather than in this repo, because many runs write them at once. So that the
project does not depend on that folder alone, they are kept here as well. What to do if the project
folder or the scheduled tasks are ever lost: [docs/RECOVERY.md](../docs/RECOVERY.md).

| Here | What it is | Which copy is edited |
| --- | --- | --- |
| [hourly/RUNBOOK.md](hourly/RUNBOOK.md) | how each hourly search run behaves | **this one** (change it by pull request); the project-folder file is a pointer |
| [hourly/LEDGER.md](hourly/LEDGER.md) | the retired search ledger (6 Dec 2026); the work list is now [hunts/](../hunts/README.md) | last nightly backup; the full final text is in `hunts/archive/` |
| [hourly/QUEUE.md](hourly/QUEUE.md) | one-page overview of `hunts/` (queue, open hunches, findings seen twice), read by Astrobot's What's-next page | built nightly from `hunts/` by `tools/backup_state.py` (`tools/hunt_queue.py overview`) |
| [gaia-dr4/](gaia-dr4/) | plan, process notes, blind companion predictions and scripts for the Gaia DR4 searches (2 Dec 2026) | the project folder (`discovery-gaia-dr4/`); nightly backup. Its own derived tables in `data/` are copied; the big public downloads (Gaia DR3 orbit table, TOI list, epoch photometry) are not: they are re-fetched (`scripts/fetch_dr3.py` for the epoch photometry, queries in PROCESS_NOTES.md) |
| [verdicts/](verdicts/) | the verdicts table: every test on every star (one small compressed CSV per run), the test list, the supersede marks | the project folder (`shared-data/verdicts/`); nightly backup. Read it with `tools/verdicts.py`: `vd.ROOT, vd.RUNS, vd.SUPERSEDE = 'ops/verdicts', 'ops/verdicts/runs', 'ops/verdicts/supersede'`, then `vd.table()` or `vd.explain(tic)` (checked 28 Nov 2026) |

How the backup works: `python3 tools/backup_state.py` copies new and changed files from the project
folder (never the blind test's sealed answer key, never private paper drafts, nothing over 5 MB,
nothing holding an e-mail address). A scheduled task runs it nightly and opens a pull request that
touches only `ops/`, so CI runs the quick tests ([docs/SCHEDULE.md](../docs/SCHEDULE.md)). Copies are
never deleted here, even if the source goes away.

**Don't edit the backup copies by hand** (everything except `hourly/RUNBOOK.md` and this README):
the next night overwrites them.
