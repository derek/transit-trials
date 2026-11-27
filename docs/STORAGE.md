# Where data is kept

In plain words: big raw data stays on each computer that downloads it, small shared look-ups and the test-results table live in the project folder, and this repo holds only code, small results and write-ups.

| What | Where | Limit |
| --- | --- | --- |
| Light curves, TESScut image cutouts, Gaia epoch photometry | each machine's local disk (`~/.cache/lccache`) | 30 GB per machine |
| Star look-ups (packed, a few SQLite files per kind), TOI/CTOI/TCE lists, cache index | project folder `shared-data/` ([data-cache.md](data-cache.md)) | 0.5 GB, and few files: the whole project folder allows 50,000 |
| Verdicts table (every test on every star) | project folder `shared-data/verdicts/`, one small CSV file per run ([verdicts.md](verdicts.md)) | 100 MB (about 2 MB now) |
| Whole project folder | | 10 GB |
| This repo | code, cutoffs, tests, small results, figures, reports | no file over 5 MB; note how to regenerate anything bigger |
| Website | built from this repo by `site/`, published on GitHub Pages | public (see below) |

**The website is public, even though this repo is private.** GitHub Pages serves https://derek.io/transit-trial/ to anyone. Anything the site build includes (case pages, figures, numbers, the verdicts export) is published. Keep drafts that should stay private out of `case.yaml` and the site content until they are ready.

## Cloud database: deferred

We decided **not** to move the verdicts table into a cloud database yet. The file-per-run design works for the current scale (about 100,000 rows) and needs no server, accounts or secrets.

Revisit when any of these happens:
- the website needs **live data** (results that change without rebuilding the site);
- **outside contributors** need to add results without access to the project folder;
- the table grows to **millions of rows**, so reading all the files becomes slow.

If one does, the plan is hosted Postgres **for the verdicts table only**. Light curves and other bulk data stay on local disks, and the site keeps building from the repo.
