# Why the search missed long orbits, and the check on the fix (27 Nov 2026)

**In one line:** the toolkit's search never tried periods longer than 100 days, so a planet on a wider,
cooler orbit could not be found however clear its dips were. It now tries periods up to 400 days (or as long
as the data can show 3 dips). More long-period planets are found, no upside-down signal passes, but most of
the new finds still score just under the detection cutoff, so the number that *pass* has not gone up yet.

Everything named here as a TOI is a NASA candidate or a known planet, used only as a known answer.

## What went wrong

The search folds a star's light curve at many trial periods. Two limits stopped it at long periods:

- `periodic.search` had a fixed upper period of **100 days**, and the vetting step (`vet.refine`) had the same
  limit when it checks whether a signal is really at 2x or 3x its first period.
- Below that, the limit was the data span divided by 1.5, which allows periods that can only show 2 dips;
  gate G2_ntr asks for 3, so those trials only added noise.

Planting fake planets in real light curves (500-star red-dwarf calibration set, `data/base_long.json.gz`) showed
it plainly: at 104-196 days, 0 of 7 fakes with 3-4 dips and 4-10 times deeper than the noise were found.

## TOI-2327.01, the one the hourly run missed

TOI-2327.01 (TIC 177308364, 82.8 days, 1,018 ppm) is below 100 days, so the limit was not its problem.
The star is spotted and varies by about 1% over a few days. In the light curves the toolkit reads (TESS-SPOC
full-frame images, 35 sectors) only 2-3 of its 9 expected dips are clean; the others fall in gaps, on sector
edges, or under the spot wobble. Its best score at 82.8 days is 6.4, against a cutoff of 14.86. It stays a
hard case for this search; NASA found it in the 2-minute light curves, which the toolkit does not read yet.

## The fix

`tools/transit/periodic.py`:
- `PMAX = 400` days, and `max_period(t)` = the shorter of 400 days and half the data span (room for 3 dips).
- The per-season score keeps its 100-day limit (`SEMI_PMAX`): above that a season holds one or two dips, and
  that score would only add up single bumps.
- `vet.refine` uses the same range.

No cutoff changed and no gates file changed. Tests (`tests/test_toolkit_search.py`): a 150-day planet with
4 dips on a two-year star is found and folded to the right period; the same search with the old 100-day
limit misses it (go-red); the longest period leaves room for 3 dips; the per-season score stops at 100 days.

## Before and after on long orbits

Two new lines in the deep scorecard (`tools/scorecard.py`), because the existing planted planets are all at
1-30 days and could not show a long-period gain or loss:

- **49 known TOIs at 20-200 days** (`data/long_tois.csv`): 48 drawn at random (seed 2026) from the 316
  ExoFOP TOIs with period 20-200 d, planet candidate or confirmed, catalogue S/N 12-60 and depth under
  6,000 ppm, that have at least 3 dips in the TESS-SPOC light curves (`data/long_tois_drawn.csv` has all 58
  drawn; `scripts/pick_tois.py`), plus TOI-2327.01. ExoFOP list fetched 2026-11-27 03:08 UTC.
- **40 fake planets at 20-200 days** planted in real light curves of the calibration stars, each with at
  least 3 dips in the data and a total signal-to-noise of 10-25 (`scorecard.long_injections`).

| On the same light curves | Before | After |
| --- | --- | --- |
| Known 20-200 day TOIs found by the search (of 49) | 38 | 41 |
| ... and passing every quality gate | 21 | 21 |
| Fake 20-200 day planets found (of 40) | 21 | 29 |
| ... and passing every gate | 14 | 14 |

Sources: `data/base_tois.json.gz` and `data/before_inj.json.gz` (code on main before the fix),
`tests/scorecard_baseline_run.json` (after, final code), written by `scripts/longcard.py` and `tools/scorecard.py`.
Gained TOIs: TOI-791.01 (139.3 d) and TOI-2286.01 (179.4 d), both above the old limit, and TOI-5724.01 (69.7 d),
whose 3 dips are now folded at the right period instead of a 2x alias that used to be out of range. None lost.
(`data/after_long.json.gz` is the first version of the fix, before the shortlist change below: 39 and 28.)

### Why passing did not go up

At long periods a star has only 3-5 dips in the data, and a few chance dips in the noise (sector edges,
spots) add up to a score as high as a real planet's. So the score of a real long-period planet stands less far
above its neighbours, and most new finds land just under the all-data cutoff of 14.86. Lowering the cutoff
would be a loosening, and the upside-down run below shows it would let noise through (a 14.47 at 140 days).

