# Giant planets and brown dwarfs from Gaia's wobble: our frozen DR4 search plans (Searches 5 and 6)

**Update 5 Dec 2026:** the DR4 run has happened. Results for the giant-planet range are in [DR4_RESULTS.md](DR4_RESULTS.md). The text below is the plan as written on 30 Nov, before DR4 came out.

Written 30 Nov 2026, before Gaia DR4 comes out (2 Dec 2026). Nobody in the project has seen DR4 data. The cuts were
designed on Gaia DR3, where some answers are known, and are frozen in `prereg_gp_v1.yaml` (Search 5, companions
under 13 Jupiter masses) and `prereg_bd_v1.yaml` (Search 6, 13 to 80 Jupiter masses). Their SHA-256 hashes are in
`HASHES.txt`. DR4 is the real test. Anything these searches report is a *candidate* only: a "giant-planet candidate"
or a "brown dwarf candidate", never a confirmed planet, until a refereed paper says so.

## In plain words

**The idea.** Gaia measures where each star sits on the sky about 70 times over several years. A star with an unseen
partner traces a small ellipse, because both circle their shared centre. The size of that ellipse, the time for one lap
and the star's distance give the partner's *true* mass through Kepler's law. Speed measurements (radial velocities)
only give a lower limit, so this is something Gaia does that other methods can't. Gaia is most sensitive to giant
planets on 1 to 5 year orbits around nearby small stars (M dwarfs), where few such planets are known. DR4 covers
5.5 years instead of DR3's 2.8, and it publishes every single position measurement, so we can redo each fit ourselves.

**What can fool it, and the test for each (gates W0 to W6):**

| Gate | Question | Why |
|---|---|---|
| W0 | Is the orbit measured well? | Gaia's own significance of at least 5, and a precise distance |
| W1 | Is the partner in this search's mass range? | If not, the star belongs to the other search (or is a star), not a verdict |
| W1b | Is the mass known to 25%? | A vague mass can't place the partner in a class |
| W2 | Is it a known Gaia artefact? | Very stretched orbits, periods near exactly 1 year, or longer than the data are suspicious |
| W3 | Is a second star hiding? | Two similar stars barely move their shared light centre, so a pair of stars can look like a tiny wobble. We test whether the star is too bright for a single star of its colour, whether Gaia saw two sets of spectral lines, and whether any pair of ordinary stars could explain both the wobble and the brightness |
| W4 | Do Gaia's speed measurements agree? | A star circling a planet barely changes speed; one circling a star swings by km/s |
| W5 | Is a neighbour blending in? | A bright star within 2 arcseconds can fake a wobble |
| W6 | Does our own refit of the raw DR4 positions find the same orbit? | Fit from scratch, compared with 200 copies with the dates shuffled, and with each year of data left out in turn |

A missing measurement is always "unmeasured", never a pass. Tiers: Ruled out, Unconfirmed signal, Weak candidate,
Vetted. Nothing is called Vetted until 100 ordinary single stars have gone through the same refit, to measure how often
noise alone passes W6.

**Transit check (a label, not a gate).** If an orbit could be seen nearly edge-on, the partner might pass in front of
its star. The Gaia orbit predicts *when*. We search TESS light curves only inside those windows and compare with the same
search on the flipped light curve and on 200 random windows. A dip found there would go through our usual single-dip
vetting tests.

## Rehearsal on DR3 (the training set)

Run on 30 Nov 2026 on all 36,516 Gaia DR3 orbits light enough to hold a planet or brown dwarf (`rehearsal_dr3_2026-11-30/`).
DR3 has no raw positions, so W6 can't run and Weak candidate is the best any star can reach there.

- **Known answers** (`known_answers_v1.yaml`, true masses from joint Gaia and speed studies): both must-keep giant
  planets (GJ 876 b, BD-17 63 b) and all 7 must-keep brown dwarfs kept; none of the 8 known stars reached Weak
  candidate. The test passed.
- Six design changes were made while rehearsing, each because of a known star, and each is listed with its reason in
  the plans (`design_history_on_DR3`). DR4 is where they are tested.
- Star counts per tier are in `rehearsal_dr3_2026-11-30/SUMMARY.md`. The per-star lists stay in the project files:
  they are untested DR3 leads, not results.

## Files

| File | What |
|---|---|
| `prereg_gp_v1.yaml`, `prereg_bd_v1.yaml` | The frozen plans |
| `known_answers_v1.yaml` | Known planets, brown dwarfs and stars the searches must get right |
| `ms_locus_dr3_50pc.csv` | Brightness of single stars by colour (Gaia DR3 stars within 50 pc), for W3 |
| `wobble_gates.py`, `test_wobble_gates.py` | Gates W0 to W6 and the test that makes each one fail on purpose |
| `wobble_refit.py`, `test_wobble_refit.py`, `w6_selftest.json` | Our own refit (W6), using the frozen Search 4 fitter unchanged, and its self-test |
| `wobble_transits.py`, `test_wobble_transits.py` | The TESS transit-window check and its self-test |
| `dayone/dayone_wobble.py` | The release-day runner (reads the Search 4 runner in `../gaia_dr4_black_holes/dayone/`) |
| `HASHES.txt` | SHA-256 of the frozen files |
| [`DR4_RESULTS.md`](DR4_RESULTS.md), `dr4_planet_range_leads.csv` | The 25 giant-planet-range stars from the DR4 run that are not on Gaia's list: plan, method, per-star table, what is unknown |
| `dr4_run/` | The W5 v1.1 and W6 v1.1 addenda and the red-excess check plan, approved before each rerun |

These are reference copies. The working copies run from the project files (`discovery-gaia-dr4/`), whose paths the
scripts use.
