# Pulse third try: the same detector, graded on stars Kepler has already checked. Pre-registration, 8 Dec 2026

Written and pushed before the draw. No star of this set has been run, looked at or drawn yet.

## Why a third try, and why the detector is not changed
The second try ([TTS-0239](../../TTS-0239/README.md)) passed three of its four marks and failed one: Pulse flagged
9 of 120 "quiet" stars (7.5%, 95% range 4.0-13.6%) against a mark of 5%. Those stars were called quiet because Gaia
DR3 did not flag them as variable.

Before this file, a repeat check was tried on the 595 stars of the three spent sets (tuning stars only, nothing new):
does the folded signal of a flagged quiet star show up in each stretch of data on its own? For 11 of the 13 flagged
quiet stars it does (median correlation between stretches 0.74-0.99). Random noise does not repeat in step like that.
Most of the 11 vary by 0.03-0.2%, which is below what Gaia can detect. So the flags look mostly like real small
variations that Gaia's label missed, not detector false alarms. As a filter, the repeat check would have removed 2 of
the 13 and also 2 real binaries and 6 spotted stars. It is not used.

So this try changes the answer key, not the detector. Kepler watched its field for four years at roughly ten times
TESS's precision. A star in which Kepler found no repeating variation at all is a far better "quiet" label than Gaia's.

## Detector under test (frozen, unchanged since the second grade)
DIPLO `tools/transit/variability.py` at commit `85fd7d9807f6119c3bb5bd55c1ac23a7569b94cc` (diplo PR 189), with
`calibration/variability_v1.yaml`, sha256 `f638dda73e1df885a3ff2cc1b3aa62672c1c7cd78529313489c026f84609ffed`.
Nothing is tuned for this try.

## Stars (drawn by `scripts/draw.py`, committed with this file, seed 20261208)
| Group | Number | Truth (from Kepler) |
|---|---|---|
| quiet | 300 | McQuillan, Mazeh & Aigrain 2014 (J/ApJS/211/24) table 2 with no rotation period at all; not a KOI of any kind; not in the Kepler EB catalogue |
| detached | 40 | Kepler EB catalogue (Kirk+2016, J/AJ/151/68), morphology under 0.5, period 0.15-15 d |
| contact | 40 | Kepler EB catalogue, morphology 0.7 or more, period 0.15-15 d |
| rotator | 25 | McQuillan+2014 table 1, rotation period 0.3-12 d; not in the EB catalogue |

Every star: Kepler magnitude under 12.8 (NASA Exoplanet Archive `keplerstellar`), not a planet host (KOI candidate or
confirmed), exactly one TIC star for its KIC number, a NASA TESS light curve that loads, and not in any earlier Pulse
set (TTS-0235, TTS-0237, TTS-0239). Catalogues come from the VizieR copy at vizier.cfa.harvard.edu because the
Strasbourg copy was down on 7 Dec 2026. Public inputs list shuffled ids and TIC numbers only. The key (group, true
period, KIC) lives outside the repository at the project's blind-test folder, `PULSE3/sealed/answer_key.json`, and its
SHA-256 is committed in `data/sealed/key.sha256` right after the draw.

## What counts (unchanged from the second try)
* **Found**: the detector's `found` is true.
* **Period right (strict)**: the reported orbital period is within 1.5% of the true period.
* **Period right (lenient)**: within 1.5% of half, one or two times the true period.
* **Called eclipse-like**: `kind` is `eclipse-like`.
* **Not measured** is left out of a count and listed; never found or not found.

## Marks (all four must hold; 95% Wilson ranges quoted with every count)
| | Measure | Mark |
|---|---|---|
| B1 | Quiet stars with a repeating signal found | at most 15 of 300 (5%; scaled to the measured count) |
| B2 | Eclipsing binaries found (detached + contact) | at least 80% of measured (64 of 80) |
| B3 | Right orbital period | strict at least 65% (52 of 80) and lenient at least 80% (64 of 80) |
| B4 | Rotators called eclipse-like | at most 20% (5 of 25) |

What B1 can tell, written down before grading: at 300 stars a detector whose true rate is 3% passes 98% of the time,
one at exactly 5% passes 57% of the time, one at 7.5% (the second try's rate) passes 6% of the time, one at 10% 0.1%.

Reported with no mark: every flagged quiet star (period, size, sectors), found and period right by group, by period
band (under 0.4 d, 0.4-2 d, over 2 d) and by brightness; rotators found and their periods; the not-measured list.

## Rules
* Graded once. A failed mark is published as a failure; nothing is relaxed afterwards.
* If B1 passes here, the record says both: failed with Gaia's quiet labels, passed with Kepler's. Which label is right
  for a given star is not settled by this test.
* Quiet stars are main-sequence stars cooler than 6,500 K (McQuillan's sample), Kepler magnitude under 12.8. The result
  speaks for such stars; hotter stars and giants are not tested here.
* Wording stays at "found" and "called eclipse-like"; never "confirmed".
