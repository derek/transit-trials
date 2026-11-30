# TTS-0098: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 6 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.7 to 3.3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Thirteen new signals on 11 stars stood out from the noise, and every one failed a
cheap check: eight were not flat between dips (the flatness check), five had odd and even dips of different depth (a
sign of two stars eclipsing each other, or of a few unrelated events lined up by chance). Three more signals are NASA
detections already (TCEs).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s6` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s6_3a6f92` real,
`_344cba` upside-down, `_6c16a5` fake planets).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0097](../TTS-0097/)'s `not_yet_searched.csv` (TIC log g 3.5-4.1, radius 1.7-3.3 Sun, 5,400-6,740 K, T mag 7.6-10.0, contamination ratio < 0.07), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 7.15-7.52° from the pole |
| Not searched yet | 396 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 7 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0096/0097 (shared toolkit `tools/transit` unchanged), frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. Recording passes the shared verdicts table to `record.Recorder` directly |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 232 upside-down peaks vetted; 2 upside-down
   signals passed every other gate, the strongest 13.1 (TIC 55605718, 3.89 d, all-data search). That is below the
   frozen all-data cutoff 14.86, so this slice uses the frozen 12.0 (per-season) and 14.86 (all-data).
2. **Above the cutoff:** 56 real search rows, which are 16 separate signals on 13 stars. 3 match a SPOC TCE (TIC
   294869549 at 1.18 d; TIC 375056762 at 3.05 d and 1.40 d). **13 are new, and none passed every cheap gate.**

| New signal | Period | Depth | First failed check |
|---|---|---|---|
| TIC 142142602 | 399.4 d | 484 ppm | odd/even dips differ (G1_oe) |
| TIC 141429030 | 392.8 d | 135 ppm | G1_oe |
| TIC 348897766 | 240.6 d | 4.1% | G1_oe (also 211.5 d, 5.8%: deep, unequal dips, most likely an eclipsing star pair or a few unrelated events) |
| TIC 300033922 | 167.5 d | 0.29% | G1_oe |
| TIC 141278888 | 8.77 d | 116 ppm | flatness (G1_oot) |
| TIC 350933865 | 1.840 d | 28 ppm | G1_oot |
| TIC 141278888 | 1.757 d | 43 ppm | G1_oot only (held, see below) |
| TIC 55605718 | 1.590 d | 38 ppm | G1_oot |
| TIC 167724880 | 1.416 d | 129 ppm | G1_oot |
| TIC 141608224 | 1.021 d | 54 ppm | G1_oot only (held) |
| TIC 30033581 | 0.699 d | 36 ppm | G1_oot only (held) |
| TIC 364325752 | 0.555 d | 222 ppm | G1_oot only (held) |

Four short-period signals failed only the flatness check. The search scripts record those as `unmeasured` ("held for
re-check") rather than ruled out, because the flatness check is known to be too strict on some stars; they are weak
(36-222 ppm, scores 12.3-14.7, just over the cutoffs) and at periods typical of starspots or pulsation on stars this
warm. They are listed in `numbers.json` (`held_for_recheck_g1oot_only`) for the planned flatness re-check after the
DIPLO switch.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 81; TTS-0097
used 80):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 15 (95% range 53-89%) | 4 (8-42%) |

Of the 11 found fakes the gates stopped, 7 failed the flatness check G1_oot first, 2 the second-dip check G1_sec, 1 the
size check G3 and 1 the odd/even check G1_oe. Slice 5 (TTS-0097) kept 7/20 (18-57%) and slice 4 (TTS-0096) 8/20
(22-61%); the ranges overlap, so this is not a measurable change.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held until after the DIPLO switch): 7 of 11 found
  fakes the gates stopped failed G1_oot first (7/20 planted, 95% range 18-57%). Across slices 4-6 that is 17 of 60
  planted fakes (95% range 19-41%; TTS-0096 3, TTS-0097 7, this run 7). The cost of loosening it was not measured here: on this run 2 upside-down signals
  already pass every other gate, and the 4 real signals failing only G1_oot sit at periods typical of spots or
  pulsation. How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0097's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 81` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
