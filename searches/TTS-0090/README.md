# TTS-0090: eclipse timing from full-frame images (the third-star sweep's leftover 600 pairs)

**Result: no new third-star candidate.** 17 eclipsing pairs show eclipse-timing changes more than 5 times larger than copies of their own eclipses, but none of them has enough separate seasons of data to pin down a third star's orbit. They are listed below as leads for later TESS years and for Gaia DR4. Run 29-30 Nov 2026 (from 23:29 UTC). Nothing was sent outside the project.

## In plain words

When two stars eclipse each other, the eclipses keep time like a clock. If a hidden third star circles the pair, it tugs the pair nearer to us and then farther away, so the eclipses arrive a few minutes early, then a few minutes late, in a slow repeating pattern. The third-star sweep ([TTS-0074](../TTS-0074/)) timed 1,569 pairs from TESS's 2-minute data, but had to skip 600 pairs that TESS recorded only in its full-frame pictures (one picture every 30, 10 or 3.3 minutes, depending on the year). This search times those 600 from the full-frame pictures.

Most of these pairs were seen in only 3 to 6 sectors (a sector is about four weeks), often several in a row. That is enough to see that the eclipses drift, but a third star's orbit has seven numbers to pin down, and a handful of looks can't do that. So this slice mostly finds leads, not orbits.

## The sample

