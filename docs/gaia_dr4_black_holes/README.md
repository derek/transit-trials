# Black hole companions in Gaia DR4: what Gaia BH1, BH2 and BH3 teach, and our frozen search plan

Written 28 Nov 2026, before Gaia DR4 comes out (2 Dec 2026). Nobody in the project has seen DR4 data. The cuts
were designed on Gaia DR3, where the answers are known, and are frozen in `prereg_bh_v1.yaml`
(SHA-256 `8628c2bf…88afa`). DR4 is the real test. This is Search 4 of the DR4 plan
(`discovery-gaia-dr4/PLAN.md` in the project files), and these are candidates only: a heavy dark companion
found this way is a black hole *candidate*, never a confirmed black hole, until a refereed paper says so.

## In plain words

**How the three known ones were found.** Gaia measures where each star sits on the sky about 70-80 times over
several years. Most stars drift in a straight line plus a small yearly loop from Earth's own orbit. A star with a
heavy partner also traces a small ellipse of its own, because both circle their shared centre of mass. Measure
that ellipse (its size, how long one lap takes, and how far away the star is), and Kepler's law gives the
partner's mass. If the partner weighs more than any star of that brightness could, and gives off no light,
it is most likely a black hole.

| | Gaia BH1 | Gaia BH2 | Gaia BH3 |
|---|---|---|---|
| Visible star | Sun-like star | red giant | old, metal-poor giant |
| Distance | 1,560 light-years (477 pc) | 3,800 light-years (1.16 kpc) | 1,930 light-years (590 pc) |
| One lap | 185.6 days | 1,277 days (3.5 yr) | 11.6 years |
| Black hole mass | 9.6 Suns | 8.9 Suns | 33 Suns |
| How found | DR3 orbit list, 2022 | DR3 orbit list, 2023 | Gaia team, checking DR4 before release, 2024 |
| Confirmed by | ground-based speed measurements | ground-based speeds | ground-based speeds |

**What the professionals checked, and what can fool you:**

1. **Fake orbits are the main trap.** When El-Badry's team picked the six most promising heavy wobbles in DR3,
   four were bad orbit fits. Shahaf's team picked eight black hole candidates from DR3. Three of the first
   four checked turned out to be ordinary stars once their speeds were measured. Bad fits tend to look
   extreme: huge masses and very stretched orbits.
2. **A pair of stars can hide as one "dark" partner.** Two smaller stars orbiting each other weigh as much as
   one big star but give much less light. So "the partner is too faint for its mass" has to be tested against
   a pair, not just one star. For a black-hole mass, even a pair would outshine the visible star, which is
   what rules it out.
3. **Speeds must agree with the wobble.** If the star really circles something 10 times the Sun's mass, its
   speed toward and away from us must swing by tens of km/s, on the same schedule as the wobble. All three
   known black holes passed this. The impostors failed it.
4. **Don't throw away the "messy" stars.** Gaia's RUWE number (near 1 for a quiet single star) was 7.6, 9.2
   and 3.4 for BH1, BH2 and BH3. The usual "RUWE below 1.4" quality cut, which most searches use, would delete
   all three.
5. **Long orbits need long data.** BH3's 11.6-year lap was too long for DR3's 34 months, so DR3 had no orbit for
   it, only hints. It had a large RUWE, a speed that changed by 42 km/s between visits, and an unusual speed of
   -333 km/s. DR4's 5.5 years are enough.
6. **Star masses from Gaia's own tables can be off for giants.** DR3 put BH2's giant at 2.6 Suns. The measured
   value is 1.07. So wherever a star mass matters we use the lowest it could be, which can only make a claim
   harder to pass.

**What to expect from DR4.** BH1 and BH2 should reappear with better orbits, and BH3 should appear in the
published orbit list for the first time. Experts expect more. The Gaia team calls BH3 a "teaser" for DR4. Its
preliminary list (bright stars only) had no other orbit above 20 Sun masses, though, so new ones will probably
be lighter, fainter or both. Professional teams will search DR4 on day one too. Our chance of being first is
real but small. What we add is a search written down publicly before the data, with every rejection shown.

## The search (frozen in `prereg_bh_v1.yaml`, code `bh_gates.py`)

Input: every DR4 astrometric orbit with an implied dark mass above 0.3 Suns. Gates (each gives pass, fail or
*unmeasured*, and an unmeasured gate never lets a star through):

