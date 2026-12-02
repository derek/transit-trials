# TTS-0138: TOI-1434.01 (TIC 138588540) re-tested before Gaia DR4 (Unconfirmed signal)

**In plain words:** TOI-1434.01 is a NASA planet candidate from November 2019: a dip every 29.87 days on HD 102121, a
bright Sun-like star 123 light-years away. We re-tested it with our toolkit ahead of Gaia DR4. **The dips are real,
but two of the six arrive 3 to 4 hours late. Our toolkit folds every dip on one steady schedule, so it ruled the
signal out automatically, and the deeper tests also stumble.** We call it an Unconfirmed signal; DIPLO's automatic
tier (Ruled out) is kept on the record. Case page: [TTC-0040 (Stutter)](../../cases/TTC-0040/).

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for the project lead, one of five well-studied NASA
candidates taken through the full case process before Gaia DR4. Verdict rows: sample `TTS-0138_toi-1434` in the
shared verdicts table (written twice before the final run while the search and case numbers were renumbered, as `TTS-0137_toi-1434` and an earlier `TTS-0138_toi-1434` run; both superseded).

## What was run

| | |
|---|---|
| Star | TIC 138588540 = TOI-1434 = HD 102121 = HIP 57350 = Gaia DR3 1056698985748238720, T 8.06, 37.8 pc |
| Step 1 | `diplo TIC138588540 --period 29.872 --config rules/tt-full.yaml` (DIPLO 0.2.0, the pinned version; `full@1` with the project's rules `gauntlet.yaml`: search, the same search upside down, cheap gates `periodic_gates_v7`, deep tests `deep_tests_v8`, TRICERATOPS for survivors). Output `diplo/` (report, results, provenance, run log, the automatic `case_auto.yaml`). Light curves: SPOC 2-minute and TESS-SPOC, Sectors 14, 15, 21, 41, 48, 75 (Sector 74 has none). It stopped after the cheap gates: Ruled out |
| Step 2 | `scripts/per_dip_depths.py`: each dip measured on its own at NASA's schedule and at DIPLO's, in both light curves (local straight-line baseline, quality-flagged points dropped). Output `data/per_dip_depths.json` |
| Step 3 | `scripts/timing_scan.py`: a 4.7-hour box slid over ±1.5 days round each predicted dip in the 2-minute light curve; best time, depth and signal-to-noise. Output `data/timing_scan.json`; figure `scripts/each_dip_figure.py` -> `cases/TTC-0040/figures/each_dip.png` |
| Step 4 | `scripts/deep_at_toi_ephemeris.py` (**information only**): the unchanged `pipeline.deep_periodic` (`deep_tests_v8`, TRICERATOPS always on, 20 runs) at NASA's published schedule (P 29.871853 d, T0 BTJD 1703.40833, 4.70 h). Output `data/deep_at_toi_ephemeris.json`, `.log`. It cannot change the tier |
| Step 5 | Gaia DR3 row via `lc.gaia_for_tic` `data/gaia_dr3_row.json`; `scripts/dr4_numbers.py` -> `cases/TTC-0040/predictions/gaia_dr4.json`; literature look-up in `cases/TTC-0040/literature/`; VizieR rows of the catalogues it pointed to (read 2 Dec 2026) |
| Step 6 | `scripts/record.py`: verdicts rows |

## Results

| Test | Result |
| --- | --- |
| Search score | 10.1 (per-season score), under this star's upside-down cutoff 12.0; 0 upside-down signals pass the other gates |
| Fold (DIPLO) | P 29.87054 d, T0 BTJD 1703.4984, 7.2 h, 410 ppm (NASA: 4.7 h, 713 ppm) |
| Glitch check (G1 single event) | **fail**: one dip carries 0.56 of the signal (cutoff < 0.3); 0.35 at NASA's schedule |
| Flat outside dips (G1 out-of-transit χ²) | **fail**: 3.75 (cutoff < 3, or red-noise version < 3 with leftovers < 3% of the dip); 2.93 at NASA's schedule |
| Odd / even, secondary | pass (1.27σ; secondary 5 ± 19 ppm). At NASA's schedule odd/even 2.39σ (odd 605, even 208 ppm: both late dips are even-numbered) |
| Seasons, rotation, size, duration, count | pass (weakest season S/N 5.0; spin 10.2 d; 6 dips) |
| Each dip, NASA's schedule (2-min) | S14 639 ± 39, S15 897 ± 44, S21 −2 ± 47, S41 166 ± 53, S48 570 ± 37, S75 1,122 ± 122 ppm (32 points in the dip, 296 flagged frames nearby) |
| Timing scan (2-min) | S14 0.0 h, S15 +0.5 h, **S21 +4.3 h (807 ppm, S/N 19.1)**, **S41 +2.9 h (683 ppm, S/N 13.4)**, S48 0.0 h, S75 −13.9 h (a scattered-light feature, 2,156 ppm; not a dip) |
| Deep tests at NASA's schedule (information only) | density **fail** (fit 0.35, star 2.38 solar; an oval orbit e ≥ 0.56 would also explain it); shape pass (large body Δχ² 9.6, V Δχ² 20); pixels pass (target best, next Δχ² 17.1; 1 neighbour bright enough, excluded); aperture recorded (0.58 inside 1 px; target 0.51, 1 px away 0.34: not measured); LEO-Vetter **fail** (false-alarm flag, 10.9); held-out **fail** (expected S/N 13.8, measured −0.7; reverse 8.4 vs −0.1) |
| TRICERATOPS (information only) | FPP 0.041 mean of 20 runs (range 2.1e-5 to 0.315, sd 0.073), NFPP 0 (0 to 0); TESS-SPOC Sectors 41, 48, 75 at 600 s; fit depth 362 ppm. Assumes the dip is real and a typical target |
| Archival speeds | Soubiran et al. 2018 (VizieR J/A+A/616/A7): HIP 57350, 7 speeds over 1,420 d, scatter 25.6 m/s, class VC (steady); 0.08 solar masses on this orbit gives K 5.4-5.8 km/s |
| Gaia DR3 | RUWE 0.99, ipd_frac_multi_peak 0, no orbit/acceleration/eclipse, RV epoch scatter 0.52 km/s (cut 8.42), rv_amplitude_robust 1.21 km/s over 21 visits (p 0.08), Hipparcos-Gaia motion change S/N 0.82 |
| NASA full-frame report | none for this star (MAST, 2 Dec 2026); 2-minute SPOC TCEs at this period, and at 31.63 d in two searches (tested in the timing follow-up below: it is the two late dips) |

Overall: DIPLO automatic tier **Ruled out**; case tier **Unconfirmed signal** (`lead`), a judgement explained in the
[case report](../../cases/TTC-0040/REPORT.md#why-unconfirmed-signal-and-not-ruled-out).

## What Gaia DR4 would need to show

No orbit at 29.87 days (a 13-Jupiter-mass companion would move the star by 63-68 micro-arcseconds; the expected
planet by about 0.1) and no 29.87-day swing in Gaia's dated speeds (0.87-0.94 km/s for 13 Jupiter masses, 5.4-5.8
km/s for a small star; DR3's 21 speeds already span only 1.2 km/s). A slow orbit or drift would not count against the
planet and could be what pulls the dips off schedule. DR4 cannot test the timing shifts themselves. Predictions P1-P2
on the case page; numbers in `cases/TTC-0040/predictions/gaia_dr4.json`.

## Suggested test improvements

One, a hunch (seen once): the fold-based tests (search score, glitch and flatness gates, density, LEO-Vetter, held-out
check, TRICERATOPS input) cannot handle dips that shift by hours. A timing-aware fit would let them run on such
signals. Not proposed as a change from one star (motivated by TIC 138588540); it would need a second case, a measured
cost and the deep scorecard.

## Timing follow-up: could a second planet be tugging on it? (2 Dec 2026)

Asked by Derek after the first run. Everything is in `timing/` (scripts run from the repository root in this order;
`timing/provenance.json`). Same 2-minute SPOC light curve, DIPLO 0.2.0's loader.

1. **Each dip's time with an error bar** (`fit_times.py` -> `data/times.json`). One shared dip shape (batman, limb
   darkening fixed at 0.45/0.20), each dip with its own mid-time and straight-line baseline, red-noise factors from
   binned residuals, then emcee (4,000 steps). Offsets from NASA's schedule: Sector 14 −18.6 ± 3.0 min, 15 +21.1 ±
   9.6, 21 +250.3 ± 3.2, 41 +172.0 ± 4.3, 48 +5.0 ± 3.0, 75 +152 ± 20 (its red-noise factor is 5.1, so this time is
   shaky). Sector 74 is **not measured**: the star falls on the detector's non-sky edge columns in that sector
   (`s74_photometry.py`, `data/s74_unmeasured.json`).
2. **A steady schedule does not fit** (`timing_model.py` -> `data/timing_model.json`). Best straight line through the
   six times: χ² 4,992 for 4 degrees of freedom (5,256 for 3 without Sector 75); leftovers −111 to +176 minutes
   against errors of 3 to 20. Even without the two late dips the other four miss a straight line (χ² 54 for 2;
   Sector 15 is 37 minutes off at 3.9σ, Sector 75 122 minutes at 6σ).
3. **The late dips are this object, not a second one** (`check_31d.py`, `two_objects.py`, `on_schedule_check.py`).
   NASA's 31.63-day signal is made of exactly the Sector 21 and 41 late dips (836 and 681 ppm at its times); at the
   one other dip time it predicts that has data (Sector 14) there is only 236 ± 46 ppm. Two dips 537.6 days apart fit
   any period 537.6/k; for k = 1 to 60 (9 to 538 days), every period that puts another dip in the data finds it
   missing, leaving only 67.2, 134.4, 268.8 and 537.6 days, each untestable. And at the steady 29.87-day times in
   Sectors 21 and 41 the light dips only 104 ± 48 and 91 ± 61 ppm, against about 700 expected: on a steady orbit
   those dips would have to be missing. So the 29.87-day dips really do arrive hours late.
4. **With each dip at its own time, the dip length fits the star** (information only). The timing fit reads the
   star's density as 2.2 solar (68% range 1.1-2.8; 2.35 without Sector 75) against 2.38 measured. In the fold it was
   0.35: the density failure came from smearing.
5. **No second planet's own dips** (`search_masked.py`, `inject_masked.py`). With ±0.4 days round each dip blanked,
   the search's best is 3.34 days at SDE 10.0 (about 100 ppm, under 1 Earth radius): above the upside-down run's best
   (9.2) but below this star's cutoff of 12.0, so not followed. Fake planets planted in the same blanked light curve:
   2.5 Earth radii found at 14.9 and 19.9 days, missed at 44.8 and 59.7 (few dips); 1.5 Earth radii missed at all
   four (2 of 8 found; 95% range 7-59%).
6. **Which orbits the timing allows** (`timing_model.py`). A straight line plus one sine wave (the usual shape of
   tugging by a planet near a resonance) fits the five reliable times for 41% of the wave periods tried (60 to
   4,000 days): five points cannot pin it. With the shaky Sector 75 time included only 2% fit (waves near 66, 216,
   315, 455 and 912 days), but that narrowing rests on one poor point. The best-fitting waves swing the dip times by 2.4 to 14 hours.
   Second-planet periods that could give such waves include about 14-16 days (2:1 inside), 19-21 (3:2 inside),
   42-48 (3:2 outside) and 54-64 (2:1 outside). Inside ones of 2.5 Earth radii or more would probably have shown
   their own dips (point 5); outside or non-transiting ones are open.

**Summary:** the timing shifts are real and large, and the second NASA signal is the same object. That is what a
second planet tugging on this one would do, but the timing alone can't say where that planet is or how heavy. It
needs more dips timed: TESS sectors with this star after 2024, or ground-based timing of the next dips.

## Regenerating the data

Light curves come through `lccache` (not committed). With the pinned DIPLO installed, run Step 1 from the repository
root, then the scripts in `scripts/` from the repository root in the order above. TRICERATOPS draws random samples, so
a re-run gives a slightly different mean and range.
