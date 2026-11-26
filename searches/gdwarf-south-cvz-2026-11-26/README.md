# Planets around Sun-like stars in the southern continuous-viewing zone, first slice (clean negative)

**In plain words:** TESS stares almost non-stop at one patch of sky around the south ecliptic pole, so stars
there have one to five years of light curves. We searched the 129 Sun-like (G-type) dwarf stars nearest the
middle of that patch for small, regular dips a planet would make, using the project's shared toolkit. Every
strong signal was either already flagged by NASA's own pipeline, or failed the cheap light-curve checks (wavy
light between dips, unequal alternate dips, a second eclipse that marks a pair of stars, or one big glitch
carrying the whole signal). **No new planet candidate.** Nothing survived the cheap checks, so no expensive
tests were run, as designed. This was one hourly run (time box ~40 min); the other 508 stars of the sample
are queued for later runs.

Run 26 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Stars | TIC dwarfs, 5,300-6,000 K, radius < 1.3 Sun, log g 4.1-5.0, T mag < 11, within 10° of the south ecliptic pole (RA 90°, Dec -66.56°), contamination ratio < 0.3: 637 stars (`data/sample637.csv`) |
| This slice | the 129 closest to the pole (most TESS sectors), `data/searched129.csv`; the rest is `data/not_yet_searched.csv` |
| Overlap with other runs | none for repeating dips: no star had a periodic-search row in the verdicts table. 105 of the 637 were in the single-dip search of Sun-like stars, a different test |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); 0 download failures |
| Method | shared toolkit `tools/transit` (both scores: per season and all data), periods to 100 days; gates `calibration/periodic_gates_v4.yaml` |

## What happened, step by step (numbers from `data/numbers.json`, made by `scripts/analyse.py`)

1. **Search:** 129 stars, no errors. Every peak with a score (SDE) above 12 was vetted: 105 real, 101 upside-down.
2. **Noise baseline (upside-down null, same 129 stars):** no upside-down signal passed the other gates, so
   the frozen cutoffs (SDE 12.0 per season, 14.86 all data) stand. Using the larger of the frozen value and this
   sample's null can only make the cutoff stricter.
3. **Above the cutoff:** 105 signals on 26 stars (many are the same signal found several times).
   - 46 signals on 13 stars match a SPOC detection (TCE) at some period ratio: already known to NASA's pipeline.
   - 59 signals were new. **0 passed the cheap gates.** First failures: wavy out-of-transit light 39, secondary
     eclipse 8, odd/even difference 8, one event carrying the signal 4.
4. **Can it find known planets here?** The 129 stars hold 5 TESS planet candidates (TOI list fetched
   2026-11-26T02:34 UTC): TOI-707.01/.02 (52.8 d, 17.5 d), TOI-1212.01 (105.6 d) and TOI-6690.01/.02 (762 d,
   905 d). The last three are beyond the 100-day search range. TOI-707.01 and .02 were not found above SDE 12
   (`data/toi_recovery.csv`). So this slice says little about completeness; the next slices should add
   fake-transit injections.

## Things this run learned

- **Downloads are the bottleneck for continuous-viewing-zone stars** (30-60 sectors each): ~2.5 minutes for a
  cold star, ~5 stars/minute overall with 4 search processes plus a 12-thread prefetch. An hourly slice is
  therefore ~130 stars, not the whole 637.
- **Several stars show signals near 99-100 days** (TIC 150163695, 150191258, 41593971, 150271420, 176958231),
  some of them SPOC TCEs too. The same period on unrelated stars points to an instrument effect (roughly
  every few TESS sectors), not planets; all failed the gates. Worth a common-period check in the toolkit.
- Vetting every peak above SDE 8 took ~30 s per peak; vetting only above 12 (the floor used for the frozen cutoffs)
  kept the slice inside the time box.

## What a negative here means (and doesn't)

It does **not** mean these 129 stars have no planets: the cutoff is strict, the gates lose about a third of
real planets, and the two known candidates inside the period range were not recovered. It means: no strong,
clean, new repeating dip below 100 days in these stars' TESS data. Per-star results are in the shared verdicts
table, sample `gdwarfs-south-cvz` (run ids `2026-11-26_gdwarfs-south-cvz_c95d7e` real,
`2026-11-26_gdwarfs-south-cvz_a6f776` upside-down).

## Files

| Path | What |
|---|---|
| `scripts/sample.py` | the TIC query for the 637-star sample |
| `scripts/prefetch.py`, `scripts/srch.py` | download and search (real and upside-down per star, 4 processes; expects `slice300.csv` = first 300 rows of the sample) |
| `scripts/triage.py` | vet every peak above SDE 12 with the v4 gates |
| `scripts/analyse.py` | cutoffs, funnel, `numbers.json`, verdict rows |
| `data/search*.jsonl.gz`, `data/triage*.jsonl.gz` | raw search and vetting output |
| `provenance.json` | code version, inputs, cutoff files, packages |

Light curves are not committed; `scripts/prefetch.py` downloads them again through the shared cache.
