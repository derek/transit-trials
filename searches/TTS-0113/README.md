# TTS-0113: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 20, the last (no candidate)

**In plain words:** we searched the last 28 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) on this series' list near the south ecliptic pole,
where TESS watches most of the year. **No candidate.** Fifteen signals on 8 stars stood out from the noise. Seven of them,
on 5 stars, are dips NASA already lists (SPOC TCEs). The 8 new ones, on 5 stars, all fail at least one cheap check.
Two of them (TIC 32150270 at 0.536 and 0.555 days) fail only the flatness check, so under the project's rules they are
held as *unmeasured* rather than ruled out; they sit either side of NASA's own 0.547-day detection on the same star and
very likely are the same rhythm (see below). This slice finishes the subgiant list.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s20` in the shared verdicts table (runs `2026-12-01_subgiants-south-cvz-s20_48fafd` real,
`_dec85a` upside-down, `_ca93ba` fake planets).

## What was searched

| | |
|---|---|
| Sample | 28 stars (`data/sample.csv`): all the remaining stars of [TTS-0112](../TTS-0112/)'s `not_yet_searched.csv` (TIC radius 1.64-3.02 Sun, T mag 7.9-10.0), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 11.75-12.00° from the pole |
| Not searched yet | None: this was the last slice of the subgiant list |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 28 of 28 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0112 (DIPLO 0.1.0 from `requirements.lock`; only the sample name, source folder and fake-planet seed changed). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`; the same copies as TTS-0112, no newer ones in the shared cache); period ratios n/m up to 10 |
| Run time | install ~2 min; pick 2 min; search 17 min (02:51-03:07 UTC, 4 processes, 20 fakes alongside); gates 17 min (03:08-03:24 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 28 stars, the same code):** 208 upside-down peaks vetted. No
   upside-down signal passed every other gate, so the frozen cutoffs (12.0 per season, 14.86 all data) stand.
2. **Above the cutoff:** 69 real search rows, which are 15 separate signals on 8 stars.
   - **7 are already known to NASA** (gate G0b_tce), on 5 stars: TIC 358460464 at 0.6045 d, TIC 32150270 at 0.7236 d
     and 0.5469 d, TIC 261104864 at 1.780 d (two rows), TIC 350623126 at 1.642 d, TIC 140898704 at 4.464 d.
   - **8 are new, on 5 stars; none passed every cheap check:**

| New signal | Period | Depth | Score | Failed checks |
|---|---|---|---|---|
| TIC 32150270 | 0.5554 d | 68 ppm | 45.5 (all data) | flatness only (G1_oot 58.6, cutoff 3): **held as unmeasured** |
| TIC 32150270 | 0.5363 d | 70 ppm | 45.4 (all data) | flatness only (G1_oot 64.2): **held as unmeasured** |
| TIC 358460464 | 1.6623 d | 80 ppm | 31.0 (all data) | flatness and starspot echo (G1_echo); NASA lists 0.6045 d on this star |
| TIC 358460464 | 2.8713 d | 83 ppm | 21.7 (all data) | flatness and starspot echo |
| TIC 358460464 | 1.9645 d | 94 ppm | 19.1 (per season) | flatness, starspot echo, not seen in every season, dip length |
| TIC 278685053 | 2.6025 d | 514 ppm | 19.0 (per season) | odd/even dips differ (G1_oe), flatness, star's spin period (G1_rot), dip length |
| TIC 260710175 | 396.6 d | 89 ppm | 16.0 (all data) | odd/even not measurable (too few dips), flatness, one event dominates, not seen in every season |
| TIC 350030187 | 1.8588 d | 54 ppm | 13.5 (per season) | flatness (116), dip length |

**About TIC 32150270** (6,800 K, 2.6 Sun radii, T 9.85; not a TOI or CTOI): NASA's pipeline already lists two
detections on this star, at 0.5469 d and 0.7236 d. Our two new periods, 0.5363 d and 0.5554 d, sit almost exactly
either side of NASA's 0.5469 d one (the frequency gaps are 0.036 and 0.028 cycles per day). That pattern, a main
rhythm with weaker copies close on each side, is what a star's own pulsation with a slowly changing strength usually
looks like, and stars this hot (6,800 K) often pulsate with periods of a few tenths of a day to a few days. The light
between dips is also far from flat (58.6 and 64.2 against a cutoff of 3). The project's rules hold a signal that fails
only the flatness check as *unmeasured*, not ruled out, because that check is known to be too strict on long dips (see
below). Not queued for deep tests: earlier sub-day subgiant signals of this kind (TIC 40893005, 299943844, 231071856)
all failed LEO-Vetter's false-alarm check once deep-tested. No deep tests, TRICERATOPS or literature look-up were
run, since nothing passed; NASA's full-frame report was not checked (nothing here is claimed as new).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 95; TTS-0112
used 94):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 19 (95% range 76-99%) | 6 (15-52%) |

The one missed fake, a 39.2 d, 3.1 Earth-radius planet on TIC 140608230, was not picked up at the right period. Of the
13 found fakes the gates stopped, 10 failed the flatness check G1_oot first and 3 the size check G3 (giant-sized dips
are leads by design, never a pass). Slices 4-19 kept 8, 7, 4, 11, 7, 4, 3, 9, 7, 8, 5, 9, 8, 7, 4 and 7 of 20.

## Suggested test improvements

None new. This run adds numbers to one weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 10 of the 20 planted
  fakes failed G1_oot first (95% range 30-70%), the most of any slice; across slices 4-20 that is 88 of 340 (95% range
  22-31%). How sure: **likely**. Cost side not measured here: no upside-down signal passed the other gates in this
  slice, so loosening G1_oot would have let none through on this run's null.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes). Run from a work folder
  holding `sample.csv`: `srch.py K 4` for K = 0-3, `inject_run.py K 2 10 95` for K = 0-1, `triage.py run`, then
  `analyse.py run out --record` and `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`
  (`TT_MODEL` and `NUMBA_NUM_THREADS=1` set).
- `data/`: sample, search and gate output (gzipped JSON lines), fake-planet rows and summary, known-list fetch times.
  `numbers.json`: every number quoted above. `provenance.json`: versions and file hashes.
- Light curves are not stored here; `lccache` downloads them again from MAST.
