# If the project folder or the scheduled tasks are lost

In plain words: almost everything that matters is in this repo already (code, cutoffs, tests, every case
and search, the website). A few working files live in Claude's shared project folder (`/mnt/project-files/`),
and the timers live in Claude's scheduled tasks. This page says what each of those is, where its backup is,
and how to rebuild it from scratch. Written 28 Nov 2026.

## What lives outside the repo, and its backup

| Working file (project folder) | Backup in the repo | How to rebuild if the backup is stale |
| --- | --- | --- |
| `hourly-searches/RUNBOOK.md` | none needed: [ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md) is the real copy; the project-folder file only points to it | |
| `hourly-searches/LEDGER.md` (search queue, claims, results), RETIRED 6 Dec 2026 | its full text is in `hunts/archive/`; the queue, hunches and findings are now files in [hunts/](../hunts/README.md), in git | nothing to rebuild; the Done list is built from the search READMEs (`python3 tools/hunt_queue.py done`) |
| `hourly-searches/LEDGER_DONE_ARCHIVE.md` (older "Done" lines, moved nightly by `tools/ledger_archive.py` since 6 Dec 2026) | [ops/hourly/LEDGER_DONE_ARCHIVE.md](../ops/hourly/LEDGER_DONE_ARCHIVE.md), nightly | as for the ledger |
| `hourly-searches/nasa-leftovers/` (pool of NASA-flagged stars never listed as candidates, batch claims and screens) | not backed up (pool.csv is about 21 MB) | `python3 tools/nasa_leftovers.py build` rebuilds the pool in the same order (fixed seed; stars that became TOIs since drop out). Claimed rows are in the ledger "Done" lines and each search README |
| `hourly-searches/RUNNING` (lock file) | not backed up (it is a lock) | delete it if a run died holding it |
| `discovery-gaia-dr4/` plan, notes, predictions, scripts | [ops/gaia-dr4/](../ops/gaia-dr4/), nightly | the project's own tables in `data/` are backed up; the public Gaia DR3 downloads are re-fetched (`scripts/fetch_dr3.py`, queries in PROCESS_NOTES.md) |
| `shared-data/verdicts/` (every test on every star) | [ops/verdicts/](../ops/verdicts/), nightly | copy `ops/verdicts/` back to `shared-data/verdicts/`; rows written since the last backup are lost, but each search folder's own result files can re-record them |
| `shared-data/` look-up cache (TIC, Gaia, 2MASS, VSX, TOI/CTOI/TCE lists) | none: it is a cache | see "Rebuilding the shared data cache" below |
| `blind-test/TTS-0057/sealed/answer_key.json` | **deliberately not in the repo before the blind test is scored**; its SHA-256 is in [searches/TTS-0057/prereg/HASHES.txt](../searches/TTS-0057/prereg/HASHES.txt) | if it is lost before scoring, the blind test cannot be scored honestly: say so and re-draw a new sample |
| `papers-private/` (paper drafts) | **deliberately not in the public repo** | Derek's own copies |
| `zenodo-*/` record bundles | not copied (they hold Derek's contact address); see below | rebuild from the case folder |
| Scheduled tasks | [SCHEDULE.md](SCHEDULE.md) lists each with its instructions | recreate by hand |
| Standing rules and decisions | [AGENTS.md](../AGENTS.md), [DECISIONS.md](DECISIONS.md) | |

The nightly backup is `python3 tools/backup_state.py` ([ops/README.md](../ops/README.md)); run it by hand any
time with the project folder mounted.

## Restoring the verdicts table

```bash
mkdir -p /mnt/project-files/shared-data/verdicts
cp -rn ops/verdicts/* /mnt/project-files/shared-data/verdicts/     # -n: never overwrite a newer file
cp tools/verdicts.py /mnt/project-files/shared-data/verdicts.py    # the helper
```

Or read the backup in place, without the project folder:

```python
import sys; sys.path.insert(0, 'tools')
import verdicts as vd
vd.ROOT, vd.RUNS, vd.SUPERSEDE = 'ops/verdicts', 'ops/verdicts/runs', 'ops/verdicts/supersede'
vd.explain(38699429)
```

Note (28 Nov 2026): the project-folder copies of `verdicts.py` and `tests.csv` are a little behind the repo's
`tools/verdicts.py` and `tools/verdicts/tests.csv` (the repo has `vd.source_now()` and the `vet.spot_echo` test
name). The repo copies are the newer ones.

## Rebuilding the shared data cache

The cache is only a store of things downloaded from public archives, so nothing in it is lost for good:
every entry can be fetched again. `tools/lccache.py` is the same code as the project copy
(`/mnt/project-files/shared-data/lccache.py`, identical on 28 Nov 2026); [data-cache.md](data-cache.md) explains it.

1. Make the folders and point the cache at them (any machine, no project folder needed):
   ```bash
   export LCCACHE_ROOT=/path/to/shared-data       # small shared look-ups (cap 0.5 GB)
   export LCCACHE_BULK=~/.cache/lccache           # light curves and cutouts (cap 30 GB per machine)
   cp tools/lccache.py tools/verdicts.py "$LCCACHE_ROOT"/
   ```
2. Re-fetch the shared lists once (each records its `fetched_utc`):
   ```python
   import sys; sys.path.insert(0, 'tools'); import lccache as lc
   lc.toi_table(); lc.ctoi_table()        # ExoFOP TOI and CTOI lists (refreshed daily)
   lc.tce_tables()                        # all SPOC TCE files (about 342k rows; refreshed monthly)
   ```
3. Everything else fills itself on first use: star look-ups (`lc.tic_info`, `lc.gaia_for_tic`, `lc.twomass`,
   `lc.vsx_cone`, ...) are fetched and packed when a search first asks for a star; light curves
   (`lc.lightcurve(tic)`) and TESScut cutouts go to the local bulk folder. To warm the cache for a known list
   of stars ahead of a run: `lc.prefetch_lookups(tics)` and `lc.lightcurves(tics)`.
4. Archives and their fallbacks when one is down (MAST, Heidelberg Gaia mirror, the Harvard VizieR mirror,
   the MAST Download API when archive.stsci.edu refuses connections) are listed on the website's Data page,
   built from [site/content/sources.yaml](../site/content/sources.yaml), and in [DATA_SOURCES.md](DATA_SOURCES.md).

Limits to keep: the whole project folder is capped at 10 GB and 50,000 files; bulk data stays on local disk
([STORAGE.md](STORAGE.md)).

## Zenodo bundles

Derek uploads Zenodo records himself; helpers prepare the bundle and flag him
([DECISIONS.md](DECISIONS.md#sharing-outside-the-project)). Each bundle is a folder in the project folder with
`REVIEW_ME.md` (the form fields in plain language and open points), `zenodo_metadata.json`, `upload/` and one zip.

| Case | Bundle folder | State on 28 Nov 2026 |
| --- | --- | --- |
| Ember (TTC-0007, TIC 38699429) | `zenodo-ember/` | **Published** by Derek 28 Nov 2026: https://zenodo.org/records/24621292 (DOI 10.5281/zenodo.24621292), version 1.0 (shows "Vetted"; the case became a Strong candidate the same day; a v1.1 waits for new evidence such as Gaia DR4). |
| Goliath (TTC-0023, TIC 93622019) | `zenodo-goliath/` | **Published** by Derek 30 Nov 2026: https://zenodo.org/records/24694981 (DOI 10.5281/zenodo.24694981), version 1.0 (case version 1.0), two days before Gaia DR4, so its predictions are on record before the data. Radial-velocity outreach: Derek decides next. |
| Carousel (TTC-0006, TIC 300560295) | `zenodo-carousel/` | **Published** by Derek 30 Nov 2026: https://zenodo.org/records/24675348 (DOI 10.5281/zenodo.24675348), version 1.0, two days before Gaia DR4 (2 Dec 2026), so its forecasts are on record before the data. It matches case version 1.1. |

If a bundle is lost, it can be rebuilt from the case folder (`cases/TTC-NNNN/`, its `case.yaml` and the search
folder it links to) plus the light curve from the cache; each bundle's `tools/export_lc.py` was the script used.
