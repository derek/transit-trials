# Ultra-short-period planets around the 500 nearest K and M dwarfs (clean negative)

**In plain words:** some planets orbit so close to their star that a "year" lasts less than a day. Our
earlier planet searches only looked at orbits of half a day or longer, so the shortest orbits (about 5 to
12 hours) had never been searched. This run took the 500 nearest orange and red dwarf stars (all closer than
14 parsecs, about 46 light years) and searched their TESS light curves for dips repeating every 0.2 to 1 day.
Every strong signal was either already known to NASA or failed the cheap light-curve checks. **No new planet
candidate.** The two known ultra-short-period planets in the sample, GJ 367 b (7.7-hour orbit) and GJ 806 b
(22-hour orbit), were both found.

Run 26 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, all sky: 10,261 stars (`data/tic_raw.csv`, `scripts/sample.py`). **Slice 1 = the 500 nearest** (1.8-14.0 pc; 430 red M dwarfs, 70 orange K dwarfs; `data/slice1.csv`) |
| Searched | 466 stars with TESS-SPOC full-frame light curves (`data/searched_ok.csv`). 34 have none in the archive (`data/no_lightcurve.csv`), recorded as `unmeasured` |
| Periods | 0.2-1.0 days. Earlier runs searched 0.5 d and up, so 0.2-0.5 d is new for every star; 31 of the 500 were in an earlier search at 0.5 d and up (verdicts table) |
| Method | shared toolkit `tools/transit` unchanged; the period range is a search argument (`pmin=0.2, pmax=1.0`). Gates `calibration/periodic_gates_v4.yaml` (unchanged) |
| Known-object lists | TOI list fetched 2026-11-26T02:34:21Z, CTOI list 2026-11-26T02:34:22Z, SPOC TCEs from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/toi_recovery.csv`, `data/injections.jsonl`)

1. **Noise baseline (upside-down null, same 466 stars):** 415 upside-down peaks above SDE 12 were vetted; none
   passed every other gate, so the frozen cutoff (SDE 12.0, per-season score) stands for this period range.
   Note that the raw score alone would not have been enough: many upside-down peaks scored far above 12 (up to
   161), most near 0.2 d, the short end of the range. The gates, not the score, remove them.
2. **Above the cutoff:** 523 signals on 97 stars.
   - 81 signals on 34 stars match a TOI, CTOI or SPOC TCE (NASA already flagged them, often at a whole-number
     multiple of the period).
   - 442 signals on 87 stars were new. **0 passed the cheap gates.** First failures: too weak once measured
     properly (signal-to-noise below 7) 178, light not flat between dips 113, odd/even difference 76,
     secondary eclipse 68, one event or uneven dips 6, too weak in some seasons 1. Half of the new signals (218)
     sit at 0.20-0.25 d, the edge of the range, where the upside-down run shows the same pile-up: noise, not planets.
3. **Known planets:** the slice holds two TESS planets with periods under 1 day. GJ 367 b (TOI-731.01, 0.3219 d)
   was found at SDE 69.8, and GJ 806 b (TOI-4481.01, 0.9263 d) at SDE 155.5 (strongest at half its period).
   Both matched as known.
4. **Fake planets (60 planted, 0.7-3 Earth radii, 0.2-1 d):** 47 found (78%), 15 passed the gates (25%).
   By size: 0.7-1.25 Earth radii 17 of 22 found, 8 passed; 1.25-2: 16 of 20 found, 4 passed; 2-3: 14 of 18
   found, 3 passed. Gate failures among found fakes: flatness 17, rotation 15, seasons 4, secondary 4, one event 2.

## What a negative here means (and doesn't)

The search itself sees ultra-short-period planets well around these nearby stars (78% of fakes found, both
real ones found). The cheap gates are the weak point: only a quarter of found fakes pass them, and the bigger
the planet, the less likely it passes. **Both real known planets would have been rejected by the flatness
check** (G1_oot 3.6 and 3.2 against a cutoff of 3) if they had been new. This is the flatness-check weakness
already logged for long light curves, now also seen at very short periods. So this negative rules out
strong, clean signals only; 30 new signals on 20 stars failed *only* the flatness check
(`data/failed_only_flatness.csv`). All of them have flatness values of 10 or more (the two real planets: 3.2-3.6),
so none looks like a planet missed by a hair, but they should be re-checked once a fixed flatness gate exists.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-nearest500` (run ids
`2026-11-26_usp-kmdwarfs-nearest500_398018` real, `..._413402` upside-down).

## Things this run learned (for the regression-gate scorecard)

- **Flatness check rejects real ultra-short-period planets:** GJ 367 b and GJ 806 b fail G1_oot by a small
  margin (3.6, 3.2 vs 3). With 0.2-1 d periods every sector holds dozens of transits, so the folded error bars
  are tiny, as with long light curves.
- **The rotation check fires on planted planets:** 15 of 47 found fakes failed G1_rot. Not yet checked why; the
  likely cause is that at periods under a day the planted dips themselves set the "spin period" measured from
  the same light curve.
- **The search score piles up at the short end of the range** (0.20-0.25 d) in both real and upside-down light
  curves; the gates remove it, but a score cutoff alone would not.

## Reproduce

```bash
cd searches/usp-kmdwarfs-2026-11-26 && mkdir -p work && cd work && cp ../data/slice1.csv .
python3 ../scripts/prefetch.py
for k in 0 1 2 3; do python3 ../scripts/srch.py $k 4 & done; wait          # run/search_*.jsonl
python3 ../scripts/triage.py run --floor 12
TT_MODEL=<model id> python3 ../scripts/analyse.py run out [--record]
cp ../data/toi_in_sample.csv . && python3 ../scripts/toi_recovery.py run out/toi_recovery.csv
cp ../data/searched_ok.csv . && for k in 0 1 2 3; do CUT_SEMI=12 python3 ../scripts/inject_run.py $k 4 15 7 & done
```
Light curves come through the shared cache (`lccache`), not this folder. Raw search and triage output is in
`data/*.jsonl.gz`.

## What's next

The remaining 9,761 stars of the sample (14-40 pc) are queued as further slices in the hourly ledger. They are
better run after the flatness and rotation checks are fixed, since those decide what this search can find.
