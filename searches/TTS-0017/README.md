# Planets around Sun-like stars in the southern continuous-viewing zone, second slice (clean negative, plus a sensitivity check)

**In plain words:** this is the second batch of the Sun-like stars that TESS watches almost non-stop near the
south ecliptic pole. We searched the next 130 stars for small, regular dips a planet would make. Every strong
signal was either already flagged by NASA's pipeline or failed the cheap light-curve checks. **No new planet
candidate.**

This time we also planted 120 fake planets into these stars' real light curves and ran the same search and checks
on them, to see what the search can actually find. The answer is useful: the search itself finds most fake planets
bigger than about 2.5 Earth radii (74% of all fakes), but the "is the light flat between dips?" check then throws
out more than half of what was found, mostly the strongest, short-period ones. That check needs fixing before
the remaining ~380 stars are searched (queued).

Run 26 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Slice 1 is
[`../gdwarf-south-cvz-2026-11-26/`](../gdwarf-south-cvz-2026-11-26/).

## What was searched

| | |
|---|---|
| Stars | rows 1-130 of slice 1's `data/not_yet_searched.csv` (same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole), 4.7°-6.7° from the pole, T mag 5.6-11.0: `data/slice2_130.csv` |
| Overlap with other runs | 21 of the 130 had a `search.screened` row in the verdicts table, all from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`) |
| Method | shared toolkit `tools/transit`, periods 0.5-100 days; gates `calibration/periodic_gates_v4.yaml` (unchanged) |
| Known-object lists | TOI and CTOI lists fetched 2026-11-26T02:34 UTC; SPOC TCEs from the cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json` and `data/injections.json`)

1. **Search:** 130 stars. One star, TIC 176873028, could not be searched (`unmeasured`, see below).
2. **Noise baseline (upside-down null, same 130 stars):** 81 upside-down peaks vetted; none passed every other
   gate, so the frozen cutoffs (SDE 12.0 per season, 14.86 all data) stand.
3. **Above the cutoff:** 99 signals on 28 stars.
   - 56 signals on 15 stars match a TOI, CTOI or SPOC TCE: already known.
   - 43 signals were new. **0 passed the cheap gates.** First failures: wavy light between dips 33, secondary
     eclipse 4, odd/even difference 3, one event carrying the signal 2, uneven dip depths 1.
   - Only one new signal failed nothing but the flatness check (TIC 141425702, 1.45 d), and it is far from flat
     even with the red-noise-aware version of that check (11.8 against a cutoff of 3). So this negative does not
     hinge on the flatness problem below.
4. **Known planets:** the 130 stars hold three TESS candidates (`data/toi_recovery.csv`). TOI-214.01 (18.6 d) was
   found (SDE 165). TOI-214.02 (9.7 d), on the same star, was not: after the stronger signal was masked, other
   peaks outranked it. TOI-6957.01 (161 d) is beyond the 100-day range.
5. **Fake planets (120 planted, 1.5-6 Earth radii, 1-60 days, `scripts/inject_run.py`):** 88 found above the
   cutoff, 36 also passed the cheap gates (1 could not be run).

   | Planted size, period | planted | found | passed gates |
   |---|---|---|---|
   | 1.5-2.5 Earth radii, 1-10 d | 18 | 12 | 6 |
   | 1.5-2.5 Earth radii, 10-60 d | 19 | 0 | 0 |
   | 2.5-4 Earth radii, 1-10 d | 28 | 27 | 3 |
   | 2.5-4 Earth radii, 10-60 d | 16 | 12 | 12 |
   | 4-6 Earth radii, 1-10 d | 22 | 22 | 3 |
   | 4-6 Earth radii, 10-60 d | 16 | 15 | 12 |

   Of the 52 found fakes that failed a gate, 47 failed the flatness check (`G1_oot`) first, and 37 failed
   nothing else.

## Things this run learned

- **The flatness check (`G1_oot`) rejects strong short-period planets in long light curves.** Fake planets of
  2.5-6 Earth radii with periods under 10 days were found 49 times out of 50, but only 6 passed the gates. The
  check compares the folded light curve away from the dip with its error bars; with 30-60 sectors the error
  bars become tiny, so small leftovers (dip edges, trend residue) look "not flat". The red-noise-aware variant
  (`oot_chi2_red`, already computed by `vet.py`) helps only partly (median 4.4 for the fakes rejected only by this check against a
  cutoff of 3). Fixing it needs a new frozen cutoff file (v5) calibrated with its own null and injections, not a
  change in this run, so it is queued. The real signals in this slice fail other gates too, so the negative stands.
- **Small planets on longer orbits are out of reach** at this cutoff: 0 of 19 fakes of 1.5-2.5 Earth radii with
  10-60 day periods were found.
- **A second planet on the same star can be missed** (TOI-214.02): the search masks the strongest signal and
  searches again, but the second signal did not make the top peaks.
- **Toolkit bug, TIC 176873028:** its light curve is fine (33 sectors), but after detrending more than half of the
  15-minute bins are exactly 1.0, so the scatter estimate is 0 and every point is clipped. The star is recorded as
  `unmeasured`; `transit.periodic.prep` should treat zero scatter as an error and the detrending should be checked.
- **The ~99-100 day signal appears again** on unrelated stars (TIC 31380847, 149539058, 149970875), as in slice 1:
  an instrument effect, all rejected by the gates.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 130 stars' TESS data. Given the injection results,
it says little about planets smaller than 2.5 Earth radii beyond 10 days, or about strong short-period planets
that the flatness check would have rejected. Per-star results are in the shared verdicts table, sample
`gdwarfs-south-cvz` (run ids `2026-11-26_gdwarfs-south-cvz_285686` real, `..._0668a8` upside-down,
`..._e084e0` injected; test `search.injection_recovery` added to `tests.csv` for the fakes).

## Files

| Path | What |
|---|---|
| `scripts/prefetch.py`, `scripts/srch.py` | download and search (real and upside-down per star; run as `srch.py K 4` for K = 0-3, in a work folder holding `slice2_130.csv`) |
| `scripts/triage.py` | vet every peak above SDE 12 with the v4 gates |
| `scripts/analyse.py` | cutoffs, funnel, `numbers.json`, verdict rows |
| `scripts/toi_recovery.py` | were the known TOIs found |
| `scripts/inject_run.py`, `scripts/record_inject.py` | fake planets, their summary and verdict rows (seeds 1 and 2) |
| `data/*.jsonl.gz` | raw search, vetting and injection output |
| `provenance.json` | code version, inputs, cutoff file, packages |

Light curves are not committed; `scripts/prefetch.py` downloads them again through the shared cache.
