# TTS-0101: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 9 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.7 to 3.3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Three new signals on 3 stars stood out from the noise, and every one failed the
flatness check (the light was not flat between dips). Three more signals are NASA detections already (TCEs).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s9` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s9_a07831` real,
`_1b42dd` upside-down, `_9482b7` fake planets).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0100](../TTS-0100/)'s `not_yet_searched.csv` (TIC log g 3.5-4.1, radius 1.7-3.3 Sun, 5,430-6,740 K, T mag 7.3-10.0, contamination ratio < 0.09), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 8.30-8.64° from the pole |
| Not searched yet | 300 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 10 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0096 to TTS-0100 (shared toolkit `tools/transit` unchanged), frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. Recording passes the shared verdicts table to `record.Recorder` directly |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 214 upside-down peaks vetted; 5 upside-down
   signals passed every other gate. The strongest, 13.30 on TIC 260471291 at 1.334 d (per-season search), is above the
   frozen per-season cutoff of 12.0, so this slice raises that cutoff to 13.30. The all-data cutoff stays at the frozen
   14.86 (best upside-down 12.97). Cutoffs are only ever raised by the upside-down run, never lowered.
2. **Above the cutoff:** 31 real search rows, which are 6 separate signals on 6 stars. 3 match a SPOC TCE (TIC 177308777
   at 0.878 d, TIC 140661368 at 1.422 d, TIC 231088021 at 1.716 d). **3 are new, on 3 stars, and none passed every cheap
   gate.**

| New signal | Period | Depth | Score | Checks failed |
|---|---|---|---|---|
| TIC 141485974 | 3.833 d | 285 ppm | 19.7 | flatness (G1_oot), spin period (G1_rot), dip length (G4_dur) |
| TIC 231089770 | 3.392 d | 76 ppm | 52.2 | flatness (G1_oot), spin period (G1_rot), seasons agree (G1_seasons), dip length (G4_dur) |
| TIC 142110487 | 1.602 d | 43 ppm | 14.4 | flatness (G1_oot) only (held, see below) |

TIC 142110487's 1.602 d signal failed only the flatness check. The search scripts record that as `unmeasured` ("held
for re-check") rather than ruled out, because the flatness check is known to be too strict on some stars. It is very
shallow (43 ppm, just above the raised cutoff), and the same star also shows a 2.786 d period: several periods on one
warm star point to pulsation rather than a planet. It is listed in `numbers.json` (`held_for_recheck_g1oot_only`) for
the planned flatness re-check after the DIPLO switch. The two other new signals also match the star's spin (G1_rot),
which is what starspots look like.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 84; TTS-0100
used 83):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 17 (95% range 64-95%) | 4 (8-42%) |

The 3 missed fakes were small (3.1-4.4 Earth radii, 97-283 ppm). Of the 13 found fakes the gates stopped, 8 failed the
flatness check G1_oot first and 5 the size check G3 (the largest fakes on the smallest stars look too big for a
planet). Slices 4-8 kept 8/20, 7/20, 4/20, 11/20 and 7/20; the ranges overlap, so this is not a measurable change.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held until after the DIPLO switch): 8 of the 13
  found fakes the gates stopped failed G1_oot first (8/20 planted, 95% range 22-61%). Across slices 4-9 that is 34 of
  120 planted fakes (95% range 21-37%; TTS-0096 3, TTS-0097 7, TTS-0098 7, TTS-0099 3, TTS-0100 6, this run 8). The
  cost of loosening it was not measured here: 5 upside-down signals already pass every other gate (one of them set this
  slice's cutoff), and the one real signal failing only G1_oot sits at a period typical of pulsation. How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0100's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 84` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