Tried and parked: a score that leaves out the single strongest dip at each trial period (`scripts/robust.py`).
On 12 planted planets it put 1 more on top of its star's spectrum (5 vs 4), but it also raised the noise
peaks, and it would need its own upside-down calibration. Not worth a new cutoff file for that gain.

## Does the wider search let noise through?

Same check as for every widening of the search: the identical search on the upside-down light curves of the
500 calibration red dwarfs (`scripts/run_null.py` from `searches/coherent-range-null-2026-11-26/`, gates
`periodic_gates_v5`; v6 only adds a gate, so it can only stop more). All 500 measured, none unmeasured.

- 850 upside-down signals scored above 12 and were vetted (123 per-season, 727 all-data; was 132 and 427).
- **None passes at the frozen cutoffs** (`data/null_cutoffs.json`).
- Two upside-down all-data signals now pass every *other* gate, both new long periods: TIC 199609241 at
  140.3 days (score 14.47) and TIC 278199738 at 185.4 days (12.75). Both are below 14.86, so the cutoffs stay,
  but the margin at long periods is small: below 100 days the vetting gates stop the noise, above 100 days the
  cutoff does. A change that lowers the all-data cutoff or weakens G2_ntr / G1_seasons must repeat this run.
- The search takes longer: the 500-star upside-down run took about 3.5 hours on 4 cores.
- The run was done twice. The first pass (before the shortlist fix below) gave the same answer (0 passing, the
  same two near misses); its verdict rows are marked superseded.

Verdict rows: shared table, sample `long-periods-2026-11-27` (data_kind `inverted`).

## Full scorecard (never-get-worse rule)

Run on this branch on top of main with `periodic_gates_v6`, 100 upside-down stars, 60 short-period fakes, plus the new long-period lines (`python3 tools/scorecard.py --deep --markdown --update-baseline`, full output in `tests/scorecard_baseline_run.json`). Nothing is worse; the four new lines get their first values.

| Metric | What it counts | Before (baseline) | After | |
| --- | --- | --- | --- | --- |
| `toi_signals_pass` | known TOIs whose recorded signal passes every quality gate (of 24) | 10 | 10 | same |
| `null_false_alarms` | upside-down null signals (500 stars) that pass every gate: false alarms | 0 | 0 | same |
| `answer_key_planets_kept` | settled planets the Gaia vetting gates keep (answer key) | 5 | 5 | same |
| `answer_key_fps_caught` | settled false positives the Gaia vetting gates catch (answer key) | 5 | 5 | same |
| `syn_planets_found` | synthetic planted planets the search finds | 15 | 15 | same |
| `syn_planets_pass` | synthetic planted planets found AND passing every gate | 13 | 13 | same |
| `syn_false_alarms` | synthetic signals passing every gate that are not a planted planet | 0 | 0 | same |
| `deep_toi_found` | known TOIs the real search finds again (of 24) | 22 | 22 | same |
| `deep_toi_pass` | known TOIs found AND passing every quality gate | 16 | 16 | same |
| `deep_null_false_alarms` | upside-down real light curves: signals passing every gate | 0 | 0 | same |
| `deep_inject_found` | fake planets planted in real light curves that the search finds | 59 | 59 | same |
| `deep_inject_pass` | planted fakes found AND passing every gate | 51 | 51 | same |
| `deep_long_toi_found` | known 20-200 day TOIs (49, each with >= 3 dips in our data) the real search finds | None | 41 | new |
| `deep_long_toi_pass` | known 20-200 day TOIs found AND passing every quality gate | None | 21 | new |
| `deep_long_inject_found` | fake 20-200 day planets (40, >= 3 dips, S/N 10-25) planted in real light curves, found | None | 29 | new |
| `deep_long_inject_pass` | planted 20-200 day fakes found AND passing every gate | None | 14 | new |

The first full run (before the shortlist fix below) had one loss: planted fakes found 59 -> 58. A planted 14-day planet
was pushed out of its star's shortlist by a broad noise hump at about 150 days that filled all 6 slots of the
all-data score. Fix (`periodic._peaks`): periods past 100 days get their own 3 slots per score, and long peaks
within 2% of a stronger one count as the same hump, so the 6 slots for periods up to 100 days work exactly as
before. Test: `test_long_period_noise_hump_does_not_take_short_period_slots` (fails with one shared pool).
One other planted fake (9.98 d) is missed both on main and on this branch when re-run here; the baseline's 59
matches this branch.

## Next steps (not done here)

- A long-period score that copes with a few chance dips (for example one built on each dip's own
  signal-to-noise, as Kepler's pipeline does), with its own upside-down cutoff for periods above ~20 days.
- Read TESS 2-minute light curves where they exist (TOI-2327.01).
