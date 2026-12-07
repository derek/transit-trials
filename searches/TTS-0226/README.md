# TTS-0226: Gaia's 3-dip stars that TESS did not see: wrong rhythm, or no dip at all? (queue Q-0109, upside-down Gaia check)

**Result: mostly no dip at all, not a wrong rhythm.** We searched the 40 Gaia-listed stars from TTS-0225 (no TESS dip at Gaia's
rhythm, Gaia rhythm resting on only 3 dips) in TESS with no rhythm assumed. Only **4 of 40** (10%, 95% range 4-23%) dip at another
rhythm with Gaia's dips landing on it. One is tonight's TIC 99146025 (TTS-0224). One, TIC 21618684, is already on a published
list at that rhythm (T16, Roth et al. 2026). The other two, TIC 402792725 and TIC 160551250, fail our cheap vetting tests, so
neither is a candidate. TESS could have seen Gaia-sized dips: fake dips as deep as Gaia lists, planted at random rhythms in
these stars' own TESS data, came back **65 of 80** times (81%, 71-88%). By the written reading this sits on the line between
"mostly noise" and "inconclusive" (10% exactly), so we call it **inconclusive, leaning to: for most of these stars Gaia's dip is
not a transit on that star**. A separate check points the same way only partly: in Gaia's own data, the 3-dip stars' dips are
stronger than the best fake "dip" in their upside-down copy for 29 of 40 (72%, 57-84%), so they are not random scatter, but
something that is not a transit (a glitch in some Gaia readings) would pass that check too. No candidate: the one TESS signal
that passed every cheap test (TIC 390108346, 1.968 d) is ruled out by LEO-Vetter as a false alarm.

## The idea in plain words
Gaia's list has stars that dim now and then. When we checked 153 of them in TESS at Gaia's rhythm, 116 showed nothing, and those
116 more often had a rhythm resting on only 3 Gaia dips (TTS-0225). Two explanations fit: Gaia picked the wrong rhythm (the dip is
real, at another rhythm), or Gaia's 3 low readings are not a real dip. Here TESS gets a free look at those 40 stars at every
rhythm from half a day to hundreds of days, and we check whether Gaia's 3 dips land on anything it finds.

## Rules written before the results
- `data/RULE_WRITTEN_FIRST.md` (05:24 UTC): the upside-down Gaia check and its reading.
- `data/RULE_WRITTEN_FIRST_Q0109.md` (05:30 UTC, after the TESS search had run, before its results were read): what counts as
  "dips at another rhythm with Gaia's dips on it" (every Gaia in-dip reading within half the TESS dip length + 3 x the timing
  error carried back, error under a quarter period) and the reading: at least 1 in 4 = "rhythms often off", under 1 in 10 =
  "mostly noise", between = inconclusive.

## What was done (`scripts/`, `data/`)
The TESS scripts ran from a scratch `work/` folder; their outputs are in `data/run/*.jsonl.gz` and the star list in `data/sample.csv`.
1. **Upside-down Gaia** (`s01_null.py`, `s02_null_score.py`, `data/null_check.csv`, `data/null_result.json`): for all 153 stars, the
   Gaia DR4 G readings saved by TTS-0225 (ESA bulk files), detrended with a 30-day running median, no clipping (so real and
   upside-down hold the same points). The project's Gaia box search (`ops/gaia_dr4_s1/lib/gaiats.py`, at least 3 separate events,
   0.4-60 d) runs on the upside-down copy; the real dip's strength is its S/N at Gaia's own rhythm. About 14 minutes on 4 cores.
2. **TESS search with no rhythm assumed** (`srch.py`, copied from TTS-0223; DIPLO 0.11.1 `pipeline.search_star`, full period range,
   real and upside-down; `periodic_gates_v10` via `triage.py`). Light curves through `tools/hunt_kit.py`: 14 NASA TESS-SPOC, 16 MIT
   QLP, 10 our own TESScut photometry on the target's pixel. 40 of 40 searched, no errors.
3. **Fakes** (`inject_gaia.py`): 2 per star, as deep as Gaia's own `transit_depth`, random rhythm 0.5-30 d, impact 0-0.7, in the
   star's own TESS data; plus the usual 40 small ones, 1-4 Earth radii (`inject_run.py`, copied from TTS-0223).
4. **Gaia on TESS** (`gaia_on_tess.py`, `s03_analyse.py`; methods of TTS-0224): for every real TESS signal above the cutoff, the
   TESS rhythm is refined from per-dip times and each Gaia in-dip reading placed on it (`data/signals.csv`, `data/q0109_result.json`).
5. **Deep tests** (`s05_deep.py`, `deep_tests_v14` without TRICERATOPS) on the one signal that passed every cheap test
   (`data/deep_390108346.jsonl`). Verdict rows: `s04_record.py`, `s06_record_deep.py`.

