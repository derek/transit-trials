# Which gates fired, and which stars flipped: DIPLO 0.7.2 -> 0.8.0

Made with `python3 tools/gate_coverage.py --cal 10 --base-cal 9 --deep 0.7.2/scorecard.json 0.8.0/scorecard.json --deep-labels 0.7.2 0.8.0` from the "deep-scorecard" artifacts of [run 47585037333](https://github.com/derek/diplo/actions/runs/47585037333) (0.7.2) and [run 47605372850](https://github.com/derek/diplo/actions/runs/47605372850) (0.8.0). Both runs predate the per-gate record, so the deep-tier counts are first-fail counts.

### Fast tier, periodic_gates_v10

Each cell: signals the gate fails (of which it alone decides) / not measured. On known planets a fail is a loss; on false positives and upside-down signals it is a catch.

| Gate | toi (24) | small_planet (87) | small_fp (69) | null (395) | pooled_null (575) |
| --- | --- | --- | --- | --- | --- |
| `G0_stat` | 0 (0) | 0 (0) | 0 (0) | 127 (1) | 11 (1) |
| `G1_depth` | 0 (0) | 0 (0) / 12 | 0 (0) / 9 | 0 (0) | 0 (0) |
| `G1_snr` | 0 (0) | 1 (1) / 12 | 0 (0) / 9 | 9 (0) | 115 (1) |
| `G1_oe` | 1 (0) | 3 (1) / 13 | 4 (3) / 10 | 1 (0) / 146 | 13 (0) / 106 |
| `G1_sec` | 0 (0) | 2 (0) / 12 | 15 (2) / 9 | 85 (0) / 1 | 182 (0) / 2 |
| `G1_oot` | 2 (1) | 8 (6) / 12 | 23 (6) / 9 | 210 (0) | 488 (16) |
| `G1_rot` | 1 (0) | 0 (0) / 12 | 1 (0) / 9 | 126 (0) | 121 (0) |
| `G1_echo` | 0 (0) | 0 (0) / 12 | 0 (0) / 9 | 46 (0) | 42 (0) |
| `G1_mirror` | 0 (0) | 0 (0) / 12 | 1 (0) / 9 | 81 (0) | 84 (0) |
| `G1_single` | 1 (1) | 4 (1) / 12 | 1 (1) / 10 | 128 (2) / 6 | 164 (3) / 63 |
| `G1b_consistency` | 0 (0) | 0 (0) / 14 | 0 (0) / 10 | 30 (0) / 105 | 101 (0) / 91 |
| `G1_seasons` | 3 (3) | 7 (3) / 12 | 12 (4) / 9 | 176 (0) / 48 | 283 (1) / 2 |
| `G2_ntr` | 0 (0) | 2 (0) / 12 | 1 (0) / 9 | 105 (1) | 87 (4) |
| `G3_size` | 0 (0) | 1 (1) / 12 | 2 (0) / 11 | 30 (0) | 49 (0) |
| `G4_dur` | 0 (0) | 0 (0) / 12 | 3 (1) / 11 | 234 (1) | 123 (0) |

Totals: toi kept 10 of 24; small_planet kept 54 of 87; small_fp let through 32 of 69; null let through 0 of 395; pooled_null let through 0 of 575.

Not exercised (fails nothing in any set here, so a change to it cannot show on this tier): `G1_depth`.

Rows whose answer changed from periodic_gates_v9 to periodic_gates_v10: 3

| Set | Row | Before | After | Gates whose outcome changed |
| --- | --- | --- | --- | --- |
| small_fp | TOI-1047.01 | caught | let through | G1_oot |
| small_planet | TOI-128.01 | lost | kept | G1_oot |
| small_planet | TOI-480.01 | lost | kept | G1_oot |

### Deep tier (real light curves, from the saved scorecard runs)

Each cell: signals the gate fails (of which it alone decides) / not measured. On known planets a fail is a loss; on false positives and upside-down signals it is a catch.

| Gate | tois (24) | long_tois (49) | hard_known (18) | long_inject (40) | phys_inject (40) |
| --- | --- | --- | --- | --- | --- |
| `G0_stat` | 1 (1) | 10 (10) | 2 (2) | 8 (8) | 4 (4) |
| `G1_oe` | 1 (1) | 0 (0) | 0 (0) | 2 (2) | 0 (0) |
| `G1_oot` | 1 (1) | 1 (1) | 0 (0) | 0 (0) | 0 (0) |
| `G1_seasons` | 3 (3) | 0 (0) | 0 (0) | 1 (1) | 2 (2) |
| `G1_sec` | 0 (0) | 1 (1) | 0 (0) | 1 (1) | 0 (0) |
| `G1_single` | 0 (0) | 3 (3) | 3 (3) | 3 (3) | 1 (1) |
| `not found` | 2 (2) | 7 (7) | 5 (5) | 11 (11) | 18 (18) |

Totals: tois kept 16 of 24; long_tois kept 27 of 49; hard_known kept 8 of 18; long_inject kept 14 of 40; phys_inject kept 15 of 40.

Not exercised (fails nothing in any set here, so a change to it cannot show on this tier): none.

Rows whose answer changed from 0.7.2 to 0.8.0: 4

| Set | Row | Before | After | Gates whose outcome changed |
| --- | --- | --- | --- | --- |
| hard_known | TOI-1726.01 | lost | kept | G1_oot |
| hard_known | TOI-200.01 | lost | kept | G1_oot |
| long_tois | TOI-5493.01 | lost | kept | G1_oot |
| long_tois | TOI-5731.01 | lost | kept | G1_oot |
