# TTS-0280: H-0198, does TESS's smaller dip on TIC 210523180 come from neighbours' light?

**Result: the hunch did not hold up, and the pixel test is still unmeasured.** After correcting for neighbour light, TESS's dip is
about 66-70% of Gaia's, outside the 30% we set beforehand. The pixel test put the best fit on the target but failed its own
check, so it counts as unmeasured. TIC 210523180 stays an **unconfirmed signal**, not a candidate.

## Idea and prediction (written before the run)
Gaia (Gaia-TROI-01239) and TESS agree on a 4.2739-day period, but Gaia's dip is 7.9 mmag (about 7.25 ppt) and TESS's is 3.3-3.5 ppt.
Prediction: TESS's big pixels mix in neighbour light, so the pixel test puts the dip on the target and the contamination-corrected TESS
depth is within 30% of Gaia's. Unmeasured if no Gaia archive answered.

## What was done
Re-ran DIPLO's deep tests (`deep_tests_v9`, TRICERATOPS off) on the same QLP curve as TTS-0198 (`scripts/s09_deep.py`, output
`data/deep_210523180_rerun.json`) on DIPLO 0.17.2 (newest official release, commit a58856ff). Gaia data: the Heidelberg and ESA archives
both answered this time (the outage in TTS-0198 is over). No data copy was swapped.
- **Pixel host test: unmeasured.** The target (Gaia 5867670077996280576) fits best of 8 candidates (others worse by 93 to 741 in chi-squared),
  over 5 sectors, but the planted control dip was not recovered on the target, so DIPLO will not call it. Aperture growth: cannot tell
  on-target from 1 pixel away (score 0.83 +- 0.24). Neighbour apertures: 8 bright neighbours excluded; 34 faint ones, none left open.
- **Corrected depth.** TIC's contamination ratio is 0.457 (`lccache.tic_info`), so the target gives 69% of the light in the aperture. TESS dip
  3.49 ppt (fit, `data/gates_v9.json`) x 1.457 = 5.08 ppt, or 3.3 x 1.457 = 4.81 ppt, against Gaia's 7.25 ppt: **70% and 66%**. A 30% window
  needs at least 5.08 ppt, so it misses narrowly with the fit depth and clearly with the rounded one. Caveat: I did not check whether QLP's
  curve already includes a crowding correction; if it does, the gap is larger.
- Unchanged from TTS-0198: star-density test fails (fit 0.79 vs star 2.49 solar; the star's size is uncertain, TIC 0.91 vs Gaia 1.62 solar
  radii), LEO-Vetter passes (MES 21.1), TRICERATOPS unmeasured (queued, rule 5).

## Hunch
Hunch: none this run. H-0198 itself is answered above; the leftover question (neighbour light explains part of the gap, Gaia's depth may also be inflated by sparse sampling) can only be settled by a pixel test whose control recovers on the target, or ground-based photometry.

## Hunch follow-up
H-0198: **did not hold up.** The pixel test did not settle the dip on the target (unmeasured), and the corrected TESS depth was 66-70% of Gaia's, outside the 30% window. Numbers above, from `data/deep_210523180_rerun.json` and `data/gates_v9.json`.

## Suggested test improvements
Pixel host control fails to recover on target for a star that is the best host on every sector (1 star, here only): hunch, noted not filed.
