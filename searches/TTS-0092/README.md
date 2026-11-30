# TTS-0092: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 3 (one signal followed up with deep tests: not a candidate)

**Update (TTS-0104, 30 Nov 2026 17Z):** LEO-Vetter, missing from the run environment before the DIPLO switch, has now been run on TIC 40893005's 0.5373-day signal: false alarm. The signal is ruled out. See [TTS-0104](../TTS-0104/).

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used
up the hydrogen in their cores and swollen to about twice its size) near the south ecliptic pole, where TESS
watches most of the year. **One signal passed every cheap vetting test: a very faint, very regular dip every 0.537
days on TIC 40893005 (34 parts per million, about 1.2 Earth widths if it were a planet).** It is not a candidate:
its deep tests (does the dip length fit the star's size, which star in the pixels dims, LEO-Vetter, and TRICERATOPS
if it survives those) did not finish inside this run's time box, so they are queued as the first job for the next
run. The star is a hot (6,800 K) star with several other brightness rhythms (0.714 d and 0.972 d, the second already
a NASA TCE that fails our second-dip check), which makes a pulsation far more likely than a planet. The other 5 new
signals failed a cheap check. This is the first slice of this hunt run with the fixed flatness test
(`periodic_gates_v7`).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s3` in the shared verdicts table.

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0085](../TTS-0085/)'s `not_yet_searched.csv` (TIC log g 3.5-4.1, radius 1.6-3.5 Sun, 5,000-6,800 K, T mag < 10, contamination ratio < 0.1), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 5.4-6.1° from the pole. The queue line asked for 64; this machine had 4 cores, so 32 fit the hour |
| Not searched yet | 492 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 4 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured |
| Method | Same scripts as TTS-0085 (shared toolkit `tools/transit` unchanged at main `e3dfd8c`), with one difference: the cheap gates are the current frozen `calibration/periodic_gates_v7.yaml` (the narrow flatness fix, merged 29 Nov) instead of v6. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. A new signal whose only failed gate is G1_oot is still written as "held for re-check" (PROCESS_GUIDE), but none did that here |
| Known-object lists | TOI list fetched 2026-11-29T05:59:14Z, CTOI 2026-11-29T05:59:16Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 193 upside-down peaks vetted; the best
   upside-down signal passing every other gate scored 10.4 (TIC 149538780, 1.99 d), below the frozen cutoffs, so
   **the frozen cutoffs (12.0 per season / 14.86 all data) stand.**
2. **Above the cutoff:** 58 real search rows, which are 12 separate signals on 9 stars. 6 match a SPOC TCE (3 stars),
   **6 are new (on 6 stars), and 1 passed every cheap gate.**

| New signal | Period | Depth | First check failed |
|---|---|---|---|
| TIC 40893005 | 0.5373 d | 34 ppm | **none: passed every cheap gate**, deep tests queued |
| TIC 55784567 | 0.5639 d | 26 ppm | too faint to trust (SNR under 7, G1_snr) |
| TIC 177039559 | 2.6946 d | 36 ppm | not seen in enough seasons (G1_seasons) |
| TIC 177160604 | 14.38 d | -10 ppm | not a dip at all (the "dip" is a brightening, G1_depth) |
| TIC 374997695 | 83.90 d | 148 ppm | light wavy between dips (G1_oot), most of the signal from one event (G1_single) |
| TIC 149175396 | 224.66 d | 3,583 ppm | one event only (odd/even not measurable, G1_oe), far bigger than a planet (G3_size: about 17 Earth widths) |

**About TIC 40893005** (T mag 9.8, 6,800 K, 1.9 Sun radii, 1.5 Sun masses, 294 pc; from `data/triage.jsonl.gz`):
the 0.5373-day dip is 34 ± 3 ppm deep, lasts 2.9 hours, is seen in 1,368 crossings, odd and even dips agree (0.5σ),
there is no second dip (0.1σ), the light between dips is flat (χ² 1.10), and no single event carries more than 4%
of it. NASA's list has no detection at this period. But the same star also shows signals at 0.7136 d and 0.9716 d;
the 0.9716 d one is a SPOC TCE and fails our second-dip and flatness checks, and the upside-down light curve shows
0.9716 d (score 33.7) and 0.7136 d (18.5). A star this hot sits where many stars pulsate gently with periods of a
fraction of a day to a few days (so-called γ Doradus pulsations), and such a star usually has several periods at
once. So the most likely reading is one more pulsation period, not a planet; the deep tests decide.
The upside-down copy of this star does not show the 0.5373 d period above the noise floor.

### Deep tests on TIC 40893005 (follow-up run, 30 Nov 2026 02:50-03:35 UTC)

**Result: not a candidate. The signal stays an unconfirmed signal: the deep tests could not confirm it, and the
strongest clue says it is not a steady transit.** The dip does not show up again in the half of the data that did not
set its timing (hold-out test: S/N 0.7 there, depth only 0.18 of the other half's; a steady dip should give S/N 3 or
more and a similar depth). That hold-out test is recorded only and does not count toward the verdict, so the signal is
not formally ruled out; but with two kill tests not measured it cannot pass either:

| Test (`deep_tests_v7`) | Result | Source |
|---|---|---|
| Which star dims (pixel.host) | **not measured**: the dip is too weak in the pixels to locate | `data/deep_side_40893005.json` |
| Centroid shift | information: 20.6" median offset, single-sector error 10" (no decision at this depth) | same |
| Small/large circle photometry | not measured (score within 4 sigma of the cut) | same |
| Neighbour circles | 8 neighbours bright enough to cause the dip measured; 1 not excluded | same |
| LEO-Vetter | **not measured**: the `leo_vetter` package is not installed in this environment | same |
| Hold-out (split half) | information: **not seen again** (S/N 0.7, depth ratio 0.18) | same |
| Gaia flags (RUWE 0.65, no orbit, not a Gaia EB, RV scatter 1.2 km/s) | none raised | same |
| NASA full-frame (TESS-SPOC FFI) report | no report for this star (MAST, fetched 2026-11-30T03:25:36Z) | same |
| Star density and dip shape fit | did not finish in the time box (the shape step alone ran over 35 minutes on this many crossings) | not measured |
| TRICERATOPS | not run: only for signals that clear the kill tests | |

Verdict rows: run `2026-11-30_subgiants-south-cvz-s3_77e6cb` (final verdict `unmeasured`). The steps after the slow fit were run beside it by `scripts/side.py`, which calls the same toolkit functions with the
same calibration (`deep_tests_v7`) as `deep_periodic`; it changes no result.

**Literature** (`tools/literature.py`, 2026-11-30T03:15:53Z, `data/literature_40893005/`; 17 of 22 look-ups answered,
SIMBAD and three VizieR tables did not answer, so this is incomplete): no paper about a planet or variable here, no VSX
entry. Two catalogue papers list the star: Avallone et al. 2022 (2022ApJ...930....7A), a TESS spin-period study, which
gives APOGEE values 6,131 K, log g 4.02, 1.99 Sun radii, 1.35 Sun masses, v sin i 8.3 km/s, and classes its spin
period as a "suspect detection"; and Boettner et al. 2024 (2024A&A...692A.150B), a PLATO target-population list (thin/thick
disk), which says nothing about variability. The APOGEE temperature is cooler than the TIC's 6,800 K, which puts the
star at the cool edge of where gamma Doradus pulsations occur; the 0.71 d and 0.97 d rhythms could be pulsation or
spots. Either way the 0.537 d signal does not behave like a steady transit in the hold-out test.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 78; TTS-0085
used 77):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 19 (95% range 76-99%) | 8 (22-61%) |

Of the 11 found fakes the gates stopped, 4 failed the flatness check G1_oot first, 4 the size check G3 (fakes up to
12 Earth widths on 2-Sun-radius stars can look bigger than a planet) and 3 the second-dip check. In slice 2 (v6
gates) the flatness check stopped 19 of 24 found fakes first and the gates kept 9 of 40 (12-38%). The ranges overlap,
so this run alone does not show that the v7 fix keeps more long transits, although the flatness losses look smaller.

## Suggested test improvements

None. (The flatness check on long transits is already in the ledger findings; this run's counts, 4 of 11 lost
found fakes stopped first by G1_oot, are added to that line.) From the deep-test follow-up: none either. Two gaps are
environment or run-time problems, not test weaknesses: LEO-Vetter is not installed in the run environment, and the
density/shape fit on a signal with 1,368 crossings does not finish within an hourly run.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes), `deep.py` (deep tests
  on one survivor), `side.py` (the deep steps after the fit, run beside a slow fit; same code and calibration)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times, deep-test output for
  TIC 40893005 (`deep_side_40893005.json`) and its literature look-up (`literature_40893005/`)
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0085's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out`,
`inject_run.py K 2 10 78` for K = 0, 1, `record_inject.py run out/injections.json`, and
`deep.py 40893005 0.5373188399325349` for the survivor.
