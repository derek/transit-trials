# TTS-0246: re-run of old flatness-only discards on DIPLO 0.15.0 (TTS-0088 re-vet set, slice 4 of 4)

**Result: no candidate. One old signal now passes every cheap vetting test (TIC 371520835, every 14.03 days, a very small dip), but the
deeper tests rule it out, with caveats below. The other 10 old signals that were found again still fail (flatness 7.9 and up against a limit of 3); 1 was not found again (unmeasured); 4 sit on two stars
already on published lists and were not searched.** Run 7 Dec 2026, 7:01-7:35 PM Pacific, hourly run (re-run slot), queue file Q-0108.
This is the last slice of the list.

## What this was
On 30 November, [TTS-0088](../TTS-0088/) re-measured old signals that an early version of the flatness test (`G1_oot`, "is the light flat
between dips?") had thrown out. DIPLO 0.8.0 made the test less strict because it was throwing out real planets. This run takes the
**last 13 stars (61 to 73 in file order)** of that set (16 signals, `data/old_signals.csv`). Slices 1 to 3 were
[TTS-0223](../TTS-0223/), [TTS-0238](../TTS-0238/) and [TTS-0240](../TTS-0240/). This run used **DIPLO 0.15.0**, the newest official release
(`tools/hunt_diplo.py install`; the pin is still 0.13.0 until its bump merges; `provenance.json`), and cheap tests `periodic_gates_v11`,
the same gates and cutoffs as v10 used in slices 1 to 3 (v11 only makes the arithmetic exact).

## How
- Pre-filter (`tools/prefilter.py`, `data/prefilter.csv`, `data/prefilter_sources.json`): 2 stars were already on published lists and were
  not searched: TIC 410153553 (TOI 136.01, the NASA planet of LHS 3844) and TIC 467119250 (the NASA planets of G 192-15). The other 11 are on
  no list the pre-filter reads (TIC 371520835 appears in VSX as a spotted-star variable with a 15.08-day period, which is not a planet
  list). Gaia lists answered (Heidelberg copy, VizieR Harvard, SIMBAD Harvard); no unmeasured list.
- Search from scratch, 0.5-400 days, real and upside-down light curves, TESS-SPOC through `lccache` (`scripts/srch.py`). No errors.
- Cheap vetting tests on every peak, real and upside-down alike (`scripts/triage.py`: 124 real and 97 upside-down peaks); cutoff from the
  upside-down run (`scripts/analyse.py`, never below the frozen one). No upside-down signal passed the other tests, so the cutoffs stayed at
  the frozen 12.0 (per-season score) and 14.86 (all-data score).
- Old vs new for each old signal (`scripts/record_rerun.py` -> `data/old_vs_new.csv`).
- 40 planted fake planets (1-4 Earth radii, 0.5-30 d, seed 2246) in these stars' own light curves (`scripts/inject_run.py`, `fakes.py`,
  `fakes_tmag.py`).
- DIPLO's deep tests (`deep_tests_v15`, without TRICERATOPS, which an hourly run never runs) on the one signal that passed
  (`scripts/s11_deep.py` -> `data/deep_371520835.jsonl`).
- Outputs of the scratch folder are kept gzipped in `data/`.

## Old vs new (`data/old_vs_new.csv`)
| Old signals | Count | What happened |
|---|---|---|
| On the 11 searched stars | 12 | |
| Found again at the same period, still fail | 10 | 7 also fail the mirror test or others; 3 fail only flatness (TIC 405981059 at 2.14 d: 36.6; TIC 421608772 at 15.12 d: 8.9; TIC 426954270 at 2.55 d: 13.7; limit 3) |
| Found again, now pass every cheap test | 1 | TIC 371520835 at 14.033 d (old flatness 3.68 against 3; the fairer bar passes it) |
| Not found again | 1 | TIC 411248800: unmeasured, never a pass |
| On stars already listed, not searched | 4 | TIC 410153553 (3), TIC 467119250 (1) |

