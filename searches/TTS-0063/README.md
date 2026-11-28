# TTS-0063: how often would Gaia DR4 catch a planet's dip? The fake-transit test with realistic look times

**Result: with realistic Gaia DR4 look times, a 1% deep dip on a star brighter than Gaia magnitude 17 is detected
with its true period in about half the trials (24 of 50, 95% range 35-61%), against 30% (15 of 50, 19-44%) with
Gaia DR3's look times; on fainter stars (magnitude 17-21) dips of 1% or less are almost never caught.** The old
stand-in for DR4's look times (DR3 times plus a copy shifted three years later) gives the same answers within the
ranges, so the plan's earlier estimates hold. This is preparation for the Gaia DR4 searches (data out 2 December
2026), not a search: no real star was searched for dips, and nothing was found or ruled out.

## In plain words

Gaia takes a quick snapshot of each star every few weeks, about 80 times over the 5.5 years in Gaia DR4. A planet
passing in front of its star dims it for a few hours, so Gaia only "sees" the dip if a couple of snapshots happen to
land inside it. To know what a normal hit rate looks like before the real data arrive, we plant fake dips in
realistic, noisy copies of real Gaia light curves and count how often our search finds them, with the true period.

The previous run ([TTS-0062](../TTS-0062/README.md)) fetched ESA's public forecast of every moment Gaia looks at
200 test stars and showed it matches the real DR3 data (87% of forecast looks became a data point). It ran out of
time before the fake-dip test itself. This run is that test.

## What was done

- **Inputs, unchanged from TTS-0062:** the 200 test stars (`../TTS-0062/data/templates.csv`, quiet stars from the Gaia DR3
  brightness files, Gaia magnitude 9.5-20.8) and their forecast look times (`../TTS-0062/data/gost_transits.csv.gz`).
- **Same trial code:** `scripts/s01_inject.py` calls TTS-0062's trial function unchanged (`../TTS-0062/scripts/s03_inject.py`,
  search code `discovery-gaia-dr4/scripts/gaiats.py` in the project files). Each trial uses one star's real error bars,
  Gaussian noise, a box-shaped dip of 0.3%, 1% or 3% at a random period of 0.5-10 days, on a Sun-like star (density
  1.4 g/cc, dips of about 2-4 hours) or a red dwarf (10 g/cc, about 1 hour). The search is the same box search the
  DR4 plan will use. A trial "finds" the dip if its signal strength (SNR) beats the cutoff **and** the true period
  (or half or twice it) is among the search's ten best periods.
- **Three versions of the look times, on the same star, period and phase in each trial:** `dr3` (the star's real
  2014-2017 snapshots), `dr4_shift` (the old stand-in: those plus a copy shifted by about 1,038 days) and `dr4_gost`
  (the real DR3 snapshots plus the forecast looks from June 2017 to January 2020, thinned at random at that star's own
  measured keep rate from TTS-0062, so looks that would not become data are not counted).
- **Cutoff from an upside-down run:** 100 no-dip trials per version, searched with the light curve flipped, through
  the same code. The cutoff is the strongest signal any of them gave.
- **Changes from TTS-0062's plan, so it fits an hour:** 100 trials per depth and version (1,200 in all) instead of 200;
  half the trials on the 61 stars brighter than Gaia magnitude 17 (closer to Search 1's target stars, magnitude
  13.5-16.5) and half on the 139 fainter ones, so each group gets its own numbers; every finished trial is written at
  once (`data/inject_v3.jsonl.gz`), so a stop keeps what was done. All 1,200 finished, in about 16 minutes on 4 cores.
- `scripts/s02_analyse.py` recomputes every number below from `data/inject_v3.jsonl.gz` and writes `numbers.json`.

## Numbers (from `numbers.json`)

**Upside-down (no-dip) trials:** strongest signal SNR 5.52 (`dr3`), 6.04 (`dr4_shift`), 5.80 (`dr4_gost`), 100 trials
each; none above SNR 7 (0 of 100 per version, under 3/100).

**Dip found with its true period (SNR above the upside-down cutoff and true period in the top 10).** Count, with
the 95% range in brackets:

