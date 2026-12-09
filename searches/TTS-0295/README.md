# TTS-0295: H-184002, are the chance wobble fits among the faint control stars?

**Result: the hunch did not hold up.** 6 of the 7 control stars that beat their shuffles are fainter than G 11.6, but so are 58 of the other 65
(89% against 86%), and the control is 2.8 mag fainter than the 25 wobble stars, so the control is not a like-for-like brightness match.
No candidate, no verdict changes. No message to Derek is needed.

## Idea and prediction (written before the run)
Idea (from the Gaia DR4 scouting thread): of 25 stars that wobble like giant planets, the chance-sized fits are likely the faint ones, because
the control (7 of 72 ordinary stars beat their shuffles) is noisier on faint stars. Prediction (HELD UP IF, fixed 5 Dec): at least 6 of the 7
are fainter than G 11.6 AND the control's median G is within 0.5 mag of the 25's. Unmeasured = brightness missing for the control stars.

## What was done
No new data. Source: the project-folder Gaia DR4 wobble run (`/mnt/project-files/discovery-gaia-dr4/wobble/dr4_run/`), copied into `data/`:
`slow_control.jsonl` (100 control stars, 72 measured, 28 unmeasured), `control_ids_w6v11.csv` (G magnitudes), `planet_range_pass_W0_W6.csv`
(the 25). A control star "beats its shuffles" when its orbit fit improvement (`dchi2`) is above the largest of 200 shuffled copies
(`shuffle_max_dchi2`); this reproduces the 7 of 72 in `W6_CONTROL.md`. Script `scripts/s1_control_g.py`, output `data/numbers.json`
(all numbers below). DIPLO not used (no light-curve search); no archive was queried, so no outage applied.

## Numbers
- The 7 that beat their shuffles, G: 10.12, 11.73, 12.71, 13.17, 13.44, 15.15, 15.48 (median 13.17). **6 of 7 are fainter than 11.6** (the first
  condition is met), but 11.73 only just.
- The other 65 measured controls: median G 14.50, 58 of 65 fainter than 11.6. Chance of 6+ faint among 7 if the 7 were a random draw: **p = 0.83**.
  So the beaters are not fainter than the rest; their median is 1.3 mag *brighter*. With 7 stars the 95% range on any fraction is wide (6/7: 49-97%).
- Control median G (72 measured) 14.36 against 11.60 for the 25: a gap of **2.76 mag, far outside the 0.5 mag limit**. The second condition fails.
- Not measured: 28 of 100 control stars (no usable epoch astrometry), so the control says nothing about them.

## Meaning
The rule's first condition looks met only because almost the whole control is faint. The stars that beat their shuffles are not more faint than
its other stars, so the data give no sign that brightness drives the chance fits. The control being much fainter than the 25 means its 9.7%
chance rate (95% range 4.8-18.7%) may not describe the 25 stars, which is a caveat on the control, not a test change.

## Hunch
Hunch (not a finding): the control sample should be matched to the 25 in brightness (G 9-13) before its chance rate is used for them; the current
rate may be too high or too low for bright stars. Test: rerun the control on about 70 stars at G under 12 (needs a thread-sized run, `large`).

## Hunch follow-up
H-184002 (raised by the Gaia DR4 scouting thread): **did not hold up.** 6 of 7 faint (95% range 49-97%) but 58 of 65 other controls are faint too
(p = 0.83), and the control's median G is 2.76 mag from the 25's (limit 0.5). Source: `data/numbers.json`.

## Suggested test improvements
None. (The brightness mismatch above is a caveat on the control sample from one run on 7 stars: a hunch, listed above, not a test weakness.)
