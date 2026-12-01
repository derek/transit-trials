# TTS-0125: planets around A and F stars, northern continuous-viewing zone, slice 3, the last 48 (no candidate, low sensitivity)

**In plain words:** no new candidate. We searched the last 48 hot, fast-spinning stars (A and F types,
6,500-9,600 K, T mag 8.7-9.0) on the north-pole list of [TTS-0078](../TTS-0078/) and [TTS-0082](../TTS-0082/) for
planets crossing in front of them on orbits from half a day to 400 days. 44 new signals cleared the noise bar and
none passed every cheap vetting test. Almost all are the stars' own pulsations: 34 of the 44 show up at the same
period in the upside-down copy of the light curve, where a real dip cannot exist. As in slices 1 and 2, the
pulsations hide all but fairly large planets: the tests kept 3 of 24 planted fake planets, all of them 4-6 Earth
radii. This finishes the 144-star list.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search, ledger line "Planets
around A and F stars slice 3"). Verdict rows: sample `af-dwarfs-north-cvz` in the shared verdicts table, runs
`2026-12-01_af-dwarfs-north-cvz_3b0423` (real), `_b242a9` (upside-down) and `_92b1e5` (fake planets).

## What was searched

| | |
|---|---|
| Sample | the last 48 stars by brightness of the TTS-0078 list (TIC Teff 6,500-10,000 K, log g >= 3.8, T mag <= 9, within 8° of the north ecliptic pole) = TTS-0082's `data/not_yet_searched.csv`, copied to `data/sample.csv` (T mag 8.69-8.99, 6,507-9,633 K) |
| Earlier searches | none of the 48 had a repeating-dip search before (verdicts table checked: only TIC 356015357, a known 11.26 d eclipsing pair, has eclipse-timing and second-eclipse rows) |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); 48 of 48 searched, 0 unmeasured, 0 search or gate errors |
| Periods | 0.5-100 days on the per-season score, 0.5-400 days on the all-data score (toolkit default) |
| Method | DIPLO 0.2.0 (`requirements.lock`), frozen cheap gates `calibration/periodic_gates_v7.yaml` (slices 1-2 used v6; v7 carries the flatness fix). Scripts are TTS-0121's ported search/vetting scripts with this sample, plus TTS-0082's fake-planet recipe ported to DIPLO. Every peak above the frozen per-season floor (12.0) was vetted, real and upside-down alike; signals per star and the cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs` |
| Known-object lists | TOI list fetched 2026-12-01T07:17:51Z, CTOI 2026-12-01T07:17:52Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 29 min (14:50-15:19 UTC, 4 processes, fakes alongside); gates 22 min (15:20-15:42 UTC); whole run ~70 min, over the time box |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down copy, the same 48 stars, the same code):** 218 upside-down peaks vetted; none
   passed every gate except the search score, so the cutoffs stay at the frozen values (12.0 per season,
   14.86 all data).
2. **Above the cutoff:** 186 real search rows, which are 77 separate signals on 28 stars. 33 (on 17 stars) match a
   period NASA's pipeline already lists for the star (SPOC TCEs; for most of these stars that is a pulsation
   period). No TOI or CTOI is on these 48 stars.
3. **44 new signals (on 18 stars), none passed every cheap gate.** First check failed: light wavy between dips
   (G1_oot) 30, second eclipse (G1_sec) 11, odd and even dips differ (G1_oe) 2 (both at 374-395 days), dips not
   consistent from one part of the data to the next (G1b_consistency) 1. 42 of the 44 are at 0.50-4.6 days.
   **34 of the 44 have a signal at the same period (within 0.2%) in the upside-down copy**, the mark of the star's
   own regular brightening and dimming rather than a dip.
4. **Failed only the flatness test:** 10 signals on 8 stars (0.50-0.90 days). Since v7 already carries the
   flatness fix, they are recorded as plain fails, not held for re-check. 8 of the 10 have an upside-down twin;
   the two without one (TIC 233724181 at 0.8584 d, TIC 353937856 at 0.7398 d) sit on stars with many other
   NASA-listed pulsation periods.
5. **Long periods:** no real signal above 20 days passed every other gate, above or below the cutoff.

No signal passed the cheap tests, so no deep tests, TRICERATOPS, literature look-up or TESS-SPOC full-frame
report check were run (AGENTS.md: those are for survivors). Nothing here is claimed as new.

## How sensitive the search is (fake planets, `data/injections.json`)

24 realistic fake planets (`inject.physical_draw`: limb-darkened, impact parameter 0-1, circular orbit, star size
and mass from the TIC), 1-6 Earth radii log-uniform, 0.5-50 days log-uniform, planted into these stars' own light
curves and run through the same search and gates (seed 125, the TTS-0082 recipe).

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 24 | 9 (95% range 21-57%) | 3 (4-31%) |
| 1-2 Earth radii | 14 | 4 (12-55%) | 0 (under 3/14) |
| 2-4 Earth radii | 6 | 2 (10-70%) | 0 (under 3/6) |
| 4-6 Earth radii | 4 | 3 (30-95%) | 3 (30-95%) |
| 0.5-3 days | 10 | 6 (31-83%) | 2 (6-51%) |
| 3-10 days | 8 | 2 (7-59%) | 0 (under 3/8) |
| 10-50 days | 6 | 1 (3-56%) | 1 (3-56%) |

Of the 6 found but rejected, 5 failed the flatness test (G1_oot) and 1 the duration test (G4_dur). Slices 1-3
together: 10 of 72 fakes kept (14%, 95% range 8-24%), slices 1-2 on v6 and slice 3 on v7.

## What this means

A clean negative with low sensitivity, like slices 1 and 2: on pulsating A and F stars the cheap tests mostly
measure the pulsation, not the dip. The flatness fix in v7 did not change that here (5 of 6 rejected fakes still
lost to G1_oot). The pulsation-removal step that would help is parked until after DIPLO 0.3 (Derek's choice), so
"nothing found" here is not evidence that these stars have no planets. The 144-star list is now finished.

## Suggested test improvements

none new. The flatness test (G1_oot) losing fakes on pulsating A/F stars is already in the ledger's findings
(from TTS-0078/0082) and waits for the parked pulsation fix; this run adds its numbers to that line: 5 of 24 fakes
lost to G1_oot on v7 (the same share as slices 1-2 on v6), and 34 of 44 new real signals have an upside-down twin.

## Re-running

In a work folder holding `sample.csv` (a copy of `data/sample.csv`), with the venv from `requirements.lock`
and `NUMBA_NUM_THREADS=1`: `scripts/srch.py K 4` for K = 0-3, `scripts/inject_run.py K 2 12 125` for K = 0-1,
`scripts/triage.py run --floor 12`, `TT_MODEL=... scripts/analyse.py run out --record`, then
`NUMBERS=out/numbers.json scripts/record_inject.py run out/injections.json --record`. Search and vetting
outputs are in `data/*.jsonl.gz`.
