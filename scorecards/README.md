# Deep scorecard by DIPLO version

Each DIPLO version that Transit Trials moves to gets its deep scorecard (`tools/scorecard.py --deep`) run once, in the
pull request that moves the pin. That run's numbers are kept here, one file per version, so the history is never
re-measured (Derek, 1 Dec 2026: "we just track what that score is ... These are expensive tests, so we don't want to
re-run them"). They are a record only, not shown on the website or in Strata. What each line counts: the table in
any testing-flow pull request, or `tools/scorecard.py`.

| Metric | [0.2.1](https://github.com/derek/transit-trials/actions/runs/46601362752) | [0.3.0](https://github.com/derek/transit-trials/actions/runs/46764534808) | [0.4.0](https://github.com/derek/transit-trials/actions/runs/46750216518) | [0.5.0](https://github.com/derek/transit-trials/actions/runs/46835812544) | [0.6.0](https://github.com/derek/diplo/actions/runs/47395010654) | [0.7.2](https://github.com/derek/diplo/actions/runs/47585037333) | [0.8.0](https://github.com/derek/diplo/actions/runs/47605372850) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `toi_signals_pass` | 10 | 10 | 10 | 10 | 10 | 10 | 10 |
| `null_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `answer_key_planets_kept` | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| `answer_key_fps_caught` | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| `syn_planets_found` | 15 | 15 | 15 | 15 | 15 | 15 | 15 |
| `syn_planets_pass` | 13 | 13 | 13 | 13 | 13 | 13 | 13 |
| `syn_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `cbp_planets_pass` | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| `cbp_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `pooled_null_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `single_null_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `single_fakes_pass` | 229 | 229 | 229 | 229 | 229 | 229 | 229 |
| `small_planets_kept` | 52 | 52 | 52 | 52 | 52 | 52 | 54 |
| `small_fps_caught` | 38 | 38 | 38 | 38 | 38 | 38 | 37 |
| `deep_toi_found` | 22 | 22 | 22 | 22 | 22 | 22 | 22 |
| `deep_toi_pass` | 16 | 16 | 16 | 16 | 16 | 16 | 16 |
| `deep_null_false_alarms` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `deep_inject_found` | 59 | 59 | 59 | 59 | 59 | 59 | 59 |
| `deep_inject_pass` | 51 | 51 | 51 | 51 | 51 | 51 | 51 |
| `deep_long_toi_found` | 42 | 42 | 42 | 42 | 42 | 42 | 42 |
| `deep_long_toi_pass` | 25 | 25 | 25 | 25 | 25 | 25 | 27 |
| `deep_long_inject_found` | 29 | 29 | 29 | 29 | 29 | 29 | 29 |
| `deep_long_inject_pass` | 14 | 14 | 14 | 14 | 14 | 14 | 14 |
| `deep_phys_inject_found` | 22 | 22 | 22 | 22 | 22 | 22 | 22 |
| `deep_phys_inject_pass` | 15 | 15 | 15 | 15 | 15 | 15 | 15 |
| `deep_young_found` | 11 | 11 | 11 | 11 | 11 | 11 | 11 |
| `deep_young_pass` | 4 | 4 | 4 | 4 | 4 | 4 | 6 |
| `deep_must_pass` | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| `deep_confirmed_found` | | | | | | | 18 |
| `deep_confirmed_pass` | | | | | | | 12 |

Run dates: 0.2.1 2026-12-01, 0.3.0 2026-12-02, 0.4.0 2026-12-02 (run on the 0.4 branch before release; the release changed nothing that can move a result), 0.5.0 2026-12-03 (run on the release pull request), 0.6.0 2026-12-04 (run on the release pull request), 0.7.2 2026-12-06 (run on the release pull request), 0.8.0 2026-12-06 (run on the release pull request). 0.2.1 has the same results as 0.2.0 by design (a speed-only patch).

Adding a version: copy the metrics from the pin pull request's scorecard artifact into `diplo-<version>.json` (same
fields as the files here) and add its column. Never run the scorecard only to fill this table.
