# TTS-0307: Moon prep, part 2: a fitted planet-plus-moon model, a second planet-mass guess, and the two known answers

**Status: plan and predictions written before any run (9 Dec 2026, 8:35 PM Pacific). Results are added below after the runs.**

## In plain words
[TTS-0306](../TTS-0306/README.md) showed that three cheap screens catch half of planted moons only at about 1.7 Earth radii on real
Kepler stars. Three prep steps remain before any real moon search (Derek, 9 Dec 2026: "continue the moon prep"):
1. **A real fit.** Instead of asking "is something odd?", fit a planet with a moon to the dips: the moon's tug on the planet's timing
   and the moon's own small dip together, tied to one moon orbit. Does it reach smaller moons?
2. **A second guess at planet masses.** How big a moon a planet can hold, and how far out, depends on the planet's mass, which is
   guessed from its size. How much does the answer move with another guess?
3. **The two known answers.** Run the frozen method once on Kepler-1625b and Kepler-1708b, the two published moon claims. They are
   held-out answers: looked at once, after steps 1 and 2 are fixed, never tuned on.
No real moon is searched for among the 47 stars, and no real star's own timing is judged.

## Method (fixed now)
**Stars, data, planting**: exactly as TTS-0306 (same 47 stars, same reader commit `3429330`, same generator, same clipping).

**The fit (`scripts/moonfit.py`)**. Each transit window is flattened with a straight line fitted outside the window (as the screens
do). The model is the catalogue planet plus small corrections, all solved by least squares:
- planet-only part (always allowed): depth scale, a constant time shift, a steady period error, one common dip length;
- moon part: (a) the planet's dip moved by the moon's tug, in step with the moon's position at each transit, size set by the
  moon-to-planet mass ratio (never negative); (b) the moon's own dip, on the opposite side, size set by the moon's area (never negative).
- The moon's orbit is searched on a grid: distance 0.05-0.5 of the Hill radius, orbit period allowed to be anything a planet mass
  from one third to four times the rule's guess would give (so the fit does not get the planet's true mass for free), starting
  phase 16 steps, tilt -30 to +30 degrees in 5 steps. Left out on purpose (it costs speed): the moon dip's small change in
  length from the moon's own speed, and the planet's change of impact parameter.
- Statistic: the best improvement in chi-squared over the planet-only fit, anywhere on the grid. A star needs at least 2 usable
  transits (a transit needs 80% of its cadences); fewer is **not measured**.
- Cutoff: per star, the level 1% of upside-down, moon-free fake-planet draws exceed (120 draws, epoch offsets 0.15-0.85 of the
  period). The false-alarm rate is measured **out of sample by four-fold rotation** (cutoff from three bands of offsets, checked on
  the fourth), fixing TTS-0306's weakness, where the second cutoff set was partly checked on its own setting data.
  The cheap screens are re-run on the very same draws with cutoffs set the same four-fold way, so fit and screens are compared like for like.
- Arms: A (real star, nothing planted; a star that fires is *confounded* = not measured for recovery), B (real star + moon),
  C (upside-down nulls). Arm D is dropped (TTS-0306: same as B).
- Moons planted: radius 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5 Earth radii x distance 0.10, 0.25, 0.40 Hill radius, 6 draws per cell
  per star; moons above a tenth of the planet's mass skipped.

**Second mass guess.** (i) On paper: the Otegi et al. (2020) volatile-rich rule, M = (R/0.70)^(1/0.63) Earth masses, beside the
rule used so far, M = (R/0.9)^(1/0.589), both capped at one Jupiter mass: how do the masses, the Hill zone and the biggest
allowed moon change? (ii) Measured: the whole planting repeated with every planet **three times heavier** (the real scatter of
giant-planet masses at one radius is at least that), fit and screens re-graded. The fit's period grid does not change.

**Known answers (run once, last).** Kepler-1625b (KIC 4760478; 3 Kepler transits) and Kepler-1708b (KIC 7906827; 2 Kepler transits),
planet numbers from the NASA Exoplanet Archive. For each: arm A (does the fit prefer a moon on the real Kepler data, against that
star's own upside-down null?), and arm B with the *claimed* moon planted on top (Kepler-1625b-i: about 4 Earth radii; Kepler-1708b-i:
about 2.6 Earth radii; at 0.25 Hill radius, 60 draws) to see whether a moon of the claimed size could have been seen at all in
Kepler data alone. The published Kepler-1625 evidence leans on a Hubble transit that is not in this data. The screens need 4
transits, so for both stars they are *not measured* by rule.

## PREDICTIONS (written before any run)
1. **Fit vs screens, same draws**: the fit catches more: 50% size on the clean stars at 0.25 Hill radius falls from about 1.7 to
   **1.2-1.5 Earth radii**; a one-Earth-radius moon is caught **15-35%** of the time (screens: about 7%). It still does not reach 90%
   for any moon these planets can hold. *Held up if* the fit's 50% size is at least 0.2 Earth radii smaller than the screens' on the
   same draws; *did not hold up* if it is the same or worse (the big orbit grid costs more than it buys).
2. **False alarms**: four-fold out-of-sample rate **0.5-2.5%** for the fit and for the screens.
3. **Arm A**: the fit fires on **more** stars than the screens did (5 of 36): 6-12 of the stars it can measure, because it also
   reads neighbour-planet timing as a moon. It can measure more stars than the screens (41-47 instead of 36).
4. **Heavier planets (x3)**: bigger moons become allowed, and at the same moon radius the catch rate **falls** (the tug shrinks
   with planet mass: at 1.5 Earth radii from about a third to under a quarter for the screens), while 2.5-3 Earth-radius moons
   around the heavier planets are caught **over 80%**. On paper the Otegi rule changes masses by under 30%.
5. **Known answers**: Kepler-1625b arm A does **not** fire (Kepler-only evidence was never strong); a planted 4 Earth-radius moon
   is caught **30-70%** of the time. Kepler-1708b (2 transits): arm A does not fire; a planted 2.6 Earth-radius moon is caught
   **under 40%**. Either star may come out *not measured* (too few usable transits or the reader finds no file).
A result between "held up" and "did not hold up" is *inconclusive*.

## What a result here cannot say
Nothing about whether any star has a moon. If the fit fires on Kepler-1625b or 1708b that is not a confirmation, and if it does
not, that is not a refutation: one model, Kepler data only. A Kepler-only moon signal stays capped at Weak candidate.
