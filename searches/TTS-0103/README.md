# TTS-0103: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 11 (no candidate yet; 1 signal waits for deeper tests)

**Update (TTS-0104, 30 Nov 2026 17Z):** the deep tests ruled out TIC 231071856's 0.7536-day signal: LEO-Vetter flags it as a false alarm (its separate dips do not add up like a steady dip), and the hold-out half shows it much weaker. See [TTS-0104](../TTS-0104/).

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate yet.** Eight new signals on 6 stars stood out from the noise. Seven failed a cheap
check. One, on TIC 231071856, passed every cheap check, but it is a very faint (29 parts per million), very short
(0.75-day) rhythm of the kind that turned out to be star pulsation in two earlier slices; its deeper tests are queued.
It is an **Unconfirmed signal**, not a candidate. Four more signals are NASA detections already.

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s11` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s11_2646f9` real,
`_dbcf7a` upside-down, `_9c9421` fake planets).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0102](../TTS-0102/)'s `not_yet_searched.csv` (TIC radius 1.6-3.0 Sun, 5,670-6,780 K, T mag 7.4-9.9, contamination ratio < 0.05), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 9.16-9.51° from the pole |
| Not searched yet | 236 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 12 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0096 to TTS-0102 (shared toolkit `tools/transit` unchanged), frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. Recording passes the shared verdicts table to `record.Recorder` directly. Run on the in-repo toolkit at commit 60cb686, just before Transit Trials switched to DIPLO later that day; to re-run on today's main, point `TT_TOOLS` at a checkout of 60cb686 |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 217 upside-down peaks vetted; the strongest
   upside-down signal passing every other gate scored 12.23 (TIC 453095006, 3.016 d, all-data search), below the frozen
   all-data cutoff of 14.86, so the cutoffs stay at 12.0 (per season) and 14.86 (all data).
2. **Above the cutoff:** 40 real search rows, which are 12 separate signals on 8 stars. 4 match NASA detections (SPOC
   TCEs on TIC 278730120 at 4.015 d and TIC 349647498 at 1.840 d, twice; a known object and TCE on TIC 55525572 at
   83.9 d). **8 are new, on 6 stars.**

| New signal | Period | Depth | Score | Result |
|---|---|---|---|---|
| TIC 55525572 | 76.27 d | 234 ppm | 19.9 | failed flatness (G1_oot), too few dips (G1_single), consistency (G1b); same star as a known 83.9-d object |
| TIC 55525572 | 6.454 d | 100 ppm | 16.0 | failed flatness (G1_oot), consistency (G1b) |
| TIC 453082532 | 4.260 d | 158 ppm | 32.5 | failed flatness (G1_oot), star's spin (G1_rot), duration (G4_dur) |
| TIC 453082532 | 4.251 d | 94 ppm | 15.3 | failed flatness (G1_oot), spin, seasons, duration |
| TIC 453082674 | 2.646 d | 93 ppm | 60.0 | failed flatness (G1_oot), star's spin (G1_rot) |
| TIC 140828751 | 1.218 d | 63 ppm | 18.4 | failed flatness (G1_oot), too few dips (G1_single) |
| TIC 55497549 | 1.568 d | 47 ppm | 17.1 | too weak per dip (G1_snr) |
| **TIC 231071856** | **0.7536 d** | **29 ppm** | **16.8** | **passed every cheap gate; deeper tests queued** |

Each of the six flatness failures also failed at least one other check, so none was held for re-check as "failed
flatness only" (`held_for_recheck_g1oot_only` in `numbers.json` is empty).

**TIC 231071856** (T mag 9.66, 5,574 K, 1.65 times the Sun's size): the dip is 29 ppm deep and repeats every 0.7536
days. The same star also shows a weaker rhythm at 0.7809 d (score 11.9, below the cutoff). Its upside-down light curve
does not show the same period (best upside-down peak 11.2 at 69.3 d), unlike TIC 299943844 in slice 5. A planet this
close would orbit only about two star-radii above the surface. In slices 3 and 5 the same kind of signal (sub-day,
under 40 ppm, passed the cheap checks) failed the hold-out test (the dip did not show in the held-back half of the
data). The deep tests (hold-out half, pixel check, shape/density fit, Gaia flags, NASA's full-frame report, literature)
are queued at the top of the ledger. Until then it is an Unconfirmed signal.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 86; TTS-0102
used 85):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 19 (95% range 76-99%) | 9 (26-66%) |

The 1 missed fake (7.1 Earth radii, 67.8 d, 814 ppm) scored 9.2, below the cutoff. Of the 10 found fakes the gates
stopped, 5 failed the size check G3 first (the largest fakes on the smallest stars look too big for a planet), 4 the
flatness check G1_oot and 1 the second-dip check G1_sec. Slices 4-10 kept 8/20, 7/20, 4/20, 11/20, 7/20, 4/20 and 3/20;
the ranges overlap, so this is not a measurable change.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held until after the DIPLO switch): 4 of the 20
  planted fakes failed G1_oot first (95% range 8-42%). Across slices 4-11 that is 44 of 160 planted fakes (95% range
  21-35%). The cost of loosening it was not measured here: no real signal failed only G1_oot in this slice. How sure:
  **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run (with `TT_TOOLS` at a 60cb686 checkout): `cd` to a work folder holding TTS-0102's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 86` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
