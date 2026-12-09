# TTS-0266: Hunch test H-0197: does the upside-down "mirror bump" go away when the light curve is flattened with a wider window?

**Result: the bar we wrote down was met, but only just, so we call the hunch inconclusive. With a window three times wider, the upside-down match at Gaia's orbit period disappeared in 4 of the 6 stars (67%, 95% range 30-93%) while the real eclipses stayed in all 6. In the other 2 stars the upside-down match got stronger, not weaker, and we have no control showing that a wider window does not weaken every faint upside-down peak. No candidate, no case opened, nothing in any test changed.**

## The idea in plain words
Every search runs each light curve twice, once right way up and once upside down. The upside-down copy is the control, so it should find nothing. In earlier Gaia edge-on slices it still matched Gaia's orbit period in 13 stars, and in 6 stars the match sat right beside the real dip ([TTS-0197](../TTS-0197/README.md)). One explanation is that flattening the light curve (removing slow drifts) raises the light on each side of a deep dip and leaves a faint false bump. A wider flattening window follows the dip less closely, so if that is the cause, the upside-down match should fade.

## Test and bar (written before the run, `hunts/hunches/H-0197.md`)
Re-run the 6 stars (TIC 38571908, 97489285, 307361219, 198182313, 407661994, 229674420) with a wider flattening window. Held up if the upside-down match is gone in at least 4 of the 6 while the real dip stays. Details fixed before running (`scripts/widewin.py`, header): primary setting = 3 times the automatic window; a match = a peak within 1% of Gaia's period or half of it, above the frozen search cut for its mode (periodic_gates_v11: semi 12.0, coherent 14.86); the 1% window is looser than the old slices' and so makes "gone" harder, not easier. Controls: `auto` (DIPLO default, reproduces the old matches on the new DIPLO) and `win1x` (the default window given explicitly; giving a window turns off DIPLO's automatic notch cleaning, so this separates "window given" from "window widened"). Also reported: 2 times.

## What we found (`data/widewin_summary.csv`, `data/widewin.jsonl`)
Upside-down match at Gaia's period (or half), by setting:

| TIC | auto, 1x | 2x | 3x (bar) | real match at 3x |
|---|---|---|---|---|
| 38571908 | 16.7 | gone | **gone** | 619 |
| 97489285 | 21.2 | gone | **gone** | 205 |
| 307361219 | 15.3 | gone | **gone** | 218 |
| 198182313 | 24.8 | 15.6 | **gone** | 968 |
| 229674420 | 12.1 | 20.7 | still there (17.4) | 162 |
| 407661994 | 19.6 | 27.8 | still there (32.6) | 750 |

(Numbers are search scores; "gone" means no peak above the cut near that period.) At 3x the match is gone in 4 of 6 (67%, Wilson 95% range 30-93%); at 2x in 3 of 6 (50%, 19-81%). The real match stayed above its cut in all 6 stars at every window. The explicit 1x window gave exactly the same numbers as `auto` in all 6 stars (all use the running-median cleaning), so giving a window is not what changed the result. Real scores dropped moderately at 3x for 307361219 (275 to 218) and 38571908 (666 to 619) and rose for 229674420 and 407661994.

## Why only "inconclusive"
- The bar is met at its minimum (4 of 6), and the range is as wide as 30-93%. When in doubt it is not "held up".
- In 2 stars (229674420, 407661994) the upside-down match got stronger with a wider window, which a flattening-bump explanation does not predict.
- Not measured: a control. A wider window may weaken every faint upside-down peak (not just these), because it leaves more slow wiggles in the light curve and raises the noise estimate. Counting all upside-down peaks above the cut at 1x and 3x on a larger sample would show that. That is queued as a follow-up.
- The test says nothing about whether the cutoffs are too strict or too loose.

## Not measured
Only the 6 stars of the hunch, one wider window family (2x, 3x of the default). Phase of the upside-down match was not recompared here (only whether the match remains). No TRICERATOPS (not a candidate). Notch cleaning was not tried at a wider scale.

## Sources used
TESS light curves from the shared cache (`/mnt/project-files/shared-data/`, SPOC); no archive was contacted that failed, so no other-source rule applied. DIPLO 0.17.0 (release commit bbeb77b7d475a66dd27d751005e67b4a0cf7ec26, newest official, per `tools/hunt_diplo.py show`); the old matches came from the pinned 0.15.0-era runs. Written by the helper without the Platform-credit draft; numbers read from `data/widewin_summary.csv`.

## Hunch follow-up
H-0197 (from TTS-0197): **inconclusive**. At 3 times the flattening window the upside-down match is gone in 4 of 6 stars (67%, 95% range 30-93%; bar was at least 4), the real dip stays in 6 of 6, but 2 stars' upside-down match got stronger and there is no control for a general weakening of faint peaks (`data/widewin_summary.csv`).

## Hunch
If the mirror bump were only a flattening side effect, widening the window should remove it in most stars; it did in 4 of 6 and the other 2 got stronger, so it is probably partly an artefact and partly something else (for example weak real structure, or a wider window lowering all faint upside-down peaks). A test is to count all upside-down peaks above the cut at 1x and 3x on 100 or more stars: if the count drops by a similar share, the 4 of 6 is not special. This is a hunch, not a finding.

## Suggested test improvements
none from this run. (6 stars is too few to say the null cutoffs depend on the flattening window; a finding needs the larger control above.)
