# TTS-0305: Control for H-0197: does a wider flattening window weaken ALL upside-down peaks, or mainly the one at Gaia's period?

**Result: it weakens all of them, and the Gaia-period match is not special. At a window three times wider, 15 of 21 upside-down peaks at Gaia's period vanished (71%, 95% range 50-86%), against 39 of 43 upside-down peaks elsewhere (91%, 78-96%). So the "4 of 6 gone" in [TTS-0266](../TTS-0266/README.md) does not point to anything about Gaia's period; a wider window simply removes most faint upside-down peaks. No candidate, nothing in any test changed.**

## Idea and prediction (written before the run, `hunts/queue/Q-0120.md`)
TTS-0266 saw the upside-down match at Gaia's period vanish in 4 of 6 stars with a 3x window, but had no control. Prediction: if the effect is specific to Gaia's period, the share that vanish there is clearly higher than the share elsewhere (ranges not overlapping). If not, it is a general weakening. If too few stars load, that part is unmeasured.

## Method
Stars: the 150 distinct stars in the `matches.csv` files of TTS-0169, 0170, 0172, 0173, 0174, 0175 (those with a Gaia orbit period). Each star's light curve is flipped upside down and searched (4.5-35 days, DIPLO's own search, peaks masked in turn) at three flattening settings: `auto` (DIPLO default), `win1x` (the default window given explicitly) and `win3x`. A peak counts if its score is above the frozen cut for its mode (periodic_gates_v11: semi 12.0, coherent 14.86). A peak "vanishes" at the other setting if no above-cut peak lies within 1% of its period. A peak is "at Gaia's period" if within 1% of it or of half of it. Script: `scripts/ctl.py`, output `data/ctl_0.jsonl`. DIPLO 0.20.0 (commit 4cf2446a, newest official, `hunt_diplo.py show`).

## What we found (`data/ctl_0.jsonl`)
109 of 150 stars measured; 41 have no TESS light curve in the archive or shared cache and are **unmeasured** (not counted as anything).

| Setting change | Gaia-period peaks that vanish | Other peaks that vanish |
|---|---|---|
| auto to 3x window | 15 of 21 (71%, range 50-86%) | 39 of 43 (91%, 78-96%) |
| auto to 1x window (control) | 1 of 21 (5%, 1-23%) | 4 of 43 (9%, 4-22%) |

Upside-down peaks above the cut in total: 64 at auto (21 at Gaia's period, in 26 stars), 59 at 1x, 48 at 3x (8 at Gaia's period). The explicit 1x window changes almost nothing, as in TTS-0266, so the loss comes from widening, not from giving a window. The Gaia-period peaks vanish slightly less often than other peaks (ranges overlap), the opposite of what a Gaia-specific effect predicts.

## Caveat
The stars come from slices chosen for having a match at Gaia's period (real signal), so the upside-down Gaia-period peaks here are a selected group. This sample says nothing about how many upside-down peaks a typical star has.

## Hunch follow-up
H-0266: **did not hold up**. 15 of 21 upside-down peaks at Gaia's period vanish at a 3x window (71%) against 39 of 43 elsewhere (91%); the bar was 30 points higher at Gaia's period (`data/ctl_0.jsonl`).

## Hunch
Hunch: none this run. The 4 of 6 in TTS-0266 was a general weakening of faint upside-down peaks.

## Suggested test improvements
none. (A wider window dropping most faint upside-down peaks is a hint that the null cutoff depends on the window, but this run gives no count of real planets or fakes lost, so it is a hunch at most.)
