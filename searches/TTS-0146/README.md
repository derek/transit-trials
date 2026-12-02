# Ultra-short-period planets around nearby orange and red dwarfs, slice 12 (partial: searched, not yet vetted)

**In plain words:** this run is unfinished, so it has no result yet. Some planets orbit so close to their star that
a "year" lasts less than a day. This run took the next nearest orange and red dwarf stars after slice 11
([TTS-0143](../TTS-0143/)), 29.2 to 29.7 parsecs away (about 95 to 97 light years), and searched 210 of them for dips
repeating every 0.2 to 1 day, both the right way up and upside down. The cheap vetting tests then could not run in
the time left: the Gaia star catalogue they look up for every signal kept dropping its connections, so the tests
crawled (11 stars in 7 minutes, against about 400 in 5 minutes on slice 11). Nothing here is a candidate and nothing is
ruled out: the search output is saved, and the vetting step is queued for the next run.

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was done

| | |
|---|---|
| Sample | The first 300 rows of `../TTS-0143/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance) were picked (`data/picked.csv`, `scripts/pick.py`; 300 rather than 400 so the run would fit its hour) |
| Searched | 210 of the 300, real and upside-down, before the search was stopped at 10:20 UTC to stay inside the hour (`data/sample.csv`). 184 have TESS-SPOC light curves; 26 returned "no light curve in the archive" (unmeasured; a few of these may be connection drops to the archive, which also failed 9 times during the search). The 90 not searched went back to the front of `data/not_yet_searched.csv` (5,558 rows) |
| Periods | 0.2-1.0 days (`pmin`/`pmax` search arguments of `transit.periodic.search`; toolkit unchanged) |
| Method | **DIPLO 0.4.0** (the pinned toolkit), the same scripts as TTS-0143 apart from the sample, the folder and the fake planets' seed (3012); frozen cheap vetting tests `calibration/periodic_gates_v8.yaml` |
| Fake planets | 40 planted (0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 3012) on stars drawn from all 300 picked; raw results in `data/inject.jsonl`. Not yet scored: "found" depends on the upside-down cutoff, which needs the vetting step |
| Known objects | No TOI on the 210 searched stars has a period inside 0.2-1 day (`data/toi_in_sample.csv` lists the 4 TOIs on the 300 picked; lists fetched as in `data/known_lists_fetched.json`) |

Search 30 minutes on 4 cores (fakes alongside for the first 6). Vetting started 10:24 UTC and was stopped at the
hourly hard stop with 11 upside-down stars done.

## What's next

The next hourly run takes the queue line "finish TTS-0146": unzip `data/search*.jsonl.gz` into a work folder's
`run/` (split names `search_0.jsonl` / `search_inv_0.jsonl`), then `triage.py run --floor 12`, `analyse.py run out --record`,
`record_inject.py run out/injections.json --record` (needs `data/inject.jsonl` copied to `run/inject_0.jsonl`), and
complete this README and the runs.yaml entry. No verdict rows were written yet for this sample (`usp-kmdwarfs-s12`).

## Suggested test improvements

none (nothing was measured yet).
