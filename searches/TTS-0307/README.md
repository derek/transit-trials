# TTS-0307: Moon prep, part 2: a fitted planet-plus-moon model, a second planet-mass guess, and the two known answers

**Result (the main prediction did not clearly hold: inconclusive): the fitted planet-plus-moon model is only slightly better than the cheap screens. On the same planted moons it catches half at 1.66 Earth radii against 1.75 for the screens, and a one-Earth-radius moon 6% of the time against 2%. Heavier planets make moons harder to see at a given size, not easier. On Kepler data alone neither known answer (Kepler-1625b, Kepler-1708b) shows a moon in this fit, and for Kepler-1708b it could not have: a moon of the claimed size is caught only 8% of the time.** Runs 9 Dec 2026, 8:45-10:10 PM Pacific on this machine (about 105 minutes on 4 cores); plan committed at `9b176767` before any run. Written by Claude (`claude-fable-5-2`).

## Results (`data/`: `SUMMARY.txt`, `recovery.csv`, `thresholds.csv`, `per_star.csv`, `heldout_summary.json`, `mass_rules_on_paper.csv`)
### 1. The fit against the screens (47 stars, same planted moons, same nulls)
| At 0.25 Hill radius, 24 stars clean for both | 1.0 | 1.25 | 1.5 | 1.75 | 2.0 Earth radii |
|---|---|---|---|---|---|
| Fit caught | 6.2% (9 of 144) | 23% | 39% (35 of 90) | 56% | 58% (14 of 24) |
| Screens caught | 2.1% (3 of 144) | 13% | 33% (30 of 90) | 50% | 58% |
| Either | 8.3% | 28% | 46% | 60% | 62% |
| Stars that can hold such a moon | 24 | 19 | 15 | 8 | 4 |

- 50% size: fit **1.66**, screens **1.75**, either 1.57 Earth radii (0.40 Hill: 1.50 / 1.61; 0.10 Hill: the fit is *worse*, over 2.5 against 2.0). The gain is 0.09 Earth radii, under the 0.2 the prediction needed; the 95% ranges of the two methods overlap in every column (for example 1.5 Earth radii: 29-49% against 24-44%). Neither reaches 90% for any moon these planets can hold.
- **The fit can test more stars**: all 47 (it needs 2 usable transits, the screens 4, which leaves them 36). On its own 39 clean stars its 50% size is 1.58.
- **False alarms, out of sample (four-fold)**: fit **2.22%** (119 of 5,365; 1.9-2.6%), screens **5.07%** (204 of 4,024; 4.4-5.8%). The screens' rate is far above the 1% aim: with 120 null draws a star, four separate screen cutoffs each sit at the largest draw. So the screens' catch rates here flatter them, and the fit's small lead is real but small.
- **Arm A (nothing planted)**: the fit fires on **8 of 47** stars (K00075.01, K00139.01, K01271.01, K01574.01, K01574.02, K01783.02, K03791.02, K04367.01); the screens on 11 of 36 with these cutoffs. Those stars are confounded (neighbour planets, spots, planet shape), counted as not measured, and are **not** moon leads.
- Why the fit gains so little: the upside-down nulls already give it a typical chi-squared gain of 10 to 150 with no moon, because Kepler's slow noise is not the white noise the fit assumes. A moon has to beat that, not zero.

### 2. Second planet-mass guess
- **On paper** (`mass_rules_on_paper.csv`): the Otegi rule gives masses 6-26% higher than the rule used so far (median 18%), a Hill zone 2-8% wider, and lets 37 instead of 28 of the 47 planets hold a 1.5 Earth-radius moon. Small change.
- **Measured, every planet three times heavier**: bigger moons are allowed (39 instead of 7 planets can hold 2 Earth radii) but each is harder to see, because a heavier planet is tugged less. At 0.25 Hill radius, paired stars: 1.5 Earth radii caught 15% by the fit and 13% by the screens (rule mass: 39% and 33%); 2.0 caught 37% / 33%; 2.5 caught 62% (30 of 48, 8 stars); 3.0 caught 6 of 12 (2 stars). 50% size about **2.2-2.3 Earth radii** against 1.7. So the "how small" answer depends on the planet's mass as much as on the star: it is a mass-ratio limit. By mass ratio the two runs agree roughly: moons of 3-10% of the planet's mass are caught 25-28%, 1-3% caught 9-19%, under 1% caught under 5%.

