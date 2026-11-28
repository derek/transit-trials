# TTS-0064: Getting the Gaia DR4 black hole search ready (impostor lists, test names, our own orbit fit)

Hourly run, 28 Nov 2026 (ledger: Gaia focus A6). **Preparation, not a search: no new star was searched.**
This finishes the setup for Search 4, the hunt for black holes in Gaia DR4 (plan frozen in
[`docs/gaia_dr4_black_holes/prereg_bh_v1.yaml`](../../docs/gaia_dr4_black_holes/prereg_bh_v1.yaml)), before DR4
comes out on 2 Dec 2026. The additions are frozen in
[`prereg_bh_v1_addendum.yaml`](../../docs/gaia_dr4_black_holes/prereg_bh_v1_addendum.yaml) (hashes in the project
files, `discovery-gaia-dr4/blackholes/HASHES.txt`). Nothing can be added after 2 Dec 12:00 UTC.

## Results in plain words

**1. More "fakes" the search has to reject.** The plan already listed 5 stars whose Gaia orbits once looked like a
black hole but turned out not to be. We added 32 more from two papers by El-Badry's team:

| Group | Stars | Source | DR3 rehearsal |
|---|---|---|---|
| Bad orbit, looked like a black hole | 1 new (the other 3 of the 4 were already listed) | Gaia BH1 paper, arXiv:2209.06833, appendix E | ruled out (fails GB0 and GB1) |
| Bad orbits caught by speed measurements | 10 | arXiv:2405.00089, appendix A | 10 of 10 ruled out (all fail GB1) |
| Real neutron-star candidates (partners of 1.3-1.9 Suns) | 21, incl. Gaia NS1 | arXiv:2405.00089, table 1 | 21 of 21 kept off the black hole list (all fail GB1) |

So 32 of 32 come out right on Gaia DR3 numbers, using the frozen gates unchanged
(`scripts/rehearse_addendum.py` -> `data/known_answers_addendum_dr3.csv`). Together with the plan's original 7
known answers, the black hole list rehearsal is now 39 of 39 right.

**One expectation in the plan was wrong, and we say so instead of changing it.** The plan said the neutron-star
candidates "should land in the 1-3 Sun mass gap list". None of the 21 do. The gap list uses the *lowest
possible* dark mass Gaia's wobble allows (the mass function), and for a neutron star next to a Sun-like star that
number is only about 0.3-0.9 Suns, far below the partner's real mass. The gap list is information only (it can't
let anything through), so nothing in the search changes. A better gap list would need a new plan version and
Derek's look.

**2. Test names and rehearsal results recorded.** The seven gate names `bh.GB0` ... `bh.GB6` are now in the shared
test list (`tools/verdicts/tests.csv` and the shared copy). The DR3 rehearsal of all 39 known answers is in the
verdicts table: run `2026-11-28_gaia-dr3-bh-rehearsal_c241da`, 312 rows (`scripts/write_verdicts.py`).

**3. Our own orbit fit (gate GB5), written and self-tested on fake data.** DR4 publishes, for the first time, every
single position Gaia measured for each star. GB5 refits the orbit from those positions ourselves, starting from
scratch (never from the Gaia team's answer), and asks: do we get the same period, is the dark mass still above
3 Suns, does the orbit beat 200 copies where the measurement times are shuffled, and does it survive dropping each
calendar year? Code: `scripts/bh_gb5.py`; self-test: `scripts/test_bh_gb5.py`, which uses ESA's forecast of when
Gaia looked at a real star (from TTS-0062) cut at DR4's end date, with made-up scan directions. The self-test
result is in `data/gb5_selftest.json` and below.

**Self-test: passed (3 of 3 as required).** 78 Gaia looks (one real star's forecast, cut at DR4's end):

| Fake data | GB5 | Our period | Dark-mass bound (lowest, 2 sigma) | Orbit improvement vs best of 200 shuffled copies |
|---|---|---|---|---|
| Planted BH1-like orbit (185.6 d, mass function 15.5 Suns) | **pass** (must pass) | 185.95 +- 0.23 d | 5.3 Suns; 3.6 with the worst year left out | 5,362 vs 2,152 |
| Same star, measurement times shuffled | **fail** (must fail) | 11.4 d | (meaningless) | 1,433 vs 1,964 |
| Single star, no orbit | **fail** (must fail) | 9.8 d | 3.3 Suns, 0.10 with a year left out | 17 vs 27 |

What this does and doesn't show, honestly:
- It is one planted orbit, not a recovery rate. The fit came out with a stretched-orbit answer (eccentricity 0.60
  vs 0.45 planted, mass function 27 vs 15.5), and the worst leave-one-year-out bound (3.6) is only just above the
  3-Sun cut. So GB5 is strict for a BH1-like star at this noise; how many real black holes it would keep needs a
  proper planted-orbit test (queued in the ledger).
- The no-orbit star shows why the shuffled copies matter: noise alone produced a 9.8-day, very stretched
  (eccentricity 0.98) "orbit" with a dark-mass bound of 3.3 Suns. The shuffled copies, the year-by-year check, the
  period check and GB2 (eccentricity at most 0.90) each reject it.
- The scan directions and the yearly parallax pattern in the fake data are made up, not Gaia's real ones.

## Files
- `scripts/rehearse_addendum.py`, `data/known_answers_addendum_dr3.csv`: DR3 rehearsal of the 32 added stars.
- `scripts/write_verdicts.py`: writes the rehearsal rows to the verdicts table.
- `scripts/bh_gb5.py`, `scripts/test_bh_gb5.py`, `data/gb5_selftest.json`: GB5 code and its go-red self-test.
- Inputs (project files): `discovery-gaia-dr4/blackholes/dr3_rehearsal/dr3_orbits_fM_gt_0.3_scored.csv`
  (1,902 DR3 orbits, from the earlier rehearsal), `discovery-gaia-dr4/dl/dm.txt` (draft DR4 data model,
  section 3.1 epoch_astrometry), arXiv source files of 2209.06833 and 2405.00089 (fetched 28 Nov 2026).
