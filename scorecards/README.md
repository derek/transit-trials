# Deep scorecard by DIPLO version

Each DIPLO version that Transit Trials moves to gets its deep scorecard (`tools/scorecard.py --deep`) run once, in the
pull request that moves the pin. That run's numbers are kept here, one file per version, so the history is never
re-measured (Derek, 1 Dec 2026: "we just track what that score is ... These are expensive tests, so we don't want to
re-run them"). They are a record only, not shown on the website or in Strata. What each line counts: the table in
any testing-flow pull request, or `tools/scorecard.py`.

| Metric | [0.2.1](https://github.com/derek/transit-trials/actions/runs/46601362752) | [0.3.0](https://github.com/derek/transit-trials/actions/runs/46764534808) | [0.4.0](https://github.com/derek/transit-trials/actions/runs/46750216518) | [0.5.0](https://github.com/derek/transit-trials/actions/runs/46835812544) | [0.6.0](https://github.com/derek/diplo/actions/runs/47395010654) | [0.7.2](https://github.com/derek/diplo/actions/runs/47585037333) | [0.8.0](https://github.com/derek/diplo/actions/runs/47605372850) | [0.9.0](https://github.com/derek/diplo/actions/runs/47673233855) | [0.10.0](https://github.com/derek/diplo/actions/runs/47699557826) | [0.11.0](https://github.com/derek/diplo/actions/runs/47713291312) | [0.11.1](https://github.com/derek/diplo/actions/runs/47727607386) | [0.11.2](https://github.com/derek/diplo/actions/runs/47737833220) | [0.13.0](https://github.com/derek/diplo/actions/runs/47829717684) | [0.15.0](https://github.com/derek/diplo/actions/runs/47958587065) | [0.17.0](https://github.com/derek/diplo/actions/runs/48115566531) | [0.17.1](https://github.com/derek/diplo/actions/runs/48214909830) | [0.17.2](https://github.com/derek/diplo/actions/runs/48227772129) | [0.20.0](https://github.com/derek/diplo/actions/runs/48445215379) | [0.20.1](https://github.com/derek/diplo/actions/runs/48472345571) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `toi_signals_pass` | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 |
| `null_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `answer_key_planets_kept` | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| `answer_key_fps_caught` | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| `syn_planets_found` | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 |
| `syn_planets_pass` | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 | 13 |
| `syn_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `cbp_planets_pass` | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| `cbp_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `pooled_null_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `single_null_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `single_fakes_pass` | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 | 229 |
| `small_planets_kept` | 52 | 52 | 52 | 52 | 52 | 52 | 54 | 54 | 54 | 54 | 54 | 54 | 54 | 54 | 54 | 54 | 54 | 54 | 54 |
| `small_fps_caught` | 38 | 38 | 38 | 38 | 38 | 38 | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 |
| `deep_toi_found` | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 |
| `deep_toi_pass` | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 |
| `deep_null_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| `deep_inject_found` | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 | 59 |
| `deep_inject_pass` | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 51 | 52 | 52 |
| `deep_long_toi_found` | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 | 42 |
| `deep_long_toi_pass` | 25 | 25 | 25 | 25 | 25 | 25 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 26 | 26 |
| `deep_long_inject_found` | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 29 | 28 | 28 |
| `deep_long_inject_pass` | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 | 14 |
| `deep_phys_inject_found` | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 | 22 |
| `deep_phys_inject_pass` | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 | 15 |
| `deep_young_found` | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 11 |
| `deep_young_pass` | 4 | 4 | 4 | 4 | 4 | 4 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 |
| `deep_must_pass` | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| `deep_confirmed_found` | | | | | | | 18 | 18 | 18 | 18 | 18 | 18 | 18 | 18 | 18 | 18 | 18 | 19 | 19 |
| `deep_confirmed_pass` | | | | | | | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| `deep_multi_found` | | | | | | | | | | | | | | 51 | 51 | 51 | 51 | 58 | 58 |
| `deep_multi_pass` | | | | | | | | | | | | | | 34 | 34 | 34 | 34 | 38 | 38 |
| `deep_multi_weaker_pass` | | | | | | | | | | | | | | 20 | 20 | 20 | 20 | 24 | 24 |
| `deep_tests_planets_kept` | | | | | | | | | | | | | | | | | | | 19 |
| `deep_tests_fps_ruled_out` | | | | | | | | | | | | | | | | | | | 37 |

Run dates: 0.2.1 2026-12-01, 0.3.0 2026-12-02, 0.4.0 2026-12-02 (run on the 0.4 branch before release; the release changed nothing that can move a result), 0.5.0 2026-12-03 (run on the release pull request), 0.6.0 2026-12-04 (run on the release pull request), 0.7.2 2026-12-06 (run on the release pull request), 0.8.0 2026-12-06 (run on the release pull request), 0.9.0 2026-12-06 (run on the release pull request), 0.10.0 2026-12-06 (run on the release pull request), 0.11.0 2026-12-07 (run on the release pull request), 0.11.1 2026-12-07 (run on the release pull request), 0.11.2 2026-12-07 (run on the release pull request), 0.13.0 2026-12-07 (run on the release pull request), 0.15.0 2026-12-08 (run on the release pull request), 0.17.0 2026-12-09 (run on the release pull request), 0.17.1 2026-12-09 (run on the release pull request), 0.17.2 2026-12-09 (run on the release pull request), 0.20.0 2026-12-10 (run on the release pull request), 0.20.1 2026-12-10 (run on the release pull request). 0.2.1 has the same results as 0.2.0 by design (a speed-only patch).

Adding a version: copy the metrics from the pin pull request's scorecard artifact into `diplo-<version>.json` (same
fields as the files here) and add its column. Never run the scorecard only to fill this table.

## Which gates fired, and which stars flipped (since 6 Dec 2026)

The totals above stayed the same from 0.2.1 to 0.7.2, which hid whether a new gate was never reached on these stars or
was reached and changed nothing. [`tools/gate_coverage.py`](../tools/gate_coverage.py) answers that from what a
scorecard already keeps (no downloads, seconds): for each gate, how many signals it fails in each set and how many of
those it alone decides; the gates that fail nothing ("not exercised", so the scorecard cannot see a change to them);
and every row whose answer changed between two versions, both ways. Report only; it judges nothing.

- [coverage-0.8.0.md](coverage-0.8.0.md): 0.7.2 to 0.8.0. The fast tier lists the 3 answer-key rows that flipped
  (2 planets kept, 1 false positive let through, all on the flatness gate `G1_oot`); the deep tier lists 4 known planets
  kept. It also shows why 0.6 moved nothing: the mirror test (`G1_mirror`) fails 81 upside-down signals and 1 false
  positive, but never alone, so another gate always caught them too. `G1_depth` fails nothing anywhere.
- The deep scorecard covers the search and the quick gates only. The slow tests (pixels, star fit, hold-out,
  TRICERATOPS) are exercised by Trackway set v2 and the deep false-positive line, not here.
- Deep scorecards from 6 Dec 2026 also save every gate a signal did not pass (`nonpass`) and the upside-down and
  planted-fake results, so their deep-tier counts are full counts, not first-fail counts.
