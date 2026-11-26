# The shared verdicts table

Every time a search tests a star, it writes one line in a shared table: which star, which test,
the number measured, the cutoff, whether it passed (or "couldn't measure", e.g. an archive outage),
which version of the code and cutoffs was used, and the date. Final calls go in as a "verdict" line
with a plain reason ("background eclipsing binary 25 arcseconds away").

Why it matters:
- **No repeated work.** Before spending effort on a star, a search asks "has this one already been
  checked, and what happened?"
- **Honest history.** When a cutoff later turns out too loose (the first planet run's SDE 9 cutoff;
  ~26 is now recommended), the old lines are marked "superseded" with the reason. They are never
  edited or deleted, so you can always see what was believed at the time.
- **"Not found" is not "not there".** The table records how good each search was. Run 2, for example,
  was blind to orbits longer than about 28 days, so its "nothing found" lines carry that warning.
- **False alarms in the same place.** The upside-down (null) runs and fake-signal injections are stored
  alongside the real results, so the cutoffs can always be re-checked against them.

How: `tools/verdicts.py` (copy of the project's shared helper) and `tools/tests.csv` (the fixed list of
test names). Each run writes its own small files, so several searches can record at the same time
without clashing.

## Quick start

```python
import sys; sys.path.insert(0, 'tools')       # or the project's shared-data folder
import verdicts as vd

vd.explain(38699429)                           # plain-text history of one star
done = vd.checked(my_tics, test='search.screened')

run = vd.Run(sample='planets-run4-gdwarfs', threshold_version='periodic_gates_v2',
             code_version='srch4.py@sha1:abc123;model=claude-sonnet-5-5')   # record the model, see MODELS.md
run.add(tic, 'vet.odd_even', 'pass', value=1.2, threshold='< 3 sigma', signal_id='P=11.71816d')
run.add(tic, 'pixel.host', 'unmeasured', reason='TESScut outage (lc.FetchError)')
run.add(tic, 'verdict', 'fail', reason='background EB 25" away', signal_id='P=32.3054d')
run.flush()

vd.supersede('SDE > 9 too loose; use ~26', run_id='backfill_planets-run1', test='search.sde')
```

The helper enforces: test names come from [`tools/verdicts/tests.csv`](../tools/verdicts/tests.csv) (add a row for a new test); a "pass" against a cutoff needs the measured value; outages are `unmeasured`; run files can't be overwritten.

Why files and not a database: the project folder is a network drive that several threads write to at once, and a shared SQLite file can be corrupted that way. Each run writes its own small CSV part files and never edits anyone else's.

[`tools/verdicts.py`](../tools/verdicts.py) is a snapshot of the project's copy, with the test vocabulary but no data rows. The data (about 98,000 rows from every search so far) stays in the project folder.
