# Ultra-short-period planets around nearby orange and red dwarfs, slice 10 (no candidate; one lead queued for deep tests)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 9
([TTS-0134](../TTS-0134/)), 27.1 to 28.2 parsecs away (about 88 to 92 light years), and searched their
TESS light curves for dips repeating every 0.2 to 1 day. One new signal passed every cheap vetting test: a
shallow, 40-minute dip every 0.666 days on the small red dwarf TIC 8676350. It is very likely a by-product of
the star's own activity rather than a planet: the same star gives six other signals at unrelated periods, and it
spins once every 0.92 days, which makes it busy with starspots and flares. It also passed three tests only
just. It is an unconfirmed signal, not a candidate, and is queued for the deep tests (pixel test, LEO-Vetter,
hold-out, NASA's full-frame report, TRICERATOPS). The upside-down check let nothing through, so the normal
frozen bar was used. The search found the one known planet in range, TOI-4552.01 (0.30 days).

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0134/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance) (`data/sample.csv`, `scripts/pick.py`); the remaining 6,168 are in `data/not_yet_searched.csv` |
| Searched | All 400 stars, real and upside-down; 363 have TESS-SPOC light curves, 37 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | **DIPLO 0.3.0** (the pinned toolkit since TT PR #339), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests **`calibration/periodic_gates_v8.yaml`** (frozen, unchanged; the same gates as v7, with v8's light-curve cleaning that keeps dip-length runs of low points, switched on by `gates.load` in every script, real, upside-down and fakes alike) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Same scripts as TTS-0134 apart from the v8 switch, the sample, the folder and the fake planets' seed (3010). Slices 1-9 used DIPLO 0.2.0 and v7, so this slice's numbers are comparable but not identical in method |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-12-01T22:49Z) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | All 400 are beyond 20 pc, so the 20-parsec census ([TTS-0070](../TTS-0070/)) did not include them; no earlier project search covered 0.2-1 day orbits on them |

Search 38 minutes on 4 cores (the 40 fake planets ran alongside for the first 9; helper workers took the
lagging workers' lists from the end, and duplicate stars were dropped before vetting, keeping each star's real
and upside-down result from the same worker), vetting tests about 2 minutes.

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 213 upside-down peaks above score 12 were vetted; none passed
   every other test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 70 signals on 30 stars.
   - 25 signals on 12 stars match a TOI or a NASA (SPOC) detection, among them five known planets:
     TOI-4552.01 (0.301 d, the one known planet inside the period range), and, found at a fraction of their period
     and settled on the true one by the vetting step, TOI-488.01 (1.198 d), TOI-4616.01 (1.554 d), TOI-5097.01
     (5.746 d, listed as a known planet) and TOI-2018.01 (7.436 d).
   - 45 signals on 20 stars were new. First failures: light not flat between dips 16, too weak once measured
     properly 10, secondary eclipse 8, odd and even dips differ 7, one dip dominates 3. TIC 274229418 alone gives 7
     (deep dips of 5-12% at 5.2 and 8.4 days: an eclipsing binary star, not a planet).
   - **Passed every cheap test: 1 signal.** TIC 8676350 (red dwarf, 3,240 K, 0.36 solar radii, T mag 10.3,
     28 pc): a 473 ppm dip lasting 0.67 hours every 0.6655 days, score 16.5 (all-data; cutoff 14.86). At this
     star's size that would be a planet about 0.8 times Earth's size. It is not on any NASA list (TOI, CTOI or
     SPOC TCE) and the upside-down light curve has no signal near that period. Three reasons for caution, all from
     this run's own output (`data/triage.jsonl.gz`): (a) the same star gives six other signals above the bar at
     unrelated periods (0.342, 0.510, 0.513, 0.843, 0.854 and 1.198 d), each failing a cheap test, the pattern of
     an active star rather than of one planet; (b) the star spins every 0.918 days (strong, power 0.53), so it is
     young or active and spotted; (c) it passes three tests by a hair: signal-to-noise 7.04 (needs > 7),
     flatness 2.92 (needs < 3), weakest season 2.91 (needs > 2). It is filed as an **unconfirmed signal** and
     queued first for deep tests; until then it is a lead, not a candidate.
   - **Failed only the flatness test (held for re-check):** TIC 8676350 at 0.513 d (the same active star, above)
     and TIC 263105734 at 0.437 d (129 ppm, an orange dwarf spinning every 7.45 days; the upside-down light
     curve has a peak at the same 0.437 d period, score 12.2, so this one is most likely noise). Neither is queued
     separately. TIC 38597904 at 2.135 d also failed only flatness but is a 0.8% deep signal on a star with SPOC
     detections at other periods.
3. **Known planets:** the one TOI in range, the confirmed TOI-4552.01 (0.301 d), was found (score 18.1) and matched
   to NASA's lists. Four known planets outside the range were also found, as above.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 3010):** 3 landed on
   stars with no light curve (not measured). Of the 37 measured, 30 were found above the cutoff (95% range 66-91%)
   and 22 also passed every cheap test (43-74%), in line with slice 9's 29/35 found and 25/35 passed (DIPLO 0.2.0,
   v7). Test failures among found fakes: odd/even 3, one dip dominates 2, flatness 1, one season only 1,
   secondary eclipse 1. Two more were matched below the cutoff.

## What a negative here means (and doesn't)

The search and tests together keep about six in ten small ultra-short-period planets around these stars
(22 of 37 fakes). The 37 stars without TESS-SPOC light curves were not searched at all. No signal has reached the
deep tests yet, so NASA's full-frame detection reports were not checked, and nothing here says NASA missed a
signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s10` (run ids
`2026-12-02_usp-kmdwarfs-s10_132491` real, `..._d54e41` upside-down, `..._267765` fake planets).

## Suggested test improvements

none. (TIC 8676350's narrow passes are not a suggestion: changing a test because of one star is the
`motivated_by` trap; the deep tests will settle it.)

## Reproduce

```bash
cd work && cp ../searches/TTS-0139/data/sample.csv . && S=../searches/TTS-0139/scripts
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done      # run/search_*.jsonl, run/search_inv_*.jsonl
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 3010 & done; wait
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0139/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
