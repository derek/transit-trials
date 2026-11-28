# Calibrating the aperture-size test on 70 TOIs with settled answers, 26 November 2026

**In one line:** the test never failed a confirmed planet (0 of 40) and caught 4 of 30 known off-target false
positives, but with four sectors of data per star it could not decide for more than half of the stars.

The aperture-size test ([`tools/transit/aperture.py`](../../tools/transit/aperture.py)) asks whether the light that
goes missing in a transit sits on the target or a pixel or more away. This run measures how it behaves on stars where
the answer is already known, before it is allowed to judge our own candidates. Every number below is recomputed from
[`data/calibration.json`](data/calibration.json), which is built from [`data/measure.jsonl`](data/measure.jsonl).

## The sample

Drawn with a fixed seed from the ExoFOP TOI list (fetched 2026-11-26 02:34 UTC): 40 confirmed or known planets, and 30
false positives whose notes say the dip belongs to a nearby star. All have dips of at least 1,000 parts per million,
periods under 12 days and TESS magnitude 12.5 or brighter. Up to four sectors of images per star. Half of each group
was used to set the rule ("dev"), the other half was kept back ("held-out").

## The rule

The score is 1 when the missing light looks like a dip planted on the target and 0 when it looks like one planted a
pixel away. The half-way point, 0.5, is the cut. The test **passes** only if the score is at least 4 error bars above
0.5, **fails** only if it is at least 4 error bars below, and is **not measured** in between. The error bar is the
scatter of the same measurement at 14 transit-free phases.

- **Image sharpness.** A Gaussian fitted to a star's core is slightly sharper than the real TESS image. On 53 sector
  images of isolated stars the best match needs the fitted width times 1.06 (quartiles 1.03 to 1.09), so planted
  dips use 1.05. No transit information went into this number.
- **The 4.** It is the smallest margin for which, on the dev half, at most 1% of dips planted on the target fail
  (2 of 490), at most 1% of dips planted a pixel away pass (4 of 490) and no confirmed planet fails. A margin of 3.5
  let 5 of 490 off-target plants pass, just over the limit.

## What it did on real signals

| Group | Pass | Fail | Not measured |
|---|---|---|---|
| Confirmed planets, dev (20) | 8 | 0 | 12 |
| Confirmed planets, held-out (20) | 9 | 0 | 11 |
| Off-target false positives, dev (15) | 3 | 2 | 10 |
| Off-target false positives, held-out (15) | 1 | 2 | 12 |

- **No confirmed planet failed.** The closest call was 2.4 error bars below the cut, which is "not measured".
- **Four known off-target false positives failed**, as they should (TOI-151.01, 1303.01, 1498.01, 7560.01).
- **Four known off-target false positives passed** (TOI-377.01, 390.01, 1102.01, 1183.01). The note on TOI-390.01
  puts the real source 6 arcseconds away, inside the test's known blind zone (closer than about two-thirds of a
  pixel, 14 arcseconds). The other three were not looked into. So a pass here does not show the dip is on the
  target. It only shows the source is not a pixel or more away.
- **More than half were not measured**: 23 of 40 planets and 22 of 30 false positives. For the planets, 5 were too
  weak in our own photometry, 1 had no usable images and 18 were measured but landed within 4 error bars of the cut.
  More sectors shrink the error bars; this run used at most four.
- **Planted dips on the held-out half:** 2 of 462 on-target plants failed (0.4%), and 11 of 462 off-target plants
  passed (2.4%), which is above the 1% the rule was set for on the dev half.

## One thing done out of order

The first rule tried was different: "not measured" whenever the error bar exceeded a fixed ceiling. It was replaced
by the rule above after the results for all 70 stars, held-out half included, had been seen, because it left almost
every off-target star not measured however far below the cut it sat. So the held-out numbers here are not a blind
test of the final rule.

## What this means for using it

- A **fail** is reliable evidence on this sample: 0 of 40 planets, 4 of 30 known blends.
- A **pass** is weak evidence, because blends closer than two-thirds of a pixel pass.
- If "not measured" held a candidate back, more than half of clear, confirmed planets would be held back at four
  sectors of data.

**Decision (Derek, 26 November 2026): record it, don't block yet.** The test runs on every candidate and its result is
shown in the case report, with a fail flagged, but it is not one of the tests that can change a verdict. That is what
`calibration/deep_tests_v3.yaml` freezes (`record_only_tests`).

Before it could become a blocking gate, two things need measuring: how many of these blends the existing
difference-image test already catches, and how the "not measured" share falls with all available sectors.

## Files

- `scripts/calibrate.py`: `sample`, `measure` (about 25 minutes on 4 cores once images are cached), `choose`.
- Cutoffs: `calibration/deep_tests_v3.yaml` (`aperture` block), frozen from this run.
- `data/sample.json`, `data/measure.jsonl`, `data/calibration.json`.
- TESS cut-outs are bulk data on local disk; `measure` fetches them again through `lccache`.
