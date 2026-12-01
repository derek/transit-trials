# TTS-0108: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 15 (no candidate)

**In plain words:** we searched the next 24 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Nine signals stood out from the noise on 7 stars. Four are already NASA detections
(SPOC TCEs). The 5 new ones, on 3 stars, all come from the stars themselves: one is a single, uneven 245-day dip, and the
other four are steady rhythms of the star's own light (starspots or pulsation), which fail the flatness check by 29 to
74 times its limit. Three of them fail only that check, so by the standing rule they are held as "not measured" rather
than ruled out, but nothing about them looks like a planet (below).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s15` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s15_4c1dc9` real,
`_19e6ab` upside-down, `_4db1f8` fake planets).

## What was searched

| | |
|---|---|
| Sample | 24 stars (`data/sample.csv`): the next 24 nearest the south ecliptic pole from [TTS-0107](../TTS-0107/)'s `not_yet_searched.csv` (TIC radius 1.63-2.84 Sun, 5,580-6,690 K, T mag 8.1-10.0), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 10.52-10.75° from the pole |
| Not searched yet | 124 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 16 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 24 of 24 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0107 (DIPLO 0.1.0 from `requirements.lock`; only the sample name, source folder and fake-planet seed changed). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 21 min (21:52-22:09 UTC with picking, 4 processes, 20 fakes alongside); gates 16 min (22:09-22:25 UTC); whole run ~55 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 24 stars, the same code):** 158 upside-down peaks vetted. The strongest
   upside-down signal passing every other gate scored 9.86 (TIC 350709221, 2.61 d), below the frozen cutoffs, so this
   slice keeps the frozen `periodic_gates_v7` cutoffs: 12.0 per season, 14.86 all data.
2. **Above the cutoff:** 43 real search rows, which are 9 separate signals on 7 stars.
   - **4 are NASA detections** (SPOC TCEs, gate G0b): TIC 300932883 (2.156 d), 349191740 (1.765 d), 260636730
     (139.0 d) and 142109185 (0.747 d). Nothing new to say about them here.
   - **5 are new, on 3 stars, and none passed every cheap check:**

| New signal | Period | Depth | Score | Result |
|---|---|---|---|---|
| TIC 33864178 | 245.3 d | 374 ppm | 15.3 | ruled out: odd and even dips differ (G1_oe 7.7, cutoff 3), only 2 dips (G2_ntr), one dip carries the signal (G1_single), not seen in each season (G1_seasons), light not flat (G1_oot 5.9) |
| TIC 349645631 | 0.6765 d | 161 ppm | 66.6 | held (fails only flatness, G1_oot 223, cutoff 3). The star has a second rhythm at 1.1297 d and 9 more peaks that are mixes of the two: a pulsating or spotted star, not a transit |
| TIC 349645631 | 1.1297 d | 183 ppm | 28.6 (per season) | held (fails only flatness, G1_oot 169): the same star's second rhythm |
| TIC 350744293 | 1.7695 d | 33 ppm | 49.2 | held (fails only flatness, G1_oot 86). The star's own spin period, measured from its light curve, is 1.774 d, within 0.3% of this; the spin check (G1_rot) did not catch it because the spin signal is weak (power 0.013, the check needs 0.05): starspots |
| TIC 350744293 | 1.7747 d | 16 ppm | 17.0 (per season) | ruled out: the same starspot rhythm (G1_oot 96, G1_seasons 1.0) |

The three held signals are recorded as `unmeasured` ("held for re-check: failed only the flatness gate"), as the guide
requires while the flatness fix is pending. Their flatness values (86-223) are far above any likely corrected cutoff
and each matches a rhythm of the star itself, so they are not queued for deep tests. Since nothing passed, no deep
tests, TRICERATOPS or literature look-up were needed; NASA's full-frame report was not checked (nothing here is
claimed as new).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 90; TTS-0107
used 89):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 18 (95% range 70-97%) | 9 (26-66%) |

One missed fake (32.3 d, 3.1 Earth radii, 168 ppm on TIC 350763936) left no peak at the planted period; one (75.4 d,
3.0 Earth radii, 173 ppm on TIC 25155984) scored 8.2, below the all-data cutoff 14.86. Of the 9 found fakes the gates
stopped, 4 failed the size check G3 first (all 8-12 Earth radii: giant-sized dips are leads by design, never a pass),
3 the second-dip check G1_sec and 2 the flatness check G1_oot. Slices 4-14 kept 8, 7, 4, 11, 7, 4, 3, 9, 7, 8 and 5 of 20.

## Suggested test improvements

None new. This run adds numbers to two weaknesses already in the ledger findings:
- **Spin check misses weak spin signals** (G1_rot; already listed from TTS-0085, TIC 389922871): here TIC 350744293's
  1.7695 d signal is within 0.3% of the star's measured 1.774 d spin, but the spin power (0.013) is below the 0.05 the
  check needs, so it passed G1_rot. It was still stopped by the flatness check, so it cost nothing this time; the
  upside-down count for a looser power limit was not measured. How sure: **hunch** (one star in this run, two in all).
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 2 of the 20 planted
  fakes failed G1_oot first (95% range 3-30%); across slices 4-15 that is 59 of 240 (95% range 19-30%). How sure:
  **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages (DIPLO 0.1.0), input hashes

To re-run with DIPLO installed: `cd` to a work folder holding TTS-0107's `not_yet_searched.csv`, `python3 pick2.py 24`,
then `python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`, `inject_run.py K 2 10 90` for
K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
