# TTS-0107: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 14 (no candidate)

**In plain words:** we searched the next 24 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Four signals on 2 stars stood out from the noise, and all four come from the star
itself: their periods match the star's own spin (starspots rotating in and out of view), and they fail the flatness
check by a wide margin. None is a NASA detection, and none is held for a re-check.

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s14` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s14_337e89` real,
`_d255d4` upside-down, `_db51fc` fake planets).

## What was searched

| | |
|---|---|
| Sample | 24 stars (`data/sample.csv`): the next 24 nearest the south ecliptic pole from [TTS-0106](../TTS-0106/)'s `not_yet_searched.csv` (TIC radius 1.6-3.1 Sun, 5,430-6,720 K, T mag 8.4-10.0, contamination ratio < 0.05), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 10.27-10.50° from the pole. 24 rather than 32 so the run fits its hour (TTS-0106 ran ~70 minutes) |
| Not searched yet | 148 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 15 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 24 of 24 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0106 (DIPLO 0.1.0 from `requirements.lock`; only the sample name, source folder and fake-planet seed changed, plus a resume switch in `triage.py`, below). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 13 min (20:52-21:05 UTC, 4 processes, 20 fakes alongside); gates ~17 min (21:05-21:22 UTC); whole run ~50 min |

The gate step was cut off by a 10-minute command time limit after the upside-down half had finished and been written
out in full (24 stars, 161 peaks). `scripts/triage.py` now marks each finished half with a `.done` file and, with
`SKIP_DONE=1`, skips a finished half on a re-run; the real half was then vetted from scratch. Same code, same gates,
same inputs for both halves.

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 24 stars, the same code):** 161 upside-down peaks vetted. The strongest
   upside-down signal passing every other gate scored 11.32 (TIC 350477830, 9.56 d), below the frozen cutoffs, so this
   slice keeps the frozen `periodic_gates_v7` cutoffs: 12.0 per season, 14.86 all data.
2. **Above the cutoff:** 26 real search rows, which are 4 separate signals on 2 stars. None matches a TOI, CTOI, SPOC
   TCE, T16 entry or known planet. **All 4 are ruled out by the cheap checks**, and each fails more than one:

| New signal | Period | Depth | Score | Result |
|---|---|---|---|---|
| TIC 382199441 | 0.8753 d | 154 ppm | 41.0 | odd and even dips differ (G1_oe 4.0, cutoff 3), light not flat between dips (G1_oot 196, cutoff 3), and the star spins every 1.750 d, exactly twice this period (G1_rot): starspots, or possibly a binary star |
| TIC 141754313 | 1.5307 d | 48 ppm | 28.9 | light not flat between dips (G1_oot 127) and the star spins every 1.533 d, the same period (G1_rot): starspots |
| TIC 141754313 | 1.5357 d | 50 ppm | 16.2 (per season) | the same starspot rhythm found again (G1_oot 84, G1_rot) |
| TIC 141754313 | 1.5338 d | 99 ppm | 15.6 | the same starspot rhythm found again (G1_oot 111, G1_rot) |

Since nothing passed, no deep tests, TRICERATOPS or literature look-up were needed; NASA's full-frame report was not
checked (nothing here is claimed as new).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 89; TTS-0106
used 88):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 18 (95% range 70-97%) | 5 (11-47%) |

One missed fake (5.1 d, 3.2 Earth radii, 86 ppm on TIC 350584814) left no peak at the planted period; one (63.1 d,
3.0 Earth radii) scored 12.3, below the all-data cutoff 14.86. Of the 13 found fakes the gates stopped, 6 failed the
size check G3 first (all 8-11 Earth radii: giant-sized dips are leads by design, never a pass), 6 the flatness check
G1_oot and 1 the second-dip check G1_sec. Slices 4-13 kept 8, 7, 4, 11, 7, 4, 3, 9, 7 and 8 of 20.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 6 of the 20 planted fakes
  failed G1_oot first (95% range 15-52%); across slices 4-14 that is 57 of 220 (95% range 21-32%). The cost of
  loosening it here: no real signal failed only G1_oot this time (the 4 real signals also fail the spin check, with
  G1_oot values of 84-196, far above any likely new cutoff), and the upside-down count for the same change was not
  measured. How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages (DIPLO 0.1.0), input hashes

To re-run with DIPLO installed: `cd` to a work folder holding TTS-0106's `not_yet_searched.csv`, `python3 pick2.py 24`,
then `python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`, `inject_run.py K 2 10 89` for
K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
