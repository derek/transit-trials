# Test changes prompted by a particular star

When a test gives an unwelcome answer on a star we care about, we look for a flaw, usually find one, and fix it. When it gives the hoped-for answer nobody looks. Each fix can be sound and the sum still bends the method toward what we expected ([method audit, finding 2](METHOD_AUDIT.md)). This page keeps the list in the open.

**Rule (AGENTS.md):** a star that prompted a change cannot be cited as passing the changed test on its own evidence. Report its result under the old and the new version side by side. New calibration files carry a `motivated_by:` line; the frozen files below were registered before the rule and are listed here instead.

| Change | Calibration / PR | Prompted by | Result before | Result after | Checked on stars that did not prompt it? |
| --- | --- | --- | --- | --- | --- |
| Shape test fails only when a large body fits better by more than 9 | `deep_tests_v2.yaml` | TIC 38699429.01 | fail or not measured, flipping between two fits (-0.0 vs +0.2) | not measured (toolkit, standard light curve) | No. The paper's separate PSF photometry rules a larger body out; that is independent of this change |
| Pixel test registers each image on all bright Gaia stars | toolkit, 26 Nov (process guide, known issues) | TIC 38699429.01 | dip placed on a star 59" away | dip on the target | Partly: a regression test plants this case, and the known-answer false positives TIC 278139343 and TIC 353875121 are still ruled out by the toolkit |
| Single-event share cut becomes max(0.3, 1.5/N) | `periodic_gates_v5.yaml`, PR #38 | every 3-transit TOI planet failing | 22-24% of settled TOI planets fail | synthetic 3-transit planets pass | Scorecard only (same 24 TOIs the fixes were developed on) |
| Flatness check measured with the transits bridged over | PR #44 | strong short-period fakes and GJ 367, GJ 806 | 36 of 60 fakes pass | 41 of 60 | Yes for false alarms on the 100-star null (0 before and after); not on known false positives |
| Starspot removal, per 7-day chunk; second spot clock | PR #41, PR #55 | TOI-2441.01, TOI-2267 | not found | found | 39 spotted-star fakes (gain 2 of 39, within chance) |
| All-data score over every period | PR #53 | TOI-7709.01 | score 4 | score 16.5 | Yes: 500-star null re-run, 0 of 559 pass |
| Starspot-echo gate, spin measured with the dips cut out | `periodic_gates_v6.yaml` | echoes on four stars in the hourly runs (TIC 219773961, 349575180, 349371056, and TIC 141411009 upside down), ultra-short-period fakes | echoes caught only by the flatness test, one by nothing | echoes rejected | Cutoffs set on the 500-star null and 24 TOIs (development data); see `searches/TTS-0036` |
| Kepler second look: depth from the dip's middle | `kepler_v2.yaml` | bright real planets flagged by v1 | most flagged | not flagged | Information only; see `searches/TTS-0050` |
<<<<<<< HEAD
| TRICERATOPS leaves out neighbours the pixel test clearly excluded (inside the tool) | `deep_tests_v7.yaml` | TIC 445886244 (TTC-0024) | FPP 0.58, NFPP 0.41 (20 runs, every neighbour in) | FPP 0.28 (range 0.22-0.33), NFPP 0 (10-run dry run, same inputs; `searches/TTS-0041/data/deep_info/445886244_triceratops_v7_dryrun_10runs_2026-11-28.json`); still far from validating | No. Can only lower FPP/NFPP; the scorecard does not run TRICERATOPS. Other cases keep their v5 scores until re-run |
=======
| One row per signal when both search scores find it (`pipeline.candidate_rows`) | audit fixes part 2 | TIC 289623211 (run-1 lead, 2.30312 d) | its passing all-data row was marked a copy of its own failing per-season row | one row, passes the cheap gates | Yes: pooled upside-down replay, 0 of 575 pass with the same rule. The star stays a lead |
| Fixed-period noise test for signals predicted in advance (added beside the whole-range null) | `prereg_null_v1.yaml` | TIC 4206066 (Duet, TOI-7930.01 and .02) | whole-range null: .02 18.8 and .01 19.9 against 21.5, both fail | fixed-period test on Sector 110 (first half, full-frame images): .02 S/N 6.2 vs 2.9 for the best of 76 fake dips, .01 13.1 vs 3.5 (300); both pass (`searches/TTS-0010/data/prereg/prereg_null.json`) | Synthetic light curves only (`tests/test_prereg_null.py`). No verdict moves until the Sector 110 2-minute light curve, which is newer than the rule, agrees |
>>>>>>> origin/main

Still to do for the rows marked "No" or "Scorecard only": score the before and after versions on settled false-positive TOIs, so the cost of each loosening is measured as well as its gain. That needs the false-positive line in the scorecard (audit finding 1).