## The one signal that passed: TIC 371520835 (`data/deep_371520835.jsonl`)
A very bright, very near star (TESS magnitude 5.49, 4.9 parsecs). Three dips of about 412 parts per million, 6.3 hours long, every 14.033 days
(sized like a 1.6 Earth-radius planet if real). It passed all 17 cheap tests, including odd/even (2.0 against 3), secondary eclipse, and the
upside-down copy (1.7 against 7). The deeper tests ruled it out:
- **Shape:** a V-shaped or large-body dip fits better than a flat-bottomed transit (`shape.radius_ratio` fail, `large-k dchi2 -14.5`).
- **Pixel test:** `pixel.host` fails, naming a Gaia star 51 arcseconds away (G 19.9) as the source of the dip.
Caveats, so this is not read as a clean "no": the pixel result is not believable on its face (a star 14 magnitudes fainter cannot make a
0.04% dip on this star, and this star saturates TESS's pixels, which makes the pixel tests unreliable); the density test and LEO-Vetter are
unmeasured (the TIC has no temperature); our own photometry has too little signal to compare aperture sizes; the hold-out needs four dips
and there are three. So the shape test alone rules it out. It also needs only 3 dips of a 412 ppm size on a star that VSX lists as a
spotted variable (15.08 days), so spots are the likelier cause. **Ruled out; when in doubt, downgrade.** TRICERATOPS was not run (rule 5;
the signal is already ruled out). No literature or tier change.

## The rest of the new search (`data/numbers.json`)
- 39 real signals on 9 stars scored above the cutoff; 12 match a NASA automatic detection (4 stars). Of the 27 others, **1 passed every
  cheap test (the one above); the rest failed first on flatness 16, secondary eclipse 6, signal-to-noise 3, odd/even 1.** All 26 failures are periods under 5 days.

## Planted fakes (`data/fakes.json`, `data/fakes_by_tmag.json`)
- Found above the cutoff: 16 of 40 (40%, 95% range 26-55%); 12 of the 16 also passed every cheap test. Fakes of 2 Earth radii or more: 10 of 18.
- One brightness bin found fewer than 1 in 4: TESS magnitude 8.0-8.5 (2 of 13 planted). Those stars (TIC 383648451, 391333587, 424463349,
  425085686) are **unmeasured for this search**: "nothing found" holds only for the other 7 stars, in bins that found 1 in 4 or more. The bright
  star TIC 371520835 (5.49) sits in the 5.0-5.5 bin, which found 3 of 5.

## Verdicts table
Runs `2026-12-08_rerun-g1oot-revet-flatness-v7-s4_*` (old signals, real screening, upside-down). The old TTS-0088 rows were not superseded: the old gate
was not wrong for these stars. The first version of the verdict rows labelled TIC 371520835 a fail by mistake; that run was superseded and redone (`_54b8e9`). TIC 371520835's deep-test result is in `data/deep_371520835.jsonl` and not a verdicts row.

## Hunch
Hunch: none this run. The fairer flatness bar again rescues nothing real: across slices 1 to 4 the only signal that now passes is a 412 ppm,
three-dip signal on a spotted bright star that the shape test rules out.

## Suggested test improvements
- **Pixel host test names a star too faint to matter (hunch, now 2 stars).** TIC 371520835: `pixel.host` fails by naming a G 19.9 star as
  the host of a 412 ppm dip on a Tmag 5.49 star (14.4 magnitudes fainter; it cannot make that dip), `data/deep_371520835.jsonl`. Same
  pattern as TIC 8676350 (TTS-0140). Cost of "not measured" instead: no verdict changed here (the shape test failed too); the cost to real
  planets is not measured. Added to F-0013, which the steward had closed as fixed in DIPLO 0.15.0 (this run is on 0.15.0, so the host-name part is not fixed).