| Gate | Plain question | Rule |
|---|---|---|
| GB0 | Is the orbit measured well? | Halbwachs et al. 2022 precision cuts + significance ≥ 10 |
| GB1 | Must the partner weigh > 3 Suns? | lower 2σ bound of the mass function > 3 Msun (needs no star mass; a glowing partner only makes it heavier) |
| GB2 | Does it look like a known kind of bad fit? | eccentricity ≤ 0.90; period not within 5% of one year |
| GB3 | Could a pair of ordinary stars hide that mass? | such a pair would be ≥ 2× the visible star's light |
| GB4 | Do Gaia's speeds swing as much as the wobble says? | observed swing ≥ 0.5× predicted (epoch speeds) or ≥ 0.3× (summary only) |
| GB5 | Does our own fit, from scratch, agree? | own fit of DR4 epoch positions from random starting periods; beats 200 time-shuffled copies; survives leaving out each year |
| GB6 | Is a neighbour star spoiling the positions? | no source within 2" brighter than G+4; ipd_frac_multi_peak ≤ 10 |

No RUWE cut (lesson 4). The upside-down run here is GB5's time-shuffled copies, run the same way on survivors
and on 300 ordinary binaries. Survivors then get the expensive checks: a single-star fit to Gaia's XP spectrum
and UV archives (a hidden hot star shows up blue), X-ray archives, the TESS light curve (any eclipse means a
glowing partner), and the literature. The highest tier this search can give is **Vetted**. Anything further
needs spectra from a professional team, through `docs/SHARING.md` and only with Derek's go-ahead.

**Recovery test (must come out right on DR4, or the search stops):** BH1, BH2 and BH3 must pass GB0-GB3 and GB6.
BH2's DR4 period must be within 3σ of the 1,276.7 days measured from the ground (DR3 said 1,352 ± 45). Five known
impostors must be ruled out or have no DR4 orbit: the three Shahaf candidates ruled out by speeds, and two DR3
orbits implying 112-121 Sun masses.

## DR3 rehearsal (`known_answers_dr3.csv`)

Data: ARI Heidelberg Gaia DR3 TAP, 28 Nov 2026. 1,902 of DR3's 169,227 astrometric orbits imply a dark mass
above 0.3 Suns. Results:

- **7 of 7 known answers come out right.** BH1 and BH2 pass every gate DR3 can measure. They reach "Weak candidate",
  because DR3 has no epoch positions for GB5. All 5 impostors are ruled out, and the 3 that speed measurements
  rejected also fail GB4 here (observed swing 0.12-0.13× predicted, or fail GB0/GB1 first).
- **Only BH1 and BH2** of the 1,902 pass GB0-GB2. So on DR3, the cuts find the two real black holes and nothing else.
- Two draft rules were changed while designing on DR3, before freezing. Both changes are recorded in the YAML:
  a half-year period cut would have ruled out BH1 (185.6 d), and a four-star light test would have ruled out
  BH2's bright giant. These are design choices made on the training set. Nothing in DR4 was seen.
- The fail-closed self-test (`test_bh_gates.py`: every gate goes red on purpose, 41 missing-input cases all
  *unmeasured*) caught two real bugs before freezing. A missing period error was being treated as zero, and a
  NaN neighbour flag passed.

The working copies are in the project files: gates and test in `discovery-gaia-dr4/scripts/`, everything else in
`discovery-gaia-dr4/blackholes/` (rehearsal inputs, scripts and `HASHES.txt`). The copies here are identical
(same hashes) and are what fixes the date publicly. The test's import path points at the project-files copy.

## Addendum, 28 Nov 2026 (`prereg_bh_v1_addendum.yaml`, search TTS-0064)

Added before DR4, as the plan allowed; no cut or gate was changed.

- **32 more known answers.** One bad orbit from the Gaia BH1 paper's appendix E (the other three of its four are
  already in v1), 10 orbits that El-Badry et al. 2024 showed were wrong with speed measurements, and their 21
  neutron-star candidates (partners of 1.3-1.9 Suns, incl. Gaia NS1). On DR3 numbers **32 of 32 come out right**:
  all fail GB1, so none reaches the black hole list (`known_answers_addendum_dr3.csv`). 39 of 39 in all.
- **An expectation that was wrong.** v1 expected the neutron-star candidates on the 1-3 Sun "mass gap" list. None
  of the 21 is there: the list uses the lowest dark mass the wobble allows (the mass function, 0.07-0.92 Suns for
  these), which for a Sun-like visible star is far below the partner's true mass. The list is information only, so
  the search is unchanged; a better list needs a v2 file and Derek's look.
