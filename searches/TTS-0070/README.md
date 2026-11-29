# TTS-0070: planets around the nearest stars, everything within 20 parsecs (clean negative)

**In plain words:** we searched every star within 20 parsecs (65 light years) that has a NASA TESS light curve,
2,037 stars in all, most of them small red dwarfs, for planets crossing in front of them on orbits from half a day
to 400 days. Any find here would be one of the closest planets known. **No new candidate survived.** Two new
signals passed every cheap check, an Earth-sized one every 3.52 days on TIC 355815567 and a slightly larger one
every 26.0 days on TIC 258822427, but both were then ruled out as false alarms by the deeper tests: their
individual dips do not agree with each other, and for the 3.52-day signal the dip is missing from the half of the
data held back for a check. The search does see real planets around these stars: it re-found 34 of the 46 known
TESS planets and planet candidates in the sample.

Run 28-29 November 2026 by Claude (model `claude-opus-5-5`) for Derek, in the thread "Hunt planets around the
nearest stars" (part 1 of the ledger's nearby-star census; part 2, the Gaia DR4 wobble check of the same list,
waits for DR4 on 2 December). Verdict rows: sample `nearby-20pc-census` in the shared verdicts table (run ids in
`provenance.json`).

## What was searched

| | |
|---|---|
| Sample | Every TIC star within 20 pc (TIC distance column): 5,437 entries. Dropped: 336 catalogue duplicates, splits and artifacts; 2,730 entries fainter than T mag 16 (T 17-21, almost all spurious Gaia parallaxes of faint sources, and too faint for TESS); Alpha Centauri A and B (TIC 399646462, 471011145, 471011144, as the ledger asked). **2,314 stars** (`data/sample.csv`, `scripts/sample.py`), 1.3-20.0 pc |
| With a light curve | **2,037** have TESS-SPOC full-frame light curves (`data/light_curves.csv`, median 3 sectors, up to 43). 277 have none in the archive (`data/no_lightcurve.csv`): recorded as `unmeasured`, not as clear |
| Kinds of star searched | 1,287 red (M) dwarfs, 221 orange (K), 126 Sun-like (G), 72 hotter (F/A), 16 giants or subgiants, 315 with no TIC temperature (mostly white dwarfs and unresolved pairs) |
| Very bright stars | 316 searched stars are brighter than T mag 6.8, where TESS's pixels saturate; NASA's pipeline then uses taller apertures that collect the spilled light. They were searched and judged exactly like the rest (same gates, same cutoff). 68 new signals on them all failed cheap checks (odd/even 50, second eclipse 9, light wavy between dips 6, other 3); none of the upside-down survivors is on a bright star |
| Earlier searches | 639 of the 2,314 already had verdict rows, almost all from TTS-0021 (the 500 nearest K and M dwarfs, but only for orbits of 0.2-1 day). About 100 had been searched before at half a day and longer (planet runs 1-3, white dwarfs). For the rest this is the first search |
| Periods | 0.5-100 days on the per-season score, 0.5-400 days (or half the data span) on the all-data score: the toolkit default |
| Method | shared toolkit `tools/transit` at main `eb7eebc` (the search, gate and deep-test code is unchanged on main since then), gates `calibration/periodic_gates_v6.yaml`, deep tests `calibration/deep_tests_v6.yaml`. Every peak scoring above the frozen per-season cutoff (12.0) was vetted, real and upside-down alike; the cutoffs can never go below the frozen values, so lower peaks could not pass |
| Data | TESS-SPOC light curves through the shared cache (`lccache`), fetched through MAST's download API (`scripts/mastpatch.py`) because archive.stsci.edu refused connections from cloud machines that day (same files) |
| Known-object lists | TOI list fetched 2026-11-29T05:59:14Z, CTOI list 2026-11-29T05:59:16Z, SPOC TCEs (file date 2026-11-26), NASA confirmed planets 2026-11-28T21:26:36Z, T16 2026-11-26; period ratios n/m up to 10. NASA's full-frame (TESS-SPOC FFI) detection reports checked for both survivors (MAST, 2026-11-29T06:45Z): none for either star |

## What happened (numbers from `data/numbers.json`, `data/injections.json`, `data/toi_recovery.csv`, `data/deep_*.json`)

1. **Noise baseline (upside-down null, the same 2,037 stars, the same code):** 3,920 upside-down peaks vetted.
   7 upside-down signals pass every gate except the search score, all on red dwarfs at 17-20 pc. The strongest
   scored 16.57 on the all-data score (TIC 220131144, 40.5 days), above the frozen cutoff of 14.86, so **this
   sample's all-data cutoff is 16.57** (per-season cutoff 12.0 unchanged). All 7 are recorded as null survivors.
2. **Above the cutoff:** 607 separate signals on 457 stars. 169 match a known TOI, CTOI, TCE or confirmed planet
   (on 128 stars). **438 are new (on 352 stars), and 2 passed every cheap gate.** First check failed by the other
   436: odd/even dips differ 251, light wavy between dips 62, second eclipse 59, too weak once measured 23, one
   dip carries the signal 16, depth not consistent 16, other 9.
3. **The two cheap-gate survivors and the deep tests:**

