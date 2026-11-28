# Changelog

Releases are made automatically when the method changes (docs/VERSIONING.md), and the GitHub release notes
list every merged pull request. This file holds the hand-written notes for releases that need explaining in
plain words: the first one, major steps, and method changes worth a paragraph. Newest at the top.

## v1.2

**TRICERATOPS uses our pixel test.** The false-positive score no longer asks whether the dip is on a nearby star
that our pixel test has already clearly excluded (`deep_tests_v7`, `vetters.pixel_drops`). A neighbour is left out
only when the pixel test passed, fitted that star much worse than the target (Δχ² > 25) and the star is clearly the
same in Gaia and the TIC; everything else stays in, and 5 runs with every neighbour in are kept beside the score.
No cutoff changes and no verdict changes; scores can only go down. On TIC 445886244 (TTC-0024), which prompted it,
a 10-run trial gave FPP 0.28 and NFPP 0 against 0.58 and 0.41 before. Cases keep their current scores until re-run.

## v1.1

Fixes from the method audit (docs/METHOD_AUDIT.md). No existing cutoff changes and no case verdict changes.

**The scorecard now has a false-positive side.** Every change to the method is scored against a fixed set of
numbers that may not get worse. Until now those numbers mostly counted real planets kept, so a change that passed
more of everything looked like pure gain. Three kinds of line were added (`searches/TTS-0055`): an answer key of 300
settled small NASA candidates (on its development half the cheap gates keep 52 of 87 real planets and catch 38 of
69 false positives; the other half is locked for confirming changes), upside-down signals from six searches the
cutoff was not set on (0 of 575 pass), and fake planets with realistic shapes (22 of 40 found and 15 pass, against
59 and 51 of 60 for the older box-shaped fakes: the old fakes flattered the search). The table prints a 95% range
beside each count.

**One rule for copies, in real and upside-down runs alike.** `pipeline.candidate_rows` and `pipeline.null_cutoffs`
replace per-search code, so the cutoff and the candidates are always built the same way.

**A held-out check.** `holdout.split_half` (`deep_tests_v6`) fits a signal on half of its dips and looks for the
other half where they must fall. It is recorded and shown, and cannot change a verdict yet.

**A count of tries.** `docs/TRIES.md` lists every search with how many noise survivors its upside-down run allows.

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
