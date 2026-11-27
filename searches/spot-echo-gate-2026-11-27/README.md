# Starspot-echo test (gate G1_echo, periodic_gates_v6)

**In plain words.** A star with dark spots dims a little every time it turns. Because the pattern repeats every
turn, folding its light curve at 3, 7 or 13 turns lines the spot dimming up on top of itself, and the search
sees a repeating "transit" that isn't there. These fakes are *starspot echoes*. The old spin check
(G1_rot) only looked at the spin itself, twice it and half of it. The new check, G1_echo, also rejects a signal
whose period is 3 to 25 turns, or a third or a quarter of a turn, to within 0.05%. Until now the echoes were only
caught by the flatness test (G1_oot), so this check has to be in place before that test can be loosened.

A second fix goes with it. The spin is now measured with the candidate's own dips cut out. Before, a planet on
an orbit under a day dimmed the star so often that its dips were taken for the spin, and G1_rot threw the
planet out as "just the star turning".

## Evidence that echoes are real (hourly runs, `hourly-searches/LEDGER.md`)

| Star | Spin (d) | Signals at | Caught by |
| --- | --- | --- | --- |
| TIC 219773961 | 0.15909 | 4, 7, 11, 13 × spin | G1_oot only (11× and 13× failed nothing else) |
| TIC 349575180 | 0.13452 | 5, 6, 13 × spin | G1_oot |
| TIC 349371056 | 0.4127 | 3, 8 × spin | G1_oot |
| TIC 141411009 (upside down) | 0.5303 | 7 × spin | nothing: passed every gate and raised a slice's cutoff |

## How the cutoffs were chosen (`scripts/calibrate.py`, output `data/calibration.json`)

Development data only: the frozen records of the 500-star upside-down null and the 24-TOI check
(`searches/toolkit-validation-2026-11-26/data/`), measured before this change.

- In the upside-down null, 17 signals failed **only** the flatness test. All 17 sit at 11, 13, 17 or 19 times
  a strong spin (spin power 0.27-0.73), each within 0.01% of the exact multiple. Every tolerance tried
  (0.02%-0.2%) catches all 17.
- No known TOI signal that passes the quality gates is hit at any tolerance tried. Two TOI records sit at
  exact multiples of a weak "spin" (TIC 220479565 at 5×, TIC 160162137 at 17×, power under 0.01): that spin is
  the planet's own dips seen by the spin search, and the power cutoff of 0.05 leaves them alone.
- Cost to real planets: a planet at a random period between 1 and 30 days lands inside an echo window by chance
  0.24% of the time across the 142 null stars that had signals to vet, and 0.53% on the 64 clearly spotted ones.
  A wider window or more multiples costs more (0.1% and 30 multiples: 1.2% on spotted stars) and catches no extra
  echo here, so the frozen values are a tolerance of 0.05% and multiples up to 25.
- TOI-2267 c orbits in about 5.02 turns of its star (0.5% away from 5), outside the window, as it must be.

## Orbits under a day (`scripts/usp_spin_check.py`, `scripts/usp_null_replay.py`)

The ultra-short-period search (USP slice 1) found 47 of 60 planted planets, and 13 of them were first rejected
by G1_rot. Planting the same 13 fakes in the same real light curves again:

- Spin measured the old way (all data): all 13 fail G1_rot, each at a "spin" equal to its own orbit.
- Spin measured with the dips cut out: 0 fail G1_rot, 0 fail G1_echo (`data/usp_spin_check.json`).

The upside-down side: re-measuring the spin the new way on all 415 upside-down USP signals, nothing passes every
gate, with the old gates or the new (`data/usp_null_replay.json`). If the flatness test were switched off, 19
would get through with the old gates and 17 with the new; G1_echo is the first failure for 4 of them.

**Known limit, for whoever loosens the flatness test next.** One upside-down star, TIC 35055332, has a real
0.20-day spin. Its signal sits at the spin itself, and cutting out "transit" windows that cover a fifth of each
turn weakens the spin's measured power from above 0.05 to 0.046, so it now slips past G1_rot. Today the
flatness test catches it. Before loosening that test, add a spin check that doesn't cut out windows that wide.

## Validation scorecard (deep tier, `tools/scorecard.py --deep`)

Run on this branch 27 Nov (4 cores, ~70 min; real light curves through lccache, nothing unmeasured).

| Metric | Before (baseline) | After |
| --- | --- | --- |
| Known TOIs found again (of 24) | 22 | 22 |
| Known TOIs found and passing every gate | 16 | 16 |
| Upside-down false alarms (100 real stars) | 0 | 0 |
| Planted fakes found (of 60) | 59 | 59 |
| Planted fakes found and passing every gate | 42 | **51** |
| Fast tier (replays, synthetic, answer key) | all same | all same |

Why 9 more planted planets pass (`scripts/scorecard_inject_spin.py`, `data/scorecard_inject_spin.json`): with
the spin measured the old way, 10 of the 60 fakes failed G1_rot because their own dips were taken for the spin;
measured with the dips cut out, 1 does. The new echo gate rejects none of the 60.

## Files

- `scripts/calibrate.py`: tolerance and range study; `data/calibration.json`.
- `scripts/usp_spin_check.py`, `scripts/usp_null_replay.py`: the sub-day checks; `data/usp_*.json`.
- Code: `tools/gates.py` (`echo_match`, gate `G1_echo`), `tools/transit/vet.py` (`rotation(L, mask=...)`),
  cutoffs in `calibration/periodic_gates_v6.yaml`; tests in `tests/test_gates_go_red.py` and
  `tests/test_toolkit_search.py`.
