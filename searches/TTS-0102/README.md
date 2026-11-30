# TTS-0102: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 10 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Two new signals on 2 stars stood out from the noise, and both failed the check that
odd- and even-numbered dips have the same depth (what an eclipsing pair of stars looks like). One more signal is a NASA
detection already (a TCE).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s10` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s10_38e1af` real,
`_266e83` upside-down, `_b8221d` fake planets).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0101](../TTS-0101/)'s `not_yet_searched.csv` (TIC radius 1.6-3.0 Sun, 5,670-6,780 K, T mag 7.4-9.9, contamination ratio < 0.05), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 8.65-9.13° from the pole |
| Not searched yet | 268 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 11 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0096 to TTS-0101 (shared toolkit `tools/transit` unchanged), frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. Recording passes the shared verdicts table to `record.Recorder` directly |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 187 upside-down peaks vetted; the strongest
   upside-down signal passing every other gate scored 9.71 (TIC 260502561, 1.455 d), below both frozen cutoffs, so the
   cutoffs stay at 12.0 (per season) and 14.86 (all data).
2. **Above the cutoff:** 25 real search rows, which are 3 separate signals on 3 stars. 1 matches a SPOC TCE (TIC
   167892638 at 1.585 d). **2 are new, on 2 stars, and neither passed every cheap gate.**

| New signal | Period | Depth | Score | Checks failed |
|---|---|---|---|---|
| TIC 300515248 | 1.614 d | 380 ppm | 52.0 | odd/even depths differ (G1_oe), flatness (G1_oot) |
| TIC 260127606 | 301.0 d | 2,452 ppm | 12.3 | odd/even (G1_oe), second dip (G1_sec), flatness (G1_oot), consistency, seasons, too few dips (G2_ntr), too big for a planet (G3_size) |

TIC 300515248's dips alternate in depth, the sign of two stars eclipsing each other at twice the period (about 3.23
days). TIC 260127606's "301-day" signal rests on very few dips that disagree with each other and would need an object
far bigger than a planet: not a planet signal.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 85; TTS-0101
used 84):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 15 (95% range 53-89%) | 3 (5-36%) |

The 5 missed fakes were small (3.2-4.8 Earth radii, 140-303 ppm). Of the 12 found fakes the gates stopped, 6 failed the
flatness check G1_oot first, 5 the size check G3 (the largest fakes on the smallest stars look too big for a planet)
and 1 the second-dip check G1_sec. Slices 4-9 kept 8/20, 7/20, 4/20, 11/20, 7/20 and 4/20; the ranges overlap, so this
is not a measurable change.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held until after the DIPLO switch): 6 of the 12
  found fakes the gates stopped failed G1_oot first (6/20 planted, 95% range 15-52%). Across slices 4-10 that is 40 of
  140 planted fakes (95% range 22-37%). The cost of loosening it was not measured here: no real signal failed only
  G1_oot in this slice. How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0101's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 85` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