### 3. The two known answers (run once, last, with the frozen fit; `heldout_summary.json`)
| | Kepler-1625b | Kepler-1708b |
|---|---|---|
| Usable Kepler transits | 2 (4 epochs fall in the data span; 2 pass the 80% coverage rule) | 2 |
| Screens | not measured (need 4) | not measured (need 4) |
| Fit on the real data (arm A) | chi-squared gain 9.0; cutoff 32.5; 68 of 99 nulls score higher: **does not fire** | gain 23.8; cutoff 53.8; 22 of 80 nulls score higher: **does not fire** |
| Claimed-size moon planted, realistic planet mass | 4 Earth radii, planet about 3 Jupiter masses: caught **34 of 60 (57%, 44-68%)** | 2.6 Earth radii, planet 1,462 Earth masses (archive): caught **5 of 60 (8%, 4-18%)** |
| Same moon, planet mass from the radius rule | not a moon by the mass rule (skipped) | caught 57 of 60, but only because the rule makes the planet 25 times too light, so the tug is huge: not realistic |

Read with care: for Kepler-1708b a "no" from this fit means nothing, because it would miss the claimed moon 9 times in 10 in Kepler data alone. For Kepler-1625b the fit had about an even chance and saw nothing, on 2 usable transits; the published case leans on a Hubble transit that is not in this data and is itself disputed in the literature. This is **not** a refutation of either claim, and not a confirmation. Kepler-1708b's transit epoch (not in the archive) was located from the planet's own two dips at the catalogue period (BKJD 772.17).

### Prediction check
1. Fit beats screens by 0.2 Earth radii or more: **no** (0.09; one-Earth-radius catch 6%, predicted 15-35%). Not "the same or worse" either, so *inconclusive*, leaning to "did not hold up".
2. False alarms 0.5-2.5%: fit **held** (2.2%); screens **missed** (5.1%).
3. Fit fires on 6-12 stars in arm A and measures 41-47: **held** (8; 47).
4. Heavier planets: catch rate at 1.5 Earth radii falls to under a quarter: **held**. 2.5-3 Earth radii caught over 80%: **missed** (62% and 6 of 12). Otegi under 30%: **held**.
5. Known answers: neither fires: **held**. Kepler-1625b planted moon 30-70%: **held** (57%). Kepler-1708b under 40%: **held** at the realistic mass (8%).

## What this changes
- A moon search on Kepler with this fit or these screens is limited to moons of roughly 3% or more of their planet's mass, about 1.5-2.5 Earth radii depending on the planet. Earth-size moons are out of reach with either.
- The cheap linear fit is not the answer by itself. The step that would help is a noise model for Kepler's slow wobbles (the nulls show the fit is fighting those, not photon noise), then the same test again. That is a DIPLO-sized piece of work, not done here.
- The fit's use today: it can test planets with only 2 or 3 transits, which the screens cannot.
- The known answers cannot be used as a pass/fail test of the method on Kepler data alone: one is out of reach (8%) and the other a coin flip.

## Deviations and caveats (all of them)
- Reader: the plan named commit `3429330`; the reader merged to DIPLO main during the work and main `bcaa75c` was used (the reader, generator and screens files are identical between the two).
- The fit's bounds (mass ratio at most 0.1, moon area at most a quarter of the planet's) were added while building, before any run on the 47 stars, after test fits showed it otherwise "fits" a second planet-sized dip.
- The heavy run added a 3.0 Earth-radius column (needed for prediction 4).
- Held-out step: the plan said planet numbers from the archive. The radius rule makes both claimed moons more than a tenth of their planet's mass, so the plantings use Neptune-like moon density (0.25 of Earth's) and literature planet masses (Kepler-1708b 1,462 Earth masses from the archive; Kepler-1625b about 3 Jupiter masses, approximate, from Teachey & Kipping 2018). The first held-out pass planted nothing for Kepler-1625b for that reason and was repeated with the literature mass; its arm A and nulls are the same draws in both passes and were not looked at before the repeat.
- Cutoffs rest on 120 null draws per star; the fit's per-star 1% level is close to the second-largest draw. The screens' out-of-sample false-alarm rate (5%) shows the same small-sample problem as TTS-0306.
- Fit simplifications: white noise, linear corrections around the catalogue planet, moon dip length fixed, one moon, circular orbits. Planet masses are guesses. Timing from a neighbour planet is read as a moon tug (arm A).
- No real moon was searched for or claimed. None of the 47 is in sealed set F. Kepler-1625b and Kepler-1708b were used once, as held-out answers, after the method was fixed; no setting was changed after seeing them.
- Source routes: Kepler files from archive.stsci.edu (AWS copy not needed), planet numbers from the NASA Exoplanet Archive, TIC ids from MAST. Raw per-case numbers: `data/raw_per_star.tar.gz`.

## Hunch
Hunch: none this run. (The fit's best "moon" for Kepler-1708b on the real data is 3.0 Earth radii, near the claimed 2.6, but 22 of 80 moon-free nulls score higher, so it is noise-level and not a lead.)

## Suggested test improvements
- Moon fit and screens: model Kepler's slow noise (or whiten it) before judging a chi-squared gain.
- Cutoffs: pool nulls across stars after scaling by each star's noise, so 1% means 1%.
- Take the planet template from the star's own stacked transits, so arm A fires less on shape mismatch.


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