## What we found
**Cutoffs** from the upside-down TESS run: the frozen 12.0 (semi) and 14.86 (coherent) stand; one upside-down signal passed the
other gates but below the cutoff. **12 of 40 stars** have a real TESS signal above the cutoff (16 signals).

| TIC (Gaia candidate) | Gaia rhythm | TESS rhythm | Gaia's dips: offset from TESS mid-dip | Chance per dip | Gaia / TESS depth (ppt) | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 99146025 (01004) | 28.090 d | 3.01534 d | -0.28, +0.07, -0.39, +1.39 h | 5% | 29.3 / 22.1 | TTS-0224; too big, ruled out |
| 21618684 (01108) | 1.630 d | 3.61025 d | -0.32, -1.08, +0.47 h | 5% | 13.5 / 11.0 | on T16 (Roth+2026, 3.6124 d); too big for a planet |
| 402792725 (01235) | 4.086 d | 2.74751 d | -0.79, +0.56, -0.92, +0.85 h | 6% | 12.0 / 6.1 | fails flatness (varies between dips); seen by TTS-0201 |
| 160551250 (00896) | 0.848 d | 2.63919 d | +1.35, +1.26, +0.52 h | 20% (timing error 1.6 h) | 16.4 / 13.1 | fails the mirror test; weakest match |

- **4 of 40 on another rhythm (10%, 4-23%).** Every Gaia rhythm is a false one there: Gaia/TESS period ratios 9.32, 0.45, 1.49 and
  0.32. The near miss: TIC 424431647 (01084) at 7.535 d has 3 of Gaia's 4 in-dip readings on the TESS rhythm and one 7 hours off,
  so by the rule it does not count.
- **TESS could see them:** Gaia-depth fakes came back 65 of 80 (81%, 71-88%); by brightness: G < 13.0, 32 of 36; 13.0-13.5, 6 of 10;
  13.5-14.0, 9 of 10; 14.0-14.5, 16 of 22; 14.5 and fainter, 2 of 2 (`data/q0109_result.json`). No star is "too faint to tell" for a
  Gaia-sized dip. Small fakes (1-4 Earth radii) came back 2 of 40 (5%, 1-17%), so this search says nothing about small planets.
  Caveat: fakes were planted at 0.5-30 days; a real rhythm longer than that is not covered.
- **Upside-down Gaia** (`data/null_result.json`): share of stars whose Gaia dip beats the best upside-down "dip":

  | | Beats chance | Share (95% range) |
  | --- | --- | --- |
  | 3 dips, no TESS dip | 29 of 40 | 72% (57-84%) |
  | 4+ dips, no TESS dip | 41 of 76 | 54% (43-65%) |
  | 4+ dips, TESS dip | 31 of 35 | 89% (74-96%) |
  | 3 dips, TESS dip | 2 of 2 | (too few) |

  By the written reading this is **inconclusive** (72% is just under the 74% lower edge of the real-dip group). The 3-dip stars'
  Gaia dips are not random scatter. Taken with the TESS result (TESS would have seen a dip that deep 4 times in 5, yet 36 of 40
  show none that Gaia's dips sit on), the likeliest reading is that many of Gaia's 3-dip readings are low for reasons other than a
  transit on that star. That is a suspicion, not a measurement: Gaia's 9 detector strips per reading (below) can test it.
- **The one cheap-test survivor:** TIC 390108346 (Gaia-TROI-01123), 1.968 d, 1.4 ppt, TESScut. Not Gaia's dip (Gaia's 3 dips miss
  its rhythm). Deep tests: LEO-Vetter calls it a false alarm (`vet.leo` fail, FA=True) -> **ruled out**. Pixel test and dip-shape
  test not measured, star density fits, no NASA full-frame report. TRICERATOPS not run (rule 5), recorded as unmeasured.

## Hunch
Hunch, not a finding: Gaia's 3-dip transit candidates that TESS does not see are mostly not transits on the star, because TESS saw
81% of Gaia-sized fakes but only 4 of 40 such stars dip anywhere Gaia's readings sit (`data/q0109_result.json`), while the dips
are still stronger than Gaia's upside-down scatter (`data/null_result.json`). If so, the low readings should come from a few of
Gaia's 9 detector strips rather than all of them, which Gaia's per-strip data can show (hunch lead H-0226).

## Suggested test improvements
none.

## Sources and files
Gaia DR4 G readings and `vari_planetary_transit` rows: saved by TTS-0225 (ESA bulk files; Heidelberg TAP). TESS: NASA TESS-SPOC and
MIT QLP via the shared cache, TESScut via `tools/hunt_kit.py` (aperture on the target). Published lists via `known.for_star`
(TOI, CTOI, NASA, T16; fetched 6 Dec 2026). DIPLO 0.11.1, `periodic_gates_v10`, `deep_tests_v14`. Verdict runs in
`data/verdict_runs.json` and `data/deep_verdict_run.json`. Written by hand (no Platform spend). Run in the thread at the project
lead's request, 9:19 to about 10:05 PM PT on 6 Dec.
