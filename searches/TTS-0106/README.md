# TTS-0106: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 13 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Six new signals on 6 stars stood out from the noise. Five failed a cheap check. One
(TIC 55525364, 0.977 d, 41 ppm) failed only the flatness check, which is known to be too strict, so it is held for a
re-check, not ruled out. It looks like the earlier tiny sub-day subgiant signals that all failed the deeper tests. Three more signals match NASA detections.
This is the second slice of this hunt run on the DIPLO toolkit.

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s13` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s13_3c99af` real,
`_627a74` upside-down, `_493aca` fake planets).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0105](../TTS-0105/)'s `not_yet_searched.csv` (TIC radius 1.6-3.0 Sun, 5,670-6,780 K, T mag 7.4-9.9, contamination ratio < 0.05), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 9.94-10.25° from the pole |
| Not searched yet | 172 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 14 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0105 (DIPLO 0.1.0 from `requirements.lock`; only the sample name, source folder and fake-planet seed changed). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~1 min; search 38.7 min (18:52-19:31 UTC, 4 processes, 20 fakes alongside); gates 17 min (19:31-19:48 UTC); whole run ~70 min, over the 55-minute box (no later run was waiting: the next hourly run skips while this one holds the lock) |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 209 upside-down peaks vetted. The strongest
   upside-down signal passing every other gate scored 15.42 (TIC 349153627, 2.849 d, all-data search), above the frozen
   all-data cutoff 14.86, so for this slice the all-data cutoff is **raised to 15.42** (never lowered). The per-season
   cutoff stays 12.0.
2. **Above the cutoff:** 32 real search rows, which are 9 separate signals on 8 stars. 3 match NASA detections (SPOC TCEs
   on TIC 349153627 at 1.805 d and TIC 25195623 at 1.948 d, the latter twice; score 126, a strong known signal). **6 are new, on 6 stars**:

| New signal | Period | Depth | Score | Result |
|---|---|---|---|---|
| TIC 350480893 | 400.1 d | 165 ppm | 35.4 | only one or two dips in the data: failed flatness (G1_oot), too few dips (G1_single), crossings (G2_ntr); odd/even not measurable |
| TIC 271725271 | 379.9 d | 778 ppm | 16.1 | same pattern (one-off dip), also failed seasons and size (G3) |
| TIC 29778225 | 318.3 d | 3,975 ppm | 17.8 | one-off deep dip with a second dip of its own (G1_sec), too big for a planet (G3) |
| TIC 140529555 | 1.398 d | 50 ppm | 18.1 | failed flatness (G1_oot) and seasons (G1_seasons: the dip is not there in every season) |
| TIC 279054854 | 0.663 d | 27 ppm | 16.0 | too weak in each part of the data (G1_snr) |
| **TIC 55525364** | **0.9767 d** | **41 ppm** | **22.4** | **failed only flatness (G1_oot): held for re-check** |

TIC 55525364 is not on the TOI, CTOI or SPOC TCE lists. NASA's full-frame (TESS-SPOC FFI) report was not checked
(the look-up timed out), so whether NASA saw it is *unmeasured*. It is a tiny (41 ppm), sub-day signal on a big star, like TIC 40893005,
299943844 and 231071856, which all later failed LEO-Vetter's false-alarm check. It goes back in the ledger queue for the
same deep tests (searches/TTS-0104/scripts). **Update 2026-12-01: ruled out in [TTS-0115](../TTS-0115/)** (LEO-Vetter false alarm; the pixel test puts the dimming on a faint neighbour).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 88; TTS-0105
used 87):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 17 (95% range 64-95%) | 8 (22-61%) |

Two missed fakes (on TIC 29778225, 32.5 d and 70.5 d) left no peak at the planted period; one (34.1 d, 4.4 Earth radii)
scored 14.1, below both this slice's 15.42 and the frozen 14.86. Of the 9 found fakes the gates stopped, 4 failed the
flatness check G1_oot first, 2 the second-dip check G1_sec, 2 the size check G3 and 1 the spin-echo check G1_echo.
Slices 4-12 kept 8, 7, 4, 11, 7, 4, 3, 9 and 7 of 20.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 4 of the 20 planted fakes
  failed G1_oot first (95% range 8-42%); across slices 4-13 that is 51 of 200 (95% range 20-32%). The cost of loosening
  it here: 1 real new signal failed only G1_oot (TIC 55525364; whether it is real is not measured yet), and the upside-down count for the same change was not measured. How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages (DIPLO 0.1.0), input hashes

To re-run with DIPLO installed: `cd` to a work folder holding TTS-0105's `not_yet_searched.csv`, `python3 pick2.py 32`,
then `python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`, `inject_run.py K 2 10 88` for
K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
