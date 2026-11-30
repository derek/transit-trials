# TTS-0100: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 8 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Eight new signals on 6 stars stood out from the noise, and every one failed a cheap
check: seven were not flat between dips (the flatness check) and one, a 398-day signal, had odd and even dips of
different depth. Two more signals are NASA detections already (TCEs).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s8` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s8_8867fc` real,
`_d7e949` upside-down, `_4fb6a2` fake planets).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0099](../TTS-0099/)'s `not_yet_searched.csv` (TIC log g 3.6-4.1, radius 1.6-3.1 Sun, 5,500-6,760 K, T mag 7.4-10.0, contamination ratio < 0.09), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 7.91-8.28° from the pole |
| Not searched yet | 332 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 9 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0096 to TTS-0099 (shared toolkit `tools/transit` unchanged), frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. Recording passes the shared verdicts table to `record.Recorder` directly |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 211 upside-down peaks vetted; 5 upside-down
   signals passed every other gate, the strongest 11.18 (TIC 358181741, 10.41 d, all-data search). That is below the
   frozen cutoffs, so this slice uses the frozen 12.0 (per-season) and 14.86 (all-data).
2. **Above the cutoff:** 51 real search rows, which are 10 separate signals on 6 stars. 2 match a SPOC TCE (TIC
   348996134 at 2.152 d, TIC 260127863 at 0.5636 d). **8 are new, on 6 stars, and none passed every cheap gate.**

| New signal | Period | Depth | First failed check |
|---|---|---|---|
| TIC 260189000 | 398.3 d | 384 ppm | odd/even dips differ (G1_oe) |
| TIC 300287649 | 4.945 d | 77 ppm | flatness (G1_oot) |
| TIC 348996134 | 2.161 d | 56 ppm | flatness (G1_oot) |
| TIC 382269606 | 2.086 d | 65 ppm | flatness (G1_oot) only (held, see below) |
| TIC 382269606 | 2.080 d | 83 ppm | flatness (G1_oot) only (held, see below) |
| TIC 141944417 | 1.839 d | 120 ppm | flatness (G1_oot) |
| TIC 260127863 | 1.832 d | 154 ppm | flatness (G1_oot) |
| TIC 260127863 | 1.550 d | 138 ppm | flatness (G1_oot) only (held, see below) |

Three short-period signals on two stars failed only the flatness check. The search scripts record those as
`unmeasured` ("held for re-check") rather than ruled out, because the flatness check is known to be too strict on some
stars. TIC 382269606's pair (2.080 and 2.086 d) is one signal found twice in the per-season search, and TIC 260127863
already has a NASA TCE at 0.5636 d and two more new periods, 1.550 d (held) and 1.832 d: several unrelated periods on one warm star point
to pulsation or spots rather than a planet. They are listed in `numbers.json` (`held_for_recheck_g1oot_only`) for the
planned flatness re-check after the DIPLO switch. TIC 348996134's new 2.161 d signal sits next to its NASA TCE at 2.152 d and is
likely the same variation. The 398-day signal on TIC 260189000 (384 ppm) is close to the
search's 400-day limit, so it rests on very few dips, and those dips differ in depth.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 83; TTS-0099
used 82):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 19 (95% range 76-99%) | 7 (18-57%) |

Of the 12 found fakes the gates stopped, 6 failed the flatness check G1_oot first, 4 the size check G3 (the largest
fakes on the smallest stars look too big for a planet) and 2 the second-dip check G1_sec. Slices 4-7 kept 8/20, 7/20,
4/20 and 11/20; the ranges overlap, so this is not a measurable change.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held until after the DIPLO switch): 6 of the 12
  found fakes the gates stopped failed G1_oot first (6/20 planted, 95% range 15-52%). Across slices 4-8 that is 26 of
  100 planted fakes (95% range 18-35%; TTS-0096 3, TTS-0097 7, TTS-0098 7, TTS-0099 3, this run 6). The cost of
  loosening it was not measured here: 5 upside-down signals already pass every other gate (all below the cutoff), and
  the 3 real signals failing only G1_oot sit at periods typical of pulsation. How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0099's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 83` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
