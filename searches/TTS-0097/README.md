# TTS-0097: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 5 (no candidate; one signal followed up with deep tests)

**Update (TTS-0104, 30 Nov 2026 17Z):** LEO-Vetter, missing from the run environment before the DIPLO switch, has now been run on TIC 299943844's 0.6527-day signal: false alarm. The signal is ruled out. See [TTS-0104](../TTS-0104/).

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.7 to 3.3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Six new signals stood out from the noise. Five failed the cheap checks. The sixth, a
tiny 13 ppm, 0.653-day signal on TIC 299943844, passed every cheap check, but the same star's light curve turned
upside down shows the same 0.653-day period even more strongly (21.7 against 16.3). A real transit only makes a star
fainter, so it should vanish when the data are flipped; a signal that is there either way up is a smooth wave in the
star's light (most likely gentle pulsation, common in stars near 6,300 K), not a dip. A follow-up run gave it the deep tests (below): it does not show up again in the
half of the data held back, and it stays an unconfirmed signal, not a candidate. Six more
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
passes the cheap gates, so a follow-up run gave it them (next section).

### Deep tests on TIC 299943844 (follow-up run, 30 Nov 2026 08:48-09:45 UTC)

**Result: not a candidate. The signal stays an unconfirmed signal.** No deep test ruled it out, but none could confirm
it, and the strongest clue agrees with the upside-down result above: the dip does not show up again in the half of the
data that did not set its timing (hold-out test: S/N 0.7 there and depth only 0.33 of the other half's; a steady dip
should give S/N 3 or more and a similar depth). The hold-out test is recorded only and does not count toward the
verdict, and with the pixel test and LEO-Vetter not measured the signal cannot pass either:

| Test (`deep_tests_v7`) | Result | Source |
|---|---|---|
| Which star dims (pixel.host) | **not measured**: a fake dip planted on the target at this depth was not traced back to the target, so the test cannot locate a dip this small | `data/deep_side_299943844.json` |
| Centroid shift | information: 19.6" median offset over 43 sectors, single-sector error 6.9" (no decision at this depth) | same |
| Small/large circle photometry | not measured (score within 4 sigma of the cut) | same |
| Neighbour circles | 8 neighbours bright enough to cause the dip measured; 2 not excluded | same |
| LEO-Vetter | **not measured**: the `leo_vetter` package is not installed in this environment | same |
| Hold-out (split half) | information: **not seen again** (S/N 0.7, depth ratio 0.33) | same |
| Gaia flags (RUWE 1.11, no orbit or acceleration, not a Gaia EB, no Gaia EB within 2', RV scatter 0.50 km/s) | none raised | same |
| NASA full-frame (TESS-SPOC FFI) report | no report for this star (MAST, fetched 2026-11-30T09:02:32Z) | same |
| Star density and dip shape fit | did not finish in the time box (stopped after 44 minutes, like TTS-0092's; 1,154 crossings) | not measured |
| TRICERATOPS | not run: only for signals that clear the kill tests | |

Verdict rows: run `2026-11-30_subgiants-south-cvz-s5_e596eb` (final verdict `unmeasured`), written by `scripts/record_deep.py`. The steps after the
slow fit were run beside it by `scripts/side.py` (copied from TTS-0096), which calls the same toolkit functions with the
same calibration (`deep_tests_v7`) as `deep_periodic`; it changes no result.

**Literature** (`tools/literature.py`, 2026-11-30T09:01:37Z, `data/literature_299943844/`; SIMBAD did not answer (HTTP
504), so this look-up is incomplete): no paper about a planet, eclipse or pulsation on this star, no VSX entry, no ADS
full-text hit for its TIC number. Two catalogue papers list it, both read (rows fetched from the Harvard VizieR mirror):
Avallone et al. 2022 (2022ApJ...930....7A), a TESS/Kepler spin-period study, gives APOGEE values 6,045 K, log g 4.10,
1.80 Sun radii, 1.28 Sun masses, v sin i 5.6 km/s, and classes its spin period as a "suspect detection" (no period
given); Fetherolf et al. 2023 (2023ApJS..268....4F), the TESS prime-mission variability catalogue, lists a weak
11.58 ± 2.05-day, 64 ppm sine wave in sector 5 only (periodogram power 0.011). Neither mentions a 0.65-day rhythm.
At 6,045 K (APOGEE) the star is cooler than most gamma Doradus pulsators, so "pulsation" is a guess for what the
0.65-day wave is; what the tests do show is that it behaves like a wave (equally strong upside down) and not like a
steady dip (missing from the hold-out half).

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
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes), `deep.py` (all deep tests on one survivor), `side.py` (the deep steps
  after the slow fit, run beside it; same code and calibration), `record_deep.py` (deep-test verdict rows)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times, deep-test output for
  TIC 299943844 (`deep_side_299943844.json`) and its literature look-up (`literature_299943844/`)
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0096's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 80` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
