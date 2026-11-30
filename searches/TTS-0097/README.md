# TTS-0097: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 5 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.7 to 3.3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Six new signals stood out from the noise. Five failed the cheap checks. The sixth, a
tiny 13 ppm, 0.653-day signal on TIC 299943844, passed every cheap check, but the same star's light curve turned
upside down shows the same 0.653-day period even more strongly (21.7 against 16.3). A real transit only makes a star
fainter, so it should vanish when the data are flipped; a signal that is there either way up is a smooth wave in the
star's light (most likely gentle pulsation, common in stars near 6,300 K), not a dip. It is written down as "passed
the cheap checks, deep tests pending" and queued for the deep tests, which did not fit in this run's time box. Six more
signals are NASA detections already (TCEs).

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s5` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s5_64779d` real,
`_f64d50` upside-down, plus the injected run).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0096](../TTS-0096/)'s `not_yet_searched.csv` (TIC log g 3.5-4.1, radius 1.7-3.3 Sun, 5,540-6,790 K, T mag 6.2-10.0, contamination ratio < 0.07), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 6.65-7.09° from the pole |
| Not searched yet | 428 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 6 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0096 (shared toolkit `tools/transit` unchanged), frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. Recording passes the shared verdicts table to `record.Recorder` directly (`record._vd()` on main still imports the removed `transit.data.SHARED`) |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 236 upside-down peaks vetted; 7 upside-down
   signals passed every other gate, the strongest 11.13 (TIC 300088321, 6.80 d). None beat the frozen cutoffs, so this
   slice uses the frozen 12.0 (per-season) and 14.86 (all-data).
2. **Above the cutoff:** 48 real search rows, which are 12 separate signals on 9 stars. 6 match a SPOC TCE (3 stars:
   TIC 30191789, 141870831, 167808687), **6 are new, and 1 passed every cheap gate.**

| New signal | Period | Depth | Result |
|---|---|---|---|
| TIC 141979696 | 280.9 d | 261 ppm | failed the flatness check (G1_oot) first |
| TIC 294874375 | 1.875 d | 67 ppm | failed G1_oot first |
| TIC 350823117 | 1.718 d | 66 ppm | failed G1_oot first |
| TIC 141215141 | 0.974 d | 27 ppm | second dip (G1_sec) |
| TIC 29989691 | 0.866 d | 42 ppm | too weak per dip (G1_snr) |
| TIC 299943844 | 0.6527 d | 13 ppm | **passed every cheap gate** (score 16.3 vs cutoff 14.86); the upside-down copy shows the same period at 21.7 |

**About TIC 299943844** (T mag 8.1, 6,270 K, 1.8 Sun radii, 116 pc; from `data/sample.csv` and `data/triage.jsonl.gz`):
the 0.6527-day signal is 13 ppm deep (about 1/77,000 of the star's light), lasts 3.6 hours by the box fit and has S/N
7.8. Turned upside down, the same light curve gives the same 0.6527-day period at 21.7 in the all-data search and 13.0
per season; there it fails only the flatness check, which is why it did not raise this slice's cutoff. A dip that is
stronger upside down than right way up is the signature of a symmetric wave, the same pattern as TIC 55293484 in
TTS-0096 and TIC 40893005 in TTS-0092. It is not a candidate. The guide still asks for deep tests on anything that
passes the cheap gates, so it is queued for them (TTS-0092's deep run took over 45 minutes on a short-period signal,
which does not fit an hourly run).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 80; TTS-0096
used 79):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 19 (95% range 76-99%) | 7 (18-57%) |

Of the 12 found fakes the gates stopped, 7 failed the flatness check G1_oot first, 4 the size check G3 (fakes up to 12
Earth widths on 2-Sun-radius stars can look bigger than a planet) and 1 the second-dip check G1_sec. Slice 4 (TTS-0096)
kept 8/20 (22-61%); the ranges overlap.

## Suggested test improvements

None new. This run adds numbers to two weaknesses already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held until after the DIPLO switch): 7 of 12 found
  fakes the gates stopped failed G1_oot first (7/20 planted, 95% range 18-57%). How sure: **likely**.
- **Pulsating stars** (already listed): here the pulsation-like 0.653-day rhythm on TIC 299943844 passed every cheap
  gate right way up, while its stronger upside-down copy failed only G1_oot, so the null run did not count it. A
  "same period upside down" comparison per star would have flagged it; its cost on real planets (fakes planted only
  in the right-way-up data cannot have a twin) was not measured here, and this is 1 star: **hunch**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0096's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 80` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
