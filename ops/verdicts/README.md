# Shared star test results ("verdicts")

**In plain words:** one table of every test we have run on every star: what was measured,
the cutoff, whether it passed, which code and cutoffs were used, and when. Before a search
spends time on a star, it can ask "has this star already been checked, and what happened?"

Built 2026-11-26. Backfilled from every earlier search (originals untouched).

## Why files, not a database
The project folder is a network drive and several threads write at once. A single shared
database file (SQLite) can be corrupted that way. Instead, each run writes its **own** small
compressed CSV files under `runs/<run_id>/`, and never edits anyone else's. Reading merges
them (98k rows read in ~0.3 s). Total size ~2 MB; this folder is capped at 100 MB
(`VerdictsFullError`), inside the 0.5 GB shared-data cap.

## Quick start (for a search thread)

```python
import sys; sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd

# 1. before searching: skip or flag stars already handled
done = vd.checked(my_tics, test='search.screened')          # set of 'TIC n'
vd.explain(38699429)                                         # plain-text history of one star
vd.status(38699429)['ruled_out']                             # True only if a verdict row says fail

# 2. while running: one row per star x test (or per signal of a star)
run = vd.Run(sample='planets-run4-gdwarfs',                  # short name of this search's star group
             code_version='srch4.py@sha1:...',               # optional; defaults to a hash of your script
             threshold_version='run4-gates-v1')              # name for this set of cutoffs
run.add(tic, 'search.screened', 'info', value=n_peaks)
run.add(tic, 'vet.odd_even', 'pass', value=1.2, threshold='< 3 sigma', signal_id='P=11.71816d')
run.add(tic, 'pixel.host', 'unmeasured', reason='TESScut outage (lc.FetchError)')
run.flush()       # writes a new part file; call every so often in long runs (auto every 20,000 rows)

# 3. null / injection runs: same calls, Run(..., data_kind='inverted' | 'injected' | 'control')
# 4. final call on a candidate (or a kill):
run.add(tic, 'verdict', 'fail', reason='Background EB on Gaia DR3 ... at 25"', signal_id='P=32.3054d')

# 5. a cutoff later turns out too loose: mark old rows, never edit them
vd.supersede('SDE > 9 too loose; use ~26', run_id='backfill_planets-run1', test='search.sde')
```

Rules the helper enforces: test names must come from `tests.csv` (add a row there for a new
test); a "pass" against a cutoff needs the measured value (empty input can never pass);
outages are `unmeasured`, never pass or fail; run files can't be overwritten.

## Columns

| Column | Meaning |
|---|---|
| `star_id` | `TIC 38699429` (or `Gaia DR3 …` for stars without a TIC) |
| `tic`, `gaia_dr3` | numeric IDs when known |
| `sample` | which group of stars / which search (e.g. `planets-run2-mdwarfs-10-19sec`) |
| `signal_id` | which signal of that star: `P=<days>d` (periodic) or `t=<BTJD>…` (single event); blank = whole star |
| `data_kind` | `real`, `inverted` (upside-down null run), `injected`, `control` |
| `test` | name from `tests.csv` (e.g. `vet.odd_even`, `pixel.host`, `verdict`) |
| `value`, `threshold` | what was measured, and the cutoff as text |
| `outcome` | `pass`, `fail`, `unmeasured`, `info` (recorded without a cutoff) |
| `reason` | short plain note |
| `code_version`, `threshold_version` | which code and which set of cutoffs |
| `run_id`, `date`, `source` | which run wrote it, when, and the original file it came from |
| `superseded` | (added on read) blank, or why this row's cutoff/result was later replaced |

Signals with slightly different period values (0.2%) or event times (0.5 d) are grouped
together by `vd.signal_groups()` when summarising.

## What is in it now (backfill 2026-11-26, `backfill/backfill_2026-11-26.py`)

| Sample | Stars | From |
|---|---|---|
| `planets-run1-mdwarfs-20sec` | 4,028 (+80 null) | `discovery-tess-planets/data/`, `falsify/`, `paper/` |
| `planets-run2-mdwarfs-10-19sec` | 3,821 (+202 null signals) | `discovery-tess-planets/candidate2/data/` |
| `single-transit-sunlike` | 12,820 (all events + null) | `discovery-tess-planets/single-transit/data/` (snapshot of 26 Nov) |
| `eb-search-ra105-dec-30` | 2,255 | `discovery-tess-ebs/repro/`, `retest/` |
| `etv-southern-cvz-ebs` | 280 | `discovery-third-bodies/`, `discovery-tess-ebs/retest/` |

Not yet included: the K-dwarf run (`candidate3`, no result files in the project folder yet).

Marked superseded: run-1 SDE > 9 (too loose; ~26 recommended), run-1/run-2 odd/even with
white-noise errors, and run-2 "not shortlisted" (that search was blind beyond ~28 days, so it
does **not** mean no planet).

Run 2's gate log records only the **first** failed gate for each signal, so later gates were
never measured for those signals. Signals in the EB search that were shortlisted but are not
among the four reported finds are recorded as `vet.eye` / `info`, because the files don't say why.
