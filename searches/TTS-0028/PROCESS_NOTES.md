# Process notes: circumbinary corrected-clock search (2026-11-26/27)

New or changed process steps, for the transit-trial guide. Model: claude-fable-5-2 throughout.

## Pipeline as run
1. Data: `lccache` only (`transit.data.load`), SPOC 2-min for the 280 CVZ binaries, `tess-spoc` for TIC 53820968. TIC 64143368 has only a QLP light curve, which the toolkit does not read: recorded as *not measured*.
2. Binary from its own light curve (`circumbinary.binary_from_lightcurve`): period re-fitted within 1% of the catalogue value, time of the deeper eclipse, and the eccentricity implied by where the second eclipse falls.
3. Eclipse removal (`remove_binary`): fold at the binary period, fit a smooth 3-wave curve to the out-of-eclipse brightness, and cut only the phase bins that fall 5 sigma (at least 500 ppm) below that curve, for all data together and per season. Binaries under 6.5 d also get the smooth curve refitted per sector.
4. Detrend (`prep`): 30-min bins, 1.5-day running median, upward points clipped; downward points are clipped only beyond the larger of 20 sigma and 5%.
5. Search (`search`): for each trial swing size A (up to 60% of the largest swing physics allows, both signs), move every timestamp to `u = t - A s(t)` and run the toolkit's ordinary box search on `u`. Periods from 4 binary periods to 300 d (or half the time span). 8 peaks kept per star.
6. Per-peak numbers (`vet`) per *passage*, then the gates in `calibration/circumbinary_gates_v1.yaml`.
7. Three passes over the same 282 stars with the same code: upside-down (cutoffs), real, and one planted planet per star (`scripts/run_sample.py`). `scripts/summarize.py` recomputes every number in the report into `numbers.md`.

## Cutoffs
- Passage-count classes (3-4, 5 or more) were fixed before the upside-down run. Cutoff per class = strict maximum of the upside-down run over signals passing every other gate: 51.69 and 19.37 (frozen as 51.7 and 19.38).
- The 3-4 passage cutoff is very high because flares, seen upside down, look like deep dips, and two or three flares on one star line up easily. We kept the strict maximum instead of trimming those stars; the price is that the search is nearly blind to planets with only 3-4 passages.

## Things that went wrong (and the fixes)
- **The old eclipse mask removed half of every brightness wave.** It compared each phase bin with one flat level, so on binaries with a strong egg-shape or spot wave it cut the whole low half (median 23% of each light curve in the first hunt; 10.6% now). Fix: compare with a smooth curve fitted through the wave.
- **Deep dips were thrown away as wild points.** The 20-sigma downward clip removed the dips of Kepler-16 b (1.7% deep). Fix: clip only beyond the larger of 20 sigma and 5%.
- **A 30-minute sector vanished.** A "bin at least half full" rule judged against the whole light curve dropped every bin of a 30-min-cadence sector. Fix: judge per sector.
- **One flare counted as three crossings.** Around a fast binary the corrected clock folds back, so one event can sit in three predicted crossings a few hours apart. Fix: the unit of evidence is the passage; overlapping crossings in a passage are merged.
- **Two big events plus an empty third passage passed as "three crossings".** Most strong upside-down signals looked like this. Fix: gate C_seen (three passages must each show a 3-sigma dip of their own). Added after the first upside-down pass and applied to all passes.
- **Known strictly periodic signals came back.** The real pass re-found a second eclipsing binary in a quadruple (TIC 278956474) and blended binaries at whole and half multiples of periods NASA's pipeline already lists. Fix: gate K1 (a signal found with no clock correction at 0.5-10 x a SPOC TCE period is that TCE). Added after the first real pass, applied to all passes; the cutoffs did not move.
- **A QLP-only star crashed the end of each pass** (KeyError). Fix: it is reported as *not measured* up front.
- **Test planet on a resonance.** A synthetic planet at 6.0 binary periods always crossed at the same binary phase and rightly failed C_phase. Real planets near whole multiples of the binary period are lost the same way: a stated limit.

## Limits found (must travel with the result)
- **One lone strong event hides everything else on that star.** Peaks are ranked by how far they stand above the star's own period spectrum; a single deep event (a leaked eclipse of a third star, a glitch, a flare) lifts every period that includes it and fills the list of 8 peaks. See `numbers.md` ("not picked out by the search") for how many planted planets were lost this way. Fix proposed for the toolkit: when the top peak is a lone event, mask that event and search again (needs a new null run, so a new cutoff file).
- Needs 3 passages, and in practice 5 or more (see the cutoffs above).
- Assumes the planet circles steadily in the binary's plane. Planets whose orbit tilts and swings (Kepler-413 b) or that cross only now and then are not modelled.
- Upside-down runs understate false dips from spot crossings and eclipse leftovers, which only go down. Check a survivor against the same star's own upside-down result before believing it (two of the three unexplained signals here were no stronger than their own star's upside-down signal).
- TIC 172900988 (the other known TESS circumbinary planet host) has a single passage in the TESS data, so no repeating-signal search can test it.

## For the shared toolkit
- New module `tools/transit/circumbinary.py`, tests `tests/test_toolkit_circumbinary.py`, scorecard metrics `cbp_planets_pass` and `cbp_false_alarms`.
- New verdict test name `cbp.corrected_clock`.
- Run time: 30-60 s per star per pass on 4 cores; about 2.6 hours per pass of 282 stars.
