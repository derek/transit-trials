# Searches 5-6: DR3 rehearsal summary (30 Nov 2026)

Recomputed from the run's `tiers.csv` (project files `discovery-gaia-dr4/wobble_dr3_rehearsal/dr3_run/`, run 10:20 UTC).
DR3 has no raw positions, so W6 is unmeasured for every star and Weak candidate is the ceiling. One row per star (its best solution).

**Recovery test: passed** (every must-keep kept in its own search; no known star reached Weak candidate).

| Tier | Search 5 (under 13 MJ) | Search 6 (13-80 MJ) |
|---|---|---|
| Weak candidate | 9 | 273 |
| Unconfirmed signal | 3,563 | 4,277 |
| Ruled out | 13 | 622 |
| Outside this search | 31,397 | 29,810 |

Counts include the known answers. Most Search 5 "Unconfirmed signal" stars (3,553 of 3,563) have no usable host-star mass (white dwarfs, giants, stars off the main sequence), so their companion mass, and which search they belong to, is unknown.

## Gates, for stars whose companion is in the search's mass range (W1 pass)

| Gate | Search 5: pass / fail / unmeasured | Search 6: pass / fail / unmeasured |
|---|---|---|
| W0 | 31 / 0 / 0 | 1618 / 0 / 0 |
| W1b | 31 / 0 / 0 | 1614 / 4 / 0 |
| W2 | 31 / 0 / 0 | 1618 / 0 / 0 |
| W3 | 9 / 8 / 14 | 280 / 555 / 783 |
| W4 | 12 / 5 / 14 | 269 / 148 / 1201 |
| W5 | 19 / 0 / 12 | 997 / 1 / 620 |

W5 is unmeasured where the 2-arcsecond neighbour look-up was not run (it runs only for stars that could reach Weak candidate).

## Known answers

| name | expected | published_mj | gp | bd | ok |
|---|---|---|---|---|---|
| GJ 876 b | keep gp | 2.28 | Unconfirmed signal | Outside this search | True |
| BD-17 63 b | keep gp | 5.04 | Weak candidate | Outside this search | True |
| HD 68638 A b | keep bd | 35.0 | Outside this search | Weak candidate | True |
| HD 91669 b | keep bd | 38.6 | Outside this search | Unconfirmed signal | True |
| BD-00 4475 b | keep bd | 50.5 | Outside this search | Weak candidate | True |
| Gaia-5 b | keep bd | 20.87 | Outside this search | Weak candidate | True |
| TYC 4998-437-1 b | keep bd | 28.81 | Outside this search | Weak candidate | True |
| HIP 105707 b | keep bd | 24.55 | Outside this search | Weak candidate | True |
| DENIS-P J082303.1-491201 b | keep bd | 28.5 | Unconfirmed signal | Unconfirmed signal | True |
| HD 148284 B | not candidate | 103.6 | Unconfirmed signal | Unconfirmed signal | True |
| HD 112758 B | not candidate | 258.0 | Outside this search | Outside this search | True |
| HD 164427 B | not candidate | 354.0 | Outside this search | Outside this search | True |
| HD 162020 B | not candidate | 411.0 | absent (no orbit with fM < 0.02) | absent (no orbit with fM < 0.02) | True |
| HD 3277 B | not candidate | 489.0 | absent (no orbit with fM < 0.02) | absent (no orbit with fM < 0.02) | True |
| HD 17289 B | not candidate | 540.0 | absent (no orbit with fM < 0.02) | absent (no orbit with fM < 0.02) | True |
| HD 114762 B | not candidate | nan | Outside this search | Outside this search | True |
| HD 48679 B | not candidate | nan | Outside this search | Outside this search | True |
| Gaia-4 b | info | 11.41 | Outside this search | Weak candidate | True |
| HIP 66074 b (Gaia-3 b) | info | 5.0 | Weak candidate | Outside this search | True |
| HR 810 b | info | 6.2 | Unconfirmed signal | Outside this search | True |
| HD 81040 b | info | 7.24 | Weak candidate | Outside this search | True |
| HD 111232 b | info | 7.97 | Weak candidate | Outside this search | True |
| HD 132406 b | info | 5.94 | Ruled out | Outside this search | True |
| HD 40503 b | info | nan | Weak candidate | Outside this search | True |
| HD 77065 b | info | 66.8 | Outside this search | Weak candidate | True |
| CD-46 10046 b | info | 66.2 | Outside this search | Weak candidate | True |
| HD 52756 b | info | 66.9 | Outside this search | Weak candidate | True |
| HD 5433 b | info | 69.0 | Outside this search | Weak candidate | True |
| HD 140913 B | info | 93.7 | Outside this search | Outside this search | True |
| HD 89707 B | info | 105.0 | Outside this search | Outside this search | True |
| HD 128717 b (Gaia-6 B) | info | 19.8 | Ruled out | Outside this search | True |