| Dip depth | Stars | DR3 look times | Old DR4 stand-in | DR4 forecast (GOST) |
|---|---|---|---|---|
| 0.3% | G < 17 | 4/50 (3-19%) | 6/50 (6-24%) | 2/50 (1-14%) |
| 0.3% | G 17-21 | 0/50 (under 3/50) | 0/50 | 0/50 |
| 1% | G < 17 | 15/50 (19-44%) | 24/50 (35-61%) | 24/50 (35-61%) |
| 1% | G 17-21 | 0/50 (under 3/50) | 1/50 (0-10%) | 1/50 (0-10%) |
| 3% | G < 17 | 14/50 (17-42%) | 27/50 (40-67%) | 26/50 (39-65%) |
| 3% | G 17-21 | 4/50 (3-19%) | 10/50 (11-33%) | 9/50 (10-31%) |
| 3% | all | 18/100 (12-27%) | 37/100 (28-47%) | 35/100 (26-45%) |

**Dip detected at all (SNR above the cutoff, period not checked),** G < 17: 1% deep 32/50 (DR3), 34/50 (stand-in),
35/50 (forecast); 3% deep 34/50, 42/50, 42/50. Getting the period right is the harder part: about two thirds of the
detected dips on DR4-length data come with the true period among the top ten.

**Sun-like stars vs red dwarfs** (found with true period, DR4 forecast, G < 17, 25 trials each): 1% deep 18/25 vs 6/25,
3% deep 16/25 vs 10/25. Red dwarf dips are short (about 1 hour), so fewer snapshots land in them.

**Snapshots per trial, median:** DR3 51.5 (G < 17) and 44.5 (fainter); DR4 forecast 90 and 82; old stand-in 103 and 89.
Snapshots inside the dip, median: 1-2 (DR3), 2-3 (DR4 forecast), 3-4 (stand-in).

**Spread between methods:** the forecast and the stand-in agree within 4 trials of 50 at every depth and brightness (1 of 50 or less at
1% and 3%), far smaller than the 95% ranges of about +-13%. The stand-in has 8-14% more snapshots than the forecast, which shows as slightly more snapshots inside each dip but not as a measurable change in hit rate.

## What it means

- The Gaia DR4 dip search (Search 1 in `discovery-gaia-dr4/PLAN.md`) is right to focus on stars brighter than about
  magnitude 17 and on deep dips (hot Jupiters, brown dwarfs, eclipsing binaries): there, DR4 should catch the dip with
  its true period in roughly half the cases, almost twice as often as DR3. Shallow dips (0.3%, a Neptune-size planet
  round a Sun-like star) stay out of reach.
- On release day, a recovery rate of known transiting planets far below these numbers would mean something is wrong
  with our handling of the DR4 data, not that the planets are missing. These rates are the "normal" to compare with.
- The earlier cutoff guess of SNR ~7 for the full DR4 sample is still the safer choice: 100 no-dip trials per version
  topped out near 6, and a sample of thousands of stars will reach higher.

## Limits

- 50 trials per group, so each fraction carries a range of about +-13%; differences smaller than that are not
  differences.
- Fake noise is white (no stellar flicker or Gaia's systematic jumps), so real recovery will be somewhat lower.
- Box-shaped dips, periods 0.5-10 days only. The forecast keep rate per star is the DR3 rate; DR4's processing may keep a
  different share.
- These are fake dips on test stars; nothing here is a measurement of any real star or planet.

## Files

- `scripts/s01_inject.py`: runs the trials (resumable; appends to `data/inject_v3.jsonl`, gzipped afterwards).
- `scripts/s02_analyse.py`: all numbers above, with Wilson 95% ranges, into `numbers.json`.
- `data/inject_v3.jsonl.gz`: one line per trial (star, mode, depth, period, density, SNR, best period, hits).
- Verdict rows: run `2026-11-28_gaia-dr4-inject-gost-200_13cd0a` (1,200 rows: 900 planted trials pass/fail, 300
  upside-down trials as info), test `search.injection_recovery`.
