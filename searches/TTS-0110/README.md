# TTS-0110: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 17 (no candidate)

**In plain words:** we searched the next 24 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Five signals stood out from the noise on 2 stars. One is a dip NASA already lists
(a known TESS object of interest / TCE at 12.12 d). The 4 new ones all fail the cheap checks: on one star the signal is
exactly a quarter of the star's strong 4.23 d spin rhythm, and on the other the "dips" come from a few individual
events rather than a steady repeating dip. This slice also had an unusually strong noise signal in the upside-down
data, which raised the bar a real signal must clear for this sample (below).

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s17` in the shared verdicts table (runs `2026-12-01_subgiants-south-cvz-s17_0a8c59` real,
`_1cb65f` upside-down, `_f9bcd6` fake planets).

## What was searched

| | |
|---|---|
| Sample | 24 stars (`data/sample.csv`): the next 24 nearest the south ecliptic pole from [TTS-0109](../TTS-0109/)'s `not_yet_searched.csv` (TIC radius 1.6-3.3 Sun, T mag 7-10), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 11.00-11.22° from the pole |
| Not searched yet | 76 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 18 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 24 of 24 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0109 (DIPLO 0.1.0 from `requirements.lock`; only the sample name, source folder and fake-planet seed changed). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~3 min; search 16 min (23:51-00:07 UTC, 4 processes, 20 fakes alongside); gates 14 min (00:07-00:21 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 24 stars, the same code):** 144 upside-down peaks vetted. One
   upside-down signal passed every other gate with a high score: TIC 260190547 at 0.5287 d (37 ppm, 2.0 h long, about
   1,370 dips), scoring 24.78 on all the data. The real (right-way-up) light curve of that star has nothing near that
   period (its best real peak scores 10.8). Because a signal in flipped data cannot be a planet, the rule raises this
   sample's all-data cutoff from the frozen 14.86 to 24.78; the per-season cutoff stays at the frozen 12.0. The second
   upside-down signal passing other gates scored 10.04 (TIC 279361366, 1.44 d).
2. **Above the cutoff:** 25 real search rows, which are 5 separate signals on 2 stars.
   - **1 is already known to NASA** (gates G0b_known and G0b_tce): TIC 141770592 at 12.124 d (about 670 ppm).
   - **4 are new, on 2 stars, and none passed every cheap check:**

| New signal | Period | Depth | Score | Result |
|---|---|---|---|---|
| TIC 38682841 | 1.0576 d | 53 ppm | 68.2 (per season) | ruled out: exactly a quarter of the star's own 4.2306 d spin rhythm (power 0.65; G1_echo) and light not flat between dips (G1_oot 112, cutoff 3) |
| TIC 141770592 | 1.1022 d | 66 ppm | 36.3 (all data) | ruled out: the dips are not alike (typical dip only 0.21 of the average, G1b_consistency; a few strong events carry the signal) |
| TIC 141770592 | 0.9327 d | 52 ppm | 31.5 (all data) | ruled out: G1b_consistency 0.39 and G1_oot 4.8 |
| TIC 141770592 | 0.7132 d | 39 ppm | 18.2 (per season) | ruled out: G1b_consistency 0.33 and G1_oot 3.3 |

TIC 141770592 (6,200 K, 3.0 Sun radii) is the star with the known 12.12 d signal; its three short "signals" are most
likely the search picking up those known dips and other single events at the wrong period, which is exactly what the
consistency check catches. No signal was held for re-check (none failed only the flatness check). Since nothing new
passed, no deep tests, TRICERATOPS or literature look-up were needed; NASA's full-frame report was not checked
(nothing here is claimed as new).

Two long-period real rows scored between the frozen all-data cutoff (14.86) and this sample's raised one (24.78), so
the raised cutoff set them aside: TIC 294273900 at 280 d (score 18.9, a 10% deep dip seen twice, which also fails the
odd/even, second-dip, flatness and size checks: an eclipsing binary star, not a planet) and TIC 279361255 at 375 d
(score 15.9, also fails flatness, single-event and season checks). Neither would have passed at the frozen cutoff
either.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 92; TTS-0109
used 91):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 16 (95% range 58-92%) | 7 (18-57%) |

Of the 4 missed fakes, 2 were not picked up at the right period at all (16.9 d and 61.9 d), 1 was found at the right
period with score 6.2, and 1 (57.1 d, 6.6 Earth radii on TIC 381924953) scored 21.0: above the frozen cutoff but below
this sample's raised one. That one also failed the flatness check, so the raised cutoff did not change the "passed"
count. Of the 9 found fakes the gates stopped, 5 failed the size check G3 first (giant-sized dips are leads by design,
never a pass) and 4 the flatness check G1_oot. Slices 4-16 kept 8, 7, 4, 11, 7, 4, 3, 9, 7, 8, 5, 9 and 8 of 20.

## Suggested test improvements

None new. This run adds numbers to one weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 4 of the 20 planted fakes
  failed G1_oot first (95% range 8-42%); across slices 4-17 that is 67 of 280 (95% range 19-29%). How sure: **likely**.

Noted but not a suggestion: the upside-down signal on TIC 260190547 (0.5287 d, 37 ppm) passed every cheap gate. That is
the null run doing its job (it raised this sample's cutoff); it is one star, so no change is proposed. It cost one
planted fake its "found" status but no "passed" fake.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes). Run from a work folder
  holding `sample.csv`: `srch.py K 4` for K = 0-3, `inject_run.py K 2 10 92` for K = 0-1, `triage.py run`, then
  `analyse.py run out --record` and `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`
  (`TT_MODEL` and `NUMBA_NUM_THREADS=1` set).
- `data/`: sample, remaining stars, search and gate output (gzipped JSON lines), fake-planet rows and summary, known-list
  fetch times. `numbers.json`: every number quoted above. `provenance.json`: versions and file hashes.
- Light curves are not stored here; `lccache` downloads them again from MAST.