| | TIC 355815567 | TIC 258822427 |
|---|---|---|
| Star | red dwarf, 0.17 Sun radii, 3,150 K, 17.7 pc, T mag 12.3 | red dwarf, 0.53 Sun radii, 3,540 K, 11.7 pc, T mag 8.1 |
| Signal | every 3.5195 days, 2,700 ppm (0.27%), 0.54 h, 11 dips in 2 sectors (47, 60) | every 25.981 days, 420 ppm (0.04%), 3.2 h, 3 dips in sectors 56, 82, 83 |
| Size if real | about 1.0 Earth radii | about 1.2 Earth radii |
| Score | 18.2 (cutoff 16.57), S/N 8.8 | 28.8 (cutoff 16.57), S/N 18.9 |
| Star density from the dip shape | agrees (1.2 sigma) | agrees (1.3 sigma) |
| Which star dims (pixels) | target is the best host | not measured (the planted control dip was not recovered) |
| Shape test (could it be a larger body?) | not measured (too noisy) | not measured (too noisy) |
| **LEO-Vetter** | **false alarm** (dips disagree with each other: CHI 14.3; MES 8.8) | **false alarm** (dips disagree with each other: CHI 70.5; MES 14.3) |
| Held-out check (recorded only) | **dip missing**: expected S/N 7.1 over the 6 held-back dips, measured 0.8 | not measured (only 3 dips) |
| Gaia flags | none | none (RUWE 1.05; flagged variable, solar-like class) |
| TRICERATOPS | not run: already ruled out (AGENTS.md rule: survivors of the star, fit, pixel and LEO tests only) | not run: already ruled out |
| **Verdict** | **Ruled out** (false alarm) | **Ruled out** (false alarm) |

   For TIC 258822427 the period is also uncertain: one dip in 2022 and two in 2024 fit many periods. Neither star
   is on any NASA list.

4. **Known planets (`data/toi_recovery.csv`):** the sample holds 46 TOIs with a period (24 confirmed, 10 known
   planets, 12 candidates, on 34 stars). **34 were found above the cutoff** (74%, 95% range 60-84%); 4 more were found
   below it and 8 were missed (for example LHS 1140 b at 24.7 d, TOI-2011.01 at 11.6 d and the three TOI-6276 candidates at 4.5-7.9 d).
   Of the 34 found, **22 would also pass every cheap gate** if they were new (65% of 34, 95% range 48-79%): the other 12
   fail a second-eclipse check (4, three of them ultra-short orbits such as GJ 367 b), light wavy between dips (2),
   odd/even (3) or one dip carrying the signal (3). These are the known gate weaknesses already logged for
   ultra-short periods and long light curves.
5. **Fake planets (80 planted, `data/injections.json`):** realistic limb-darkened transits (`inject.physical_draw`),
   0.7-4 Earth radii, 0.5-50 days, any crossing point, on random sample stars. **36 found above the cutoff** (45%,
   95% range 35-56%) and **23 passed the gates** (29%, 20-39%).

| Fakes | Planted | Found | Passed the gates |
|---|---|---|---|
| 0.7-1.25 Earth radii | 27 | 4 | 2 |
| 1.25-2 Earth radii | 24 | 13 | 10 |
| 2-4 Earth radii | 29 | 19 | 11 |
| 0.5-3 days | 35 | 21 | 14 |
| 3-10 days | 16 | 9 | 5 |
| 10-50 days | 29 | 6 | 4 |

   Found but rejected: odd/even 5, light wavy between dips 3, second eclipse 3, size 1, seasons 1. 10 more were
   found below the cutoff.

## What a negative here means (and doesn't)

With most of these stars watched for only 2-4 TESS sectors, the search sees planets bigger than about 1.25 Earth
radii on orbits shorter than about 10 days reasonably well (about half to two thirds found), Earth-sized planets
rarely (4 of 27 fakes, 95% range 6-32%), and orbits longer than 10 days poorly (6 of 29, 10-38%). So this rules out large, short-period
transiting planets around most of these stars, not Earth-sized or temperate ones. 277 stars (12%) could not be
searched at all because TESS-SPOC made no light curve for them, among them some of the very nearest red dwarfs
and many of the brightest stars.

## Files

- `data/sample.csv` (2,314 stars), `data/light_curves.csv` (sectors per star), `data/no_lightcurve.csv` (277 unmeasured)
- `data/search.jsonl.gz`, `data/search_inv.jsonl.gz` (all peaks, real and upside-down), `data/triage.jsonl.gz`,
  `data/triage_inv.jsonl.gz` (vetted peaks above 12), `data/numbers.json` (funnel, cutoffs, every new signal)
- `data/deep_355815567.json`, `data/deep_258822427.json` (every deep test), `data/injections.json` (+ `_raw.jsonl`),
  `data/toi_recovery.csv`
- `scripts/`: `sample.py` -> `fetch.py` -> `srch.py K 4` (4 processes, `NUMBA_NUM_THREADS=1`) -> `triage.py run --floor 12`
  -> `analyse.py run out --record` -> `deep.py TIC P` -> `record_deep.py`; `inject_run.py K 4 20 29` -> `record_inject.py run out/injections.json --record`.
  Light curves are not in the repo; `fetch.py data/sample.csv` downloads them again through the shared cache
  (about 15 minutes, a few GB on local disk). Run time: search 6.4 h, vetting 3.7 h, fakes 0.5 h on 4 cores.

## Next

- Part 2 of the census (queued in the ledger): Gaia DR4 wobble and companion check of the same 2,314 stars after 2 December.
- The 277 stars with no TESS-SPOC light curve could be searched with NASA's 2-minute light curves where they exist
  (`lccache` source `spoc2min`) or MIT's Quick-Look light curves; not done here.
