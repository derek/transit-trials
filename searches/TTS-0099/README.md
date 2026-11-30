# TTS-0099: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 7 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 2.9 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Thirteen new signals on 7 stars stood out from the noise, and every one failed a
cheap check: ten were not flat between dips (the flatness check), two showed a second, shallower dip half an orbit
later (a sign of a companion star), and one had odd and even dips of different depth. Three more signals, all on one
star, are a NASA detection already (a TCE).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s7` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s7_802cb7` real,
`_33998b` upside-down, `_bf54b4` fake planets).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0098](../TTS-0098/)'s `not_yet_searched.csv` (TIC log g 3.5-4.1, radius 1.6-2.9 Sun, 5,330-6,780 K, T mag 7.2-10.0, contamination ratio < 0.09), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 7.55-7.91° from the pole |
| Not searched yet | 364 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 8 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0096/0097/0098 (shared toolkit `tools/transit` unchanged), frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. Recording passes the shared verdicts table to `record.Recorder` directly |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 213 upside-down peaks vetted; 6 upside-down
   signals passed every other gate, the strongest 10.96 (TIC 55664730, 3.35 d, all-data search). That is below the
   frozen cutoffs, so this slice uses the frozen 12.0 (per-season) and 14.86 (all-data).
2. **Above the cutoff:** 54 real search rows, which are 16 separate signals on 8 stars. 3 match a SPOC TCE (TIC
   294750131 near 3.03 d). **13 are new, on 7 stars, and none passed every cheap gate.**

| New signal | Period | Depth | First failed check |
|---|---|---|---|
| TIC 260266656 | 200.1 d | 319 ppm | odd/even dips differ (G1_oe) |
| TIC 167574513 | 54.41 d | 168 ppm | flatness (G1_oot) |
| TIC 140801683 | 4.058 d | 178 ppm | G1_oot |
| TIC 141940701 | 2.995 d | 178 ppm | G1_oot |
| TIC 141940701 | 2.991 d | 106 ppm | second dip half an orbit later (G1_sec) |
| TIC 55479796 | 2.010 d | 100 ppm | G1_oot |
| TIC 55479796 | 2.004 d | 62 ppm | G1_oot |
| TIC 141940701 | 1.600 d | 73 ppm | G1_oot |
| TIC 141940701 | 0.842 d | 73 ppm | G1_oot only (held, see below) |
| TIC 140801683 | 0.813 d | 56 ppm | G1_oot only (held) |
| TIC 141940701 | 0.784 d | 65 ppm | G1_oot only (held) |
| TIC 167755099 | 0.692 d | 35 ppm | G1_sec |
| TIC 140861548 | 0.642 d | 24 ppm | G1_oot only (held) |

Four short-period signals on three stars failed only the flatness check. The search scripts record those as
`unmeasured` ("held for re-check") rather than ruled out, because the flatness check is known to be too strict on some
stars. They are weak (24-73 ppm) at periods under a day, typical of pulsation or spots on stars this warm, and TIC
141940701 alone shows five related periods (0.78, 0.84, 1.60, 2.99 d), the pattern of a pulsating star rather than a
planet. They are listed in `numbers.json` (`held_for_recheck_g1oot_only`) for the planned flatness re-check after the
DIPLO switch.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 82; TTS-0098
used 81):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 15 (95% range 53-89%) | 11 (34-74%) |

Of the 4 found fakes the gates stopped, 3 failed the flatness check G1_oot first and 1 the size check G3. Slices 4-6
kept 8/20, 7/20 and 4/20; the ranges overlap, so this is not a measurable change.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held until after the DIPLO switch): 3 of the 4
  found fakes the gates stopped failed G1_oot first (3/20 planted, 95% range 5-36%). Across slices 4-7 that is 20 of 80
  planted fakes (95% range 17-35%; TTS-0096 3, TTS-0097 7, TTS-0098 7, this run 3). The cost of loosening it was not
  measured here: 6 upside-down signals already pass every other gate (all below the cutoff), and the 4 real signals
  failing only G1_oot sit at periods typical of pulsation. How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0098's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 82` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