- **GB5 code** (`bh_gb5.py`, self-test `test_bh_gb5.py`): our own orbit fit of DR4's per-transit along-scan
  positions (`epoch_astrometry`, draft data model section 3.1), started from a periodogram and 20 random periods,
  never from the Gaia team's answer, with 200 time-shuffled copies and a leave-one-year-out check. Self-test on fake
  data: see `searches/TTS-0064/README.md`.
- Test names `bh.GB0`-`bh.GB6` are registered (`tools/verdicts/tests.csv`); the DR3 rehearsal of all 39 is in the
  verdicts table (run `2026-11-28_gaia-dr3-bh-rehearsal_c241da`).

## Day one, 30 Nov 2026 (`dayone/`, `zenodo_template/`)

Prepared two days before release; **no cut, gate or known answer changed** (the frozen files' hashes are checked
every time the runner starts).

- **Order.** ESA releases DR4 on 2 Dec at about 11:00 UTC (3 AM Pacific). Search 4 needs only the orbit table,
  filtered at the archive, so it runs first, before any big light-curve download (`dayone/DAY_ONE.md`).
- **Runner** (`dayone/dayone_bh.py`): orbit table, then the cheap gates GB0-GB2 on every orbit, then extra facts
  (brightness, FLAME star mass, speed summary, neighbours within 2") only for what is left, then the recovery test,
  then tiers. A new star at Weak candidate or better raises an `ALERT` line at once, after the recovery test has
  passed; a failed recovery test stops the search, as the plan says. It also labels each survivor with whether the
  Gaia team's own DR4 black-hole table (`bh_two_body_orbit`, new in DR4) already lists it.
- **DR4 table layout** (draft data model, June 2026): star facts are in `all_source_astrometry`,
  `all_source_photometry`, `all_source_rvs` and `ap_xp` (FLAME), not in `gaia_source` and
  `astrophysical_parameters` as in DR3. The plan's wording "joined to gaia_source and astrophysical_parameters"
  is read as "the same columns, wherever DR4 keeps them"; no column or cut changed.
- **Rehearsal on live DR3 data** (`dayone/rehearsal_dr3_2026-11-30/`): 21 seconds end to end from Heidelberg;
  all 39 known answers come out as in the 28 Nov rehearsal (same gate results star by star, same mass bounds to
  the last digit); only BH1 and BH2 survive among 1,902 heavy orbits.
- **Rehearsal on DR4-shaped stand-in data** (`dayone/make_standin.py`, DR4 table and column names, new DR4 ids
  through `dr3_neighbourhood`, BH3 added, three planted fakes): 13 of 13 checks right, including one alert for the
  clean fake, none for the fake with a bright neighbour or the one without a star mass, a stop when BH1 is missing,
  an outage when the table is missing, and our GB5 refit reading DR4-format epoch astrometry (period 421 ± 1 d vs
  420 planted).
- **Timing.** GB5 takes about 2.7 minutes per star on 4 cores (measured). The plan's 300-orbit control therefore
  needs about 13 hours on one machine; `gb5 --shard K/N` splits it across parallel sessions.
- **Zenodo template** (`zenodo_template/`): fills a draft record from a run folder for a Vetted candidate; nothing is
  uploaded by a helper (the project lead uploads).

## Sources

- El-Badry et al. 2023, MNRAS 518, 1057, "A Sun-like star orbiting a black hole" (Gaia BH1), arXiv:2209.06833
- El-Badry et al. 2023, MNRAS 521, 4323, "A red giant orbiting a black hole" (Gaia BH2), arXiv:2302.07880
- Gaia Collaboration, Panuzzo et al. 2024, A&A 686, L2, "Discovery of a dormant 33 solar-mass black hole in pre-release Gaia astrometry" (Gaia BH3)
- Shahaf et al. 2023, MNRAS 518, 2991, "Triage of the Gaia DR3 astrometric orbits. I.", arXiv:2209.00828
- Halbwachs et al. 2023, A&A 674, A9 (Gaia DR3 astrometric binary processing; the precision cuts, often cited as Halbwachs et al. 2022)
- El-Badry et al. 2024, OJAp 7, 58, "A population of neutron star candidates in wide orbits from Gaia astrometry", arXiv:2405.00089
