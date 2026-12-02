# Ember (TTC-0007, TIC 38699429) against Gaia DR4, 2 Dec 2026

**Result: Gaia's one snapshot taken during a predicted dip is dimmer by about the right amount, and Gaia sees no hidden companion.**

- DR4 source 4676612253064169344 (same number as DR3; position and G match; the DR3-neighbourhood query timed out).
- **Frozen test N6: pass, but weak.** The 11 March 2018 09:57 UTC snapshot (0.07 h from predicted mid-dip) is
  2.87 ± 0.71% dimmer (TESS 2.4%), 4.1 times the typical scatter. Caveat: 2 of the other 99 snapshots are at least
  as faint (the star is faint, G 16.8, and its scatter has heavy tails), so one look carries little weight.
- **Astrometry:** RUWE 1.039, no orbit or non-single-star solution. No Gaia velocities (too faint).
- Verdict unchanged (Strong candidate). Zenodo: not worth an update on this alone.

Files here (copied from the project files): `ember_n6.json`, `epoch_photometry_dr4.csv`.