- The 600 pairs of [TTS-0074](../TTS-0074/README.md#the-sample) skipped for having fewer than 3 two-minute sectors ([`data/targets.csv`](data/targets.csv); same catalogue rows: Prša et al. 2022, detached, at least 3 TESScut sectors over about 3 years).
- None had an `etv.screened` row in the shared verdicts table other than TTS-0074's "skipped" ones.
- Light curves through the shared cache (`lccache`): TESS-SPOC full-frame light curves (`tess-spoc`, PDCSAP flux) where they exist, otherwise MIT's Quick-Look Pipeline (`qlp`, raw SAP flux), per sector ([`scripts/fetch_ffi.py`](scripts/fetch_ffi.py), [`data/fetch_status.json`](data/fetch_status.json)). No download failed.

## What was done, step by step

The code is TTS-0074's, with the changes for full-frame data listed under [Process notes](#process-notes).

| Step | What | Pairs |
|---|---|---|
| 0 | Known answer before the sample: Carousel (TIC 300560295), timed from its full-frame light curves only ([`data/known.json`](data/known.json)) | Period check halved 20.589 d to 10.294 d by itself; wobble ±20.1 min, sine period 2,405 d (2-minute data in TTS-0074: ±19.7 min, 2,342 d) |
| 1 | Period check (odd/even and half-phase eclipses) | 457 checked: 353 kept, 93 halved, 2 doubled, 9 unmeasured |
| 2 | Time every eclipse with a template fit | **431 timed.** 143 skipped (fewer than 3 sectors with data, or under 300 days), 1 skipped (period under 0.2 d), 16 timing failed, 9 period check failed (unmeasured) |
| 3 | Per-sector averages; score = how much a wave improves on a straight line (needs 5 sectors) | **108 scored**; the other 323 had fewer than 5 sectors with timed eclipses (unmeasured for a wobble) |
| 4 | Sample null: each pair's own eclipse copied into a quiet part of its own light curve at a perfectly steady period, timed the same way | 88 measured ([`data/null_sample.csv`](data/null_sample.csv)) |
| 5 | Shortlist: score above the null's 95th percentile (60.1) | 53 ([`data/shortlist.csv`](data/shortlist.csv)) |
| 6 | Noise ceiling: 12 copies per pair at 12 quiet phases; the real timing change must be at least 5 times the largest copy's | 47 measured, 6 unmeasured (fewer than 6 copies timed), **17 pass** ([`data/ceiling_result.csv`](data/ceiling_result.csv)) |
| 7 | Orbit fit (light travel time) to every eclipse time ([`data/fits/`](data/fits/)) | 17 |
| 8 | TTS-0074's sorting rules: at least 7 sectors; deeper and shallower eclipses move together; period pinned to 10% and no longer than 1.5 times the data; minimum third-star mass under 5 Suns ([`data/sort17.csv`](data/sort17.csv)) | 17 → 4 → 2 → 1 → **1** |
| 9 | The one pair left, TIC 363933313: 80-period re-scan with the period held fixed at each ([`data/scan_363933313.json`](data/scan_363933313.json)) and planted wobbles at full, half and quarter size ([`data/inject/`](data/inject/)) | **Not pinned down**: 1,450 days (χ²r 17.7) and 145 days (χ²r 18.0) fit equally well. Planted wobbles: 6 of 9 recovered (Wilson 95% range 35-88%) |

The sample null's 95th percentile (60.1) is far below TTS-0074's (410) because these pairs have 5 or 6 scored sectors instead of 5 to 9. Each pair's own 12-copy test (step 6) is the deciding rule.

## Results

### Leads: timing changes with no usable orbit

These 17 pairs' eclipses drift by more than 5 times what copies of their own eclipses do. That is a real change in eclipse timing, but with 5 to 9 sectors (often in only 3 or 4 separate seasons) this data can't say whether a third star causes it. Starspots, a slowly turning orbit or a wrong catalogue period can also move eclipses.

| Star | Pair's period | Sectors | Timing change | vs own copies | Eclipses move together? | Best-fit orbit (not pinned) |
|---|---|---|---|---|---|---|
| TIC 80059889 | 3.0319 d | 5 | ±9.5 min | 76x | no second eclipse | 2,309 ± 146 d |
| TIC 279314488 | 1.8326 d | 5 | ±8.3 min | 49x | yes | 1,318 ± 20 d |
| TIC 278706358 | 6.9025 d | 5 | ±3.8 min | 21x | yes | 187 ± 2 d |
| TIC 219338651 | 1.2658 d | 9 | ±4.5 min | 16x | no (opposite: turning orbit?) | 547 ± 13 d |
| TIC 220388567 | 3.6453 d | 6 | ±3.4 min | 16x | yes | 3,220 ± 2 d |
| TIC 100917608 | 4.1238 d | 5 | ±1.6 min | 14x | yes | 1,551 ± 8 d |
| TIC 441422220 | 3.7001 d | 5 | ±3.5 min | 13x | yes | 1,806 ± 65 d |
| TIC 219308281 | 2.8574 d | 7 | ±11.6 min | 11x | yes | 2,586 ± 618 d |
| TIC 320913313 | 5.4688 d | 6 | ±5.8 min | 9x | yes | 2,515 ± 136 d |
| TIC 363933313 | 4.6866 d | 7 | ±1.5 min | 9x | yes | 773 ± 21 d (re-scan: no single valley) |
| TIC 271924412 | 4.1506 d | 5 | ±19.5 min | 8x | yes | 134 d (third star over 5 Suns: not plausible) |
| TIC 120414806 | 2.5531 d | 6 | ±2.9 min | 8x | yes | 534 ± 4 d |
| TIC 33665328 | 2.0539 d | 5 | ±1.9 min | 8x | yes | 740 ± 27 d |
| TIC 231714759 | 5.4613 d | 7 | ±3.8 min | 8x | no (opposite) | 535 ± 8 d |
| TIC 160085375 | 1.4030 d | 6 | ±9.3 min | 7x | no second eclipse | 240 d (fit poor) |
| TIC 425675208 | 3.4084 d | 6 | ±3.4 min | 7x | no (opposite) | 688 ± 29 d |
| TIC 91369561 | 3.9831 d | 6 | ±7.9 min | 5x | yes | 160 d (third star over 5 Suns: not plausible) |

Timing change = half the peak-to-peak of the per-sector averages; copies ratio and orbit from [`data/ceiling_result.csv`](data/ceiling_result.csv) and [`data/sort17.csv`](data/sort17.csv). The "best-fit orbit" errors come from a fit with 7 numbers to 5-9 points and mean little: most periods sit in shallow valleys, and eccentricities run into the fit's 0.95 limit.

The literature look-up (`tools/literature.py`) was not run on these 17: they are leads, not cases. Run it before any of them becomes a case.

**Clean negative for the rest.** That does not rule out third stars in them: 323 of the 431 timed pairs had fewer than 5 sectors with timed eclipses, too few for a wobble score, and with 5 or 6 sectors only large, fast wobbles stand out.

## What could turn a lead into a candidate

- **More TESS years.** Each new season adds one point to the timing curve. With 7 or more well-separated seasons the orbit can be fitted.
- **Gaia DR4 (2 Dec 2026).** A third star should also make the pair's position wobble. A Gaia orbit or acceleration on one of these stars, at a period that fits its timing, would be a strong independent sign ([TTS-0073](../TTS-0073/README.md) has the Gaia timing test).
- **Older ground-based eclipse times** (ASAS, WASP), as was done for Trinity, can stretch the baseline back by 10-20 years.

## Process notes

New or changed steps, also logged in [docs/PROCESS_GUIDE.md](../../docs/PROCESS_GUIDE.md):

- **Full-frame light curves.** Per sector, TESS-SPOC (PDCSAP flux) if there is one, else QLP's raw SAP flux (QLP's KSPSAP is spline-flattened and can bend an eclipse). Neither gives comparable per-point errors, so each point gets its sector's robust point-to-point scatter. TESS-SPOC covered only some sectors of these stars; QLP filled most of the rest.
- **Mixed exposures.** The eclipse template is built from the finest-cadence eclipses when there are at least 3 of them (200-s or 10-min data), and the model is averaged over the exposure (5 sub-steps) when a sector's exposure is more than 1.5 times longer. The template's bin count follows the cadence (20 to 100 bins).
- **Lower minimum point counts**, so 30-minute sectors are not dropped: 8 points around an eclipse for the odd/even depth (was 20), 2 inside and 4 beside it (was 5 and 10), 6 out-of-eclipse points for the local straight-line normalisation (was 20), 10 in-eclipse points summed over the whole light curve for the secondary-eclipse search (was 20).
- **The copies are made the same way as before**: the template is planted at the data's own time stamps without exposure averaging, so in 30-minute sectors the copies are a little sharper than real eclipses. This can only make the copies noisier, which makes the 5x rule stricter, not looser.
- **Seasons, not sectors.** TIC 363933313 passed TTS-0074's "at least 7 sectors" rule with sectors 12, 39, 66, 93 and 100-103: four of the seven are one long look. A fixed-period re-scan then showed no single period valley. Future slices should count separate seasons.
- **Speed.** Download 4 minutes (most files were already cached); timing about half an hour for 600 pairs on 4 cores; sample null a few minutes; 12-copy ceilings about 15 minutes for 53 pairs; 17 orbit fits plus a 160-period scan of 4 stars did not finish in 30 minutes (the scan was cut to one star and 80 periods, 3 cores).
- **Work folder** `/root/work5/` (scripts and light curves on local disk; rerun `scripts/fetch_ffi.py` to download again, then `batch.py`, `null_batch.py 1 ...`, `null_batch.py 12 ...`, `fit_pool.py`, `scan1.py`, `inject.py`, `record_verdicts.py`).

## Files

- [`scripts/`](scripts/): TTS-0074's code adapted for full-frame data (`etv2.py`, `run_star.py`), plus `fetch_ffi.py`, `known.py`, `fit_pool.py`, `scan1.py`, `record_verdicts.py`.
- [`data/etv_summary.csv`](data/etv_summary.csv): one row per pair. [`data/null_sample.csv`](data/null_sample.csv), [`data/ceiling12.csv`](data/ceiling12.csv), [`data/ceiling_result.csv`](data/ceiling_result.csv), [`data/sort17.csv`](data/sort17.csv).
- Verdicts table: sample `etv-ffi-2026-11-30`, run `2026-11-30_etv-ffi-2026-11-30_2881e2`.
