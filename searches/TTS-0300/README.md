# TTS-0300: deep tests on the two near-passes from the old-discard re-runs (queue Q-0117)

**Result: both stars are ruled out. Neither TIC 30311749 (every 0.83677 days) nor TIC 375056762 (every 1.40009 days) is a lead.** Both
failed the shape tests, and the first also failed three more tests. The prediction (at best a lead, not new) was met, in the
downward direction. Run 9 Dec 2026, 4:38-5:40 PM Pacific, hourly run (follow-up slot), DIPLO 0.17.2 (newest official release,
release commit a58856ff, source PyPI), deep tests `deep_tests_v16`, no TRICERATOPS (hourly rule 5).

## What this was
[TTS-0247](../TTS-0247/) found these two old discards pass every cheap vetting test except one: NASA's automatic search (a TCE) already
logged both at the same period (`searches/TTS-0247/data/old_vs_new.csv`). This run gives them DIPLO's deeper tests
(`scripts/s11_deep.py`, copied from TTS-0246 and pointed at the newest cutoffs; light curves from the shared cache, TESS-SPOC).

**Prediction (from the intro):** at best a lead, never a new signal; any deep test that cannot be measured is unmeasured, never a pass.

## TIC 30311749, every 0.83677 d (`data/deep_30311749.jsonl`, `.log`)
- **Shape:** the dip implies a star 0.07 times the Sun's density, but the star is 0.63 (the dip allows 0.03-0.11): `stellar.density_match`
  fail. A V-shaped or large body fits better than a flat-bottomed transit (`shape.radius_ratio` fail, dchi2 -117.4).
- **LEO-Vetter:** `vet.leo` fail (false-alarm flag). **Gaia:** flagged as a non-single star (SB2) and a Gaia eclipsing binary lies within
  2 arcminutes at the same period (`gaia.eb_neighbour` fail), so a neighbour's or the star's own eclipses are likelier.
- **Pixel test:** not measured (the control was not recovered on the target; our own photometry is too weak, 3.2 times the scatter, need 5).
  The split-half hold-out saw the signal again (S/N 4.6), which only says the dip repeats, not that it is a planet.
- **Ruled out.**

## TIC 375056762, every 1.40009 d (`data/deep_375056762.jsonl`, `.log`)
- **Shape:** the dip implies a star 0.01 times the Sun's density, but the star is 0.06 (the dip allows 0.01-0.02): `stellar.density_match`
  fail. A V or large body fits better (`shape.radius_ratio` fail, dchi2 -72.3).
- **Not finished:** the pixel, LEO-Vetter, hold-out and Gaia steps were still running when the 55-minute box ended, so they are **unmeasured**.
  Two shape failures are enough to rule it out; no pass is claimed.
- **Ruled out.**

## Unlisted or known?
Both signals are NASA automatic detections (TCEs), so neither could ever be a new find. No literature look-up was run: both are ruled out.
TRICERATOPS was not run (rule 5, and neither star survives). Tier: unchanged; both stay Ruled out as candidates.

## Data sources
Light curves and stellar data from the shared cache (TESS-SPOC, TIC); Gaia flags from DIPLO's Gaia step (ESA/Heidelberg copy as DIPLO chose).
No outage hit this run. The slow step was compute, not a server.

## Hunch
Hunch: none this run.

## Suggested test improvements
None. (Speed note, not a test weakness: the deep tests took about 50 minutes for star 1 and did not finish for star 2 on one core each, longer than the 40-minute aim of an hourly run.)
