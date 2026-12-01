# TTS-0111: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 18 (no candidate)

**In plain words:** we searched the next 24 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3.5 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Four signals stood out from the noise, one each on 4 stars. One is a dip NASA already
lists (a SPOC TCE at 224 d on the bright star TIC 142085842). The 3 new ones all fail the cheap checks. Two of them fail
only the "is the light flat between dips" check, so by the project's rule they are held for a re-check once that check
is fixed rather than called ruled out; both look like the star's own brightness changes rather than a planet (below).

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s18` in the shared verdicts table (runs `2026-12-01_subgiants-south-cvz-s18_c06817` real,
`_1f461a` upside-down, `_d06740` fake planets).

## What was searched

| | |
|---|---|
| Sample | 24 stars (`data/sample.csv`): the next 24 nearest the south ecliptic pole from [TTS-0110](../TTS-0110/)'s `not_yet_searched.csv` (TIC radius 1.66-3.49 Sun, T mag 6.2-10.0), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 11.22-11.42° from the pole |
| Not searched yet | 52 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 19 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 24 of 24 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0110 (DIPLO 0.1.0 from `requirements.lock`; only the sample name, source folder and fake-planet seed changed). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~3 min; search 15 min (00:52-01:08 UTC, 4 processes, 20 fakes alongside); gates 14 min (01:08-01:22 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 24 stars, the same code):** 141 upside-down peaks vetted. The strongest
   upside-down signal passing every other gate scored 11.39 (TIC 25081091, 12.89 d), below the frozen cutoffs (12.0 per
   season, 14.86 all data), so the frozen cutoffs stand.
2. **Above the cutoff:** 18 real search rows, which are 4 separate signals on 4 stars.
   - **1 is already known to NASA** (gate G0b_tce): TIC 142085842 at 224.07 d (about 400 ppm). It also fails the
     odd/even, flatness, single-event and dip-consistency checks.
   - **3 are new, on 3 stars, and none passed every cheap check:**

| New signal | Period | Depth | Score | Result |
|---|---|---|---|---|
| TIC 306577778 | 0.6783 d | 21 ppm | 31.5 (all data) | failed only the flatness check (G1_oot 15.3, cutoff 3): **held for re-check** (recorded as unmeasured) |
| TIC 260302880 | 2.0408 d | 79 ppm | 19.3 (all data) | failed only the flatness check (G1_oot 28.7): **held for re-check** (recorded as unmeasured) |
| TIC 358336282 | 2.018 d | 28 ppm | 16.3 (all data) | ruled out: too weak (G1_snr 6.97, cutoff 7), not flat between dips (G1_oot 3.6) and not seen in each season (G1_seasons) |

The two held signals are not candidates. The flatness values (15 and 29, against a cutoff of 3) are far above the
range where the known strictness problem with this check matters, which means the light between "dips" wobbles about
as much as the dips themselves: the usual sign of a star that pulses or has spots. TIC 306577778 (6,700 K, 2.0 Sun
radii) at 0.68 d and 21 ppm looks like the earlier sub-day subgiant signals (TIC 40893005, 299943844, 231071856) that
all failed deeper tests; no deep-test line is queued for it. Since nothing new passed, no deep tests, TRICERATOPS or
literature look-up were needed; NASA's full-frame report was not checked (nothing here is claimed as new).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 93; TTS-0110
used 92):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 19 (95% range 76-99%) | 4 (8-42%) |

The one missed fake (36.8 d, 3.1 Earth radii on TIC 350622878) was not picked up at the right period. Of the 15 found
fakes the gates stopped, 7 failed the flatness check G1_oot first, 6 the size check G3 (giant-sized dips are leads by
design, never a pass) and 2 the second-eclipse check G1_sec. Slices 4-17 kept 8, 7, 4, 11, 7, 4, 3, 9, 7, 8, 5, 9, 8
and 7 of 20.

## Suggested test improvements

None new. This run adds numbers to one weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 7 of the 20 planted fakes
  failed G1_oot first (95% range 18-57%); across slices 4-18 that is 74 of 300 (95% range 20-30%). How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes). Run from a work folder
  holding `sample.csv`: `srch.py K 4` for K = 0-3, `inject_run.py K 2 10 93` for K = 0-1, `triage.py run`, then
  `analyse.py run out --record` and `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`
  (`TT_MODEL` and `NUMBA_NUM_THREADS=1` set).
- `data/`: sample, remaining stars, search and gate output (gzipped JSON lines), fake-planet rows and summary, known-list
  fetch times. `numbers.json`: every number quoted above. `provenance.json`: versions and file hashes.
- Light curves are not stored here; `lccache` downloads them again from MAST.
