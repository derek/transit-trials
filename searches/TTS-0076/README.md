# TTS-0076: long-lasting transits around bright subgiant stars, southern continuous-viewing zone (clean negative)

**In plain words:** we searched 64 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about twice its size) that TESS watches most of the year, near the south
ecliptic pole. A planet crossing a big star takes longer, from about 6 hours to more than a day, so these transits are long and
shallow. **No new planet candidate.** 13 new signals stood out from the noise and every one failed a cheap
check: most are tiny ripples (13-124 parts per million) on stars whose light wobbles anyway, and three fail the
odd/even check. None of these stars had been searched for repeating dips before.

Run 29 November 2026 by Claude (model `claude-opus-5-5`) for Derek (one of two extra hunts he asked for). Verdict
rows: sample `subgiants-south-cvz-s1` in the shared verdicts table (real, upside-down and planted-fake runs).

## What was searched

| | |
|---|---|
| Sample | 64 stars (`data/sample.csv`): TIC stars with surface gravity log g 3.5-4.1, radius 1.6-3.5 Sun, 5,000-6,800 K, T mag < 10 (median 9.4), within 12° of the south ecliptic pole (`scripts/sample_q.py`: 766 stars), contamination ratio < 0.1, not already in the verdicts table as searched for repeating dips (25 were, by circumbinary, exocomet and doubly-eclipsing runs), closest to the pole first (`scripts/pick.py`). The 64 lie within 3.5° of the pole. Median radius 2.0 Sun, median 1.2 Sun masses, 80-445 parsecs |
| Not searched yet | 588 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 2 |
| Earlier searches of these stars | None for repeating dips. Earlier planet hunts all required log g ≥ 4.1 (dwarfs), so subgiants were left out |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 64 of 64 searched, 0 unmeasured |
| Method | Shared toolkit `tools/transit`, unchanged, at main `15cc487` (later main commits on 29 Nov added the DIPLO command line and progress bar; this run did not use them): periods 0.5-400 days on the all-data score (0.5-100 days per season). The trial box lengths scale with each star's density, so on these stars they reach the long durations this search is about (typical transit at 10 days 5-10 hours, longer at longer periods). Cheap gates `calibration/periodic_gates_v6.yaml` (frozen, unchanged). Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-29T05:59:14Z, CTOI 2026-11-29T05:59:16Z, NASA confirmed planets 2026-11-28T21:26:36Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 64 stars, the same code):** 431 upside-down peaks vetted; no
   upside-down signal passed every gate except the search score, so **the frozen cutoffs (12.0 per season / 14.86
   all data) stand.**
2. **Above the cutoff:** 65 real search rows, which are 18 separate signals on 11 stars. 5 match a SPOC TCE or a
   known object (4 stars), **13 are new (on 8 stars), and 0 passed the cheap gates.**

| New signals | Count | First check failed |
|---|---|---|
| Shorter than 5 days | 11 | light wavy between dips (G1_oot) 10, odd/even dips differ 1 |
| Longer than 100 days | 2 | odd/even dips differ (G1_oe) 2: at 388 and 395 days, about one year, the yearly instrument pattern seen in TTS-0061 |

- **The short ones are the stars' own flicker.** Ten of the eleven are 13-124 ppm deep, on stars whose light
  between the "dips" is far from flat (reduced chi-square 2-42). Most also fail a second test: dips too long for
  their period (G4_dur), a period at the star's spin period (TIC 425085686 at 3.92 d, TIC 41173156 at 2.06 d,
  TIC 149664423 at 2.99 d), or an echo of the star's own fast brightness pattern (G1_echo; TIC 41464376, whose strong 0.508-day signal
  is already a NASA TCE).
- **Two fail only the flatness check.** TIC 31270674 at 2.309 d (50 ppm) is exactly a quarter of the star's
  9.23-day spin period, a starspot pattern; TIC 425085686 at 0.586 d (16 ppm) sits on a star with a 3.92-day spot
  cycle and two more spin-related signals. Neither is a lead.
- **TIC 391744616 at 3.458 d** (415 ppm, 10 h) has odd and even dips of different depth and its period equals the
  star's 3.46-day brightness wave: most likely a close pair of stars (twice the period) or spots, not a planet.

## How sensitive the search is (fake planets, `data/injections.json`)

40 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days, transits 3.6-14 hours) planted into these stars' own light curves and run through the same search and
gates:

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 40 | 33 (95% range 68-91%) | 13 (20-48%) |
| 3-6 Earth radii | 17 | 11 | 8 |
| 6-12 Earth radii | 23 | 22 | 5 |

The search finds most of these long transits; **the gates lose them.** Of the 20 found fakes the gates stopped,
14 failed the flatness check G1_oot and 4 the size check G3 (the biggest fakes, 9.4-10.7 Earth radii, came out
larger than G3 allows; a dip that fails only G3 would be a lead, not a pass). G1_oot is already known to
reject strong signals in long light curves (ledger findings, "Thread work"); this sample adds that it rejects
strong long-duration transits on subgiants too (logged in the ledger findings). Planets smaller than 3 Earth radii
were not planted: on a 2-Sun-radius star they make dips under ~200 ppm.

## Files

- `scripts/`: `sample_q.py`, `pick.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates),
  `analyse.py` (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding `sample.csv`, `TT_TOOLS=<repo>/tools NUMBA_NUM_THREADS=1 python3 srch.py K 8`
for K = 0..7, then `triage.py run`, `analyse.py run out`, `inject_run.py K 2 20 76` for K = 0, 1 and
`record_inject.py run out/injections.json`.
