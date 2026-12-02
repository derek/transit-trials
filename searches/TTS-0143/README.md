# Ultra-short-period planets around nearby orange and red dwarfs, slice 11 (no candidate)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 10
([TTS-0139](../TTS-0139/)), 28.2 to 29.1 parsecs away (about 92 to 95 light years), and searched their
TESS light curves for dips repeating every 0.2 to 1 day. No new signal passed every cheap vetting test, and the
upside-down check let nothing through, so the normal frozen bar was used. The one confirmed planet in range,
TOI-5747.01 (0.573 days), was **missed**: the search saw it only at half its period, below the bar (details below).

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0139/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance) (`data/sample.csv`, `scripts/pick.py`); the remaining 5,768 are in `data/not_yet_searched.csv` |
| Searched | All 400 stars, real and upside-down; 371 have TESS-SPOC light curves, 29 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | **DIPLO 0.3.0** (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests **`calibration/periodic_gates_v8.yaml`** (frozen, unchanged), switched on by `gates.load` in every script, real, upside-down and fakes alike, via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Same scripts as TTS-0139 apart from the sample, the folder and the fake planets' seed (3011) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-12-01T22:49Z) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | All 400 are beyond 20 pc, so the 20-parsec census ([TTS-0070](../TTS-0070/)) did not include them; no earlier project search covered 0.2-1 day orbits on them |

Search 38 minutes on 4 cores (the 40 fake planets ran alongside for the first 10; helper workers took the
lagging workers' lists from the end, and duplicate stars were dropped before vetting, keeping each star's real
and upside-down result from the same worker), vetting tests about 5 minutes.

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 210 upside-down peaks above score 12 were vetted; none passed
   every other test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 56 signals on 26 stars.
   - 16 signals on 11 stars match a TOI or a NASA (SPOC) detection, among them the confirmed planet TOI-2427.01
     (1.306 d, outside the period range, found at a fraction of its period and settled on the true one).
   - 40 signals on 20 stars were new. First failures: light not flat between dips 13, too weak once measured
     properly 12, odd and even dips differ 7, secondary eclipse 7, dips inconsistent between seasons 1. Two stars
     give six signals each (TIC 284176996 and TIC 354572301), the pattern of a busy variable star, not a planet.
   - **Passed every cheap test: none.**
   - **Failed only the flatness test (held for re-check, not queued):** TIC 6418456 at 0.902 d (427 ppm, score 14.5)
     and TIC 245763892 at 0.535 d (580 ppm, score 15.1; this star also has NASA detections at other periods).
3. **Known planets:** one TOI lies inside the period range, the confirmed TOI-5747.01 (0.573 d, 1.5 Earth radii,
   TIC 4918918). It was **not found**: the search's strongest match was at half the period (0.287 d), score 9.1,
   below the bar of 12. This star has a single short TESS-SPOC light curve here (3,193 points), and its strongest
   peak (0.974 d, score 17.1, matched to a NASA detection) is a different signal. A miss on one known planet is
   counted in the sensitivity numbers below, not explained away.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 3011):** 4 landed on
   stars with no light curve (not measured). Of the 36 measured, 30 were found above the cutoff (95% range 68-92%)
   and 23 also passed every cheap test (48-78%), in line with slice 10's 30/37 found and 22/37 passed. Small fakes
   (0.7-1.25 Earth radii) were found 3 times out of 9; fakes of 1.25-3 Earth radii 27 out of 27. Test failures
   among found fakes: secondary eclipse 4, one season only 3. Six more were matched below the cutoff.

## What a negative here means (and doesn't)

The search and tests together keep about six in ten small ultra-short-period planets around these stars
(23 of 36 fakes), and fewer of the Earth-sized ones. The 29 stars without TESS-SPOC light curves were not searched
at all. No signal reached the deep tests, so NASA's full-frame detection reports were not checked, and nothing
here says NASA missed a signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s11` (run ids
`2026-12-02_usp-kmdwarfs-s11_f0815e` real, `..._8835a2` upside-down, `..._d9dc46` fake planets). Those rows give
`searches/TTS-0142` as their source: the folder was renumbered TTS-0143 after another run took that number
while this one was searching.

## Suggested test improvements

none. (The TOI-5747.01 miss is one known planet on a star with one short light curve; the fake planets in the
same size and period range were found 18 times out of 18, so it is not evidence of a test weakness on its own.
It is logged in the ledger's findings list so a second such miss can be counted.)

## Reproduce

```bash
cd work && cp ../searches/TTS-0143/data/sample.csv . && S=../searches/TTS-0143/scripts
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done      # run/search_*.jsonl, run/search_inv_*.jsonl
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 3011 & done; wait
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0143/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
