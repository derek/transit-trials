# Changelog

Releases are made automatically when the method changes (docs/VERSIONING.md), and the GitHub release notes
list every merged pull request. This file holds the hand-written notes for releases that need explaining in
plain words: the first one, major steps, and method changes worth a paragraph. Newest at the top.

## v1.0

The first numbered release. Everything before it had no release number; each earlier result can still be traced to
the exact code that made it through the `provenance.json` next to it (git commit) and the git history.

**How a signal is found.** The shared toolkit `tools/transit` searches TESS light curves for repeating dips at periods up to 400 days, plus single dips. Detection cutoffs come from the
same search run on upside-down copies of the same light curves (null runs), treated exactly like the real ones.

**How it is judged.** Cheap gates first (`periodic_gates_v6`, `giant_gates_v1` for giant-planet sizes,
`single_transit_gates_v2`), then the deep tests on survivors (`deep_tests_v5`): pixel-level position of the dip,
LEO-Vetter, Gaia warnings that can rule a candidate out but never hold one back, NASA's own detection lists
including the full-frame reports, and TRICERATOPS false-positive scores as the mean and range of 20 runs.
Information-only checks: Kepler/K2 light curves, LAMOST spectra, the Hipparcos-Gaia motion anomaly and the
aperture-size test.

**How it is rated.** The tier ladder of 27 Nov 2026: Strong candidate, Vetted, Weak candidate, Unconfirmed signal,
Ruled out (docs/PROCESS_GUIDE.md).

**How it is checked.** The "never get worse" scorecard (`tools/scorecard.py`, baseline
`tests/scorecard_baseline.json`): known TOIs kept, planted fake planets found, false alarms on upside-down light
curves, and the settled-TOI answer key, including the long-period lines added on 27 Nov 2026.

**Cases.** Every case starts at case version 1.0 with this release as its method version. Ember (TTC-0007) case
version 1.0 is the record Derek archived on Zenodo on 28 Nov 2026 (DOI 10.5281/zenodo.24621292); the same day it
was promoted to Strong candidate with the same numbers, which is its case version 2.0.
