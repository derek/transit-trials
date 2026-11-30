# TTS-0109: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 16 (no candidate)

**In plain words:** we searched the next 24 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Seven signals stood out from the noise on 4 stars. Two are already NASA detections
(SPOC TCEs). The 5 new ones, on 2 stars, all come from the stars' own rhythms: every one sits at a whole-number multiple
of a fast rhythm measured in the same star's light (0.169 d on one star, 0.251 d on the other), and all fail the
flatness check. One of them fails only that check, so by the standing rule it is held as "not measured" rather than
ruled out, but it is exactly 3 times its star's rhythm (below).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s16` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s16_03b952` real,
`_41c9aa` upside-down, `_eff1de` fake planets).

## What was searched

| | |
|---|---|
| Sample | 24 stars (`data/sample.csv`): the next 24 nearest the south ecliptic pole from [TTS-0108](../TTS-0108/)'s `not_yet_searched.csv` (TIC radius 1.62-3.34 Sun, 5,330-6,770 K, T mag 7.4-10.0), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 10.75-10.99° from the pole |
| Not searched yet | 100 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 17 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 24 of 24 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0108 (DIPLO 0.1.0 from `requirements.lock`; only the sample name, source folder and fake-planet seed changed). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~3 min; search 14 min (22:56-23:10 UTC, 4 processes, 20 fakes alongside); gates 13 min (23:11-23:24 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 24 stars, the same code):** 153 upside-down peaks vetted. The strongest
   upside-down signal passing every other gate scored 9.65 (TIC 220428894, 2.81 d), below the frozen cutoffs, so this
   slice keeps the frozen `periodic_gates_v7` cutoffs: 12.0 per season, 14.86 all data.
2. **Above the cutoff:** 18 real search rows, which are 7 separate signals on 4 stars.
   - **2 are NASA detections** (SPOC TCEs, gate G0b): TIC 260078030 (0.849 d) and 279361391 (1.114 d). Nothing new to
     say about them here.
   - **5 are new, on 2 stars, and none passed every cheap check:**

| New signal | Period | Depth | Score | Result |
|---|---|---|---|---|
| TIC 300938300 | 0.5071 d | 119 ppm | 39.0 (per season) | ruled out: light not flat between dips (G1_oot 316, cutoff 3) and an echo of the star's own 0.169 d rhythm (3 times it, G1_echo) |
| TIC 300938300 | 2.1976 d | 115 ppm | 28.0 | ruled out: G1_oot 71 and 13 times the same 0.169 d rhythm (G1_echo) |
| TIC 300938300 | 1.8595 d | 118 ppm | 26.9 | ruled out: G1_oot 83 and 11 times the same rhythm (G1_echo) |
| TIC 25132222 | 0.7520 d | 24 ppm | 17.1 | held (fails only flatness, G1_oot 9.9, cutoff 3). The star's light has a 0.2507 d rhythm and 0.7520 d is exactly 3 times it (3.000); the echo check did not fire because that rhythm is weak (power 0.006, the check needs 0.05) |
| TIC 25132222 | 0.5013 d | 24 ppm | 13.8 (per season) | ruled out: a second dip at half phase (G1_sec 7.5) and G1_oot 18.8; it is 2 times the same 0.2507 d rhythm |

TIC 300938300 (5,580 K, 2.3 Sun radii) has a strong 0.169 d rhythm in its light (power 0.11): a star this size cannot
spin that fast, so it is most likely pulsation, or light from a neighbouring star in the same pixels. The held signal on
TIC 25132222 is recorded as `unmeasured` ("held for re-check: failed only the flatness gate"), as the guide requires
while the flatness fix is pending. Because it sits at exactly 3 times a rhythm of the star itself, it is not queued for
deep tests. Since nothing passed, no deep tests, TRICERATOPS or literature look-up were needed; NASA's full-frame report
was not checked (nothing here is claimed as new).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 91; TTS-0108
used 90):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 19 (95% range 76-99%) | 8 (22-61%) |

The one missed fake (17.3 d, 5.3 Earth radii, 216 ppm on TIC 279317632) was found at the right period but scored 12.6,
below the all-data cutoff 14.86. Of the 11 found fakes the gates stopped, 5 failed the size check G3 first (giant-sized
dips are leads by design, never a pass), 4 the flatness check G1_oot and 2 the second-dip check G1_sec. Slices 4-15 kept
8, 7, 4, 11, 7, 4, 3, 9, 7, 8, 5 and 9 of 20.

## Suggested test improvements

None new. This run adds numbers to two weaknesses already in the ledger findings:
- **Spin/echo check misses weak rhythms** (G1_rot / G1_echo; already listed from TTS-0085 and TTS-0108): TIC 25132222's
  0.7520 d signal is exactly 3 times a 0.2507 d rhythm measured in the same light curve, but the rhythm's power (0.006)
  is below the 0.05 the checks need, so it passed them. The flatness check still stopped it, so it cost nothing this
  time; the upside-down count for a looser power limit was not measured. How sure: **hunch** (one star in this run,
  three in all).
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 4 of the 20 planted fakes
  failed G1_oot first (95% range 8-42%); across slices 4-16 that is 63 of 260 (95% range 19-30%). How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages (DIPLO 0.1.0), input hashes

To re-run with DIPLO installed: `cd` to a work folder holding TTS-0108's `not_yet_searched.csv`, `python3 pick2.py 24`,
then `python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`, `inject_run.py K 2 10 91` for
K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
