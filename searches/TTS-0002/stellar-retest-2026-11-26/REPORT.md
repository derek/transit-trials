# Re-test of our six stellar finds (26 Nov 2026)

**Short answer: all six survive.** None of the new tests killed a finding. Two of them need a caveat, and one of the four "hidden third star" cases is weaker than the others.

| Star | What we claimed | Verdict after re-test | Main caveat |
|---|---|---|---|
| TIC 53820968 | New eclipsing binary (two stars eclipsing each other), 4.99 days | **Survives** | None new. NASA's own pipeline independently points at this star |
| TIC 64143368 | New eclipsing binary, 6.62 days, slightly oval orbit | **Survives** | Gaia hints at a very close companion (under ~1"), so the eclipses could belong to either star of that close pair |
| TIC 300560295 (TYC 9179-1083-1) | Third star circling an eclipsing pair (about 6 years) | **Survives, strong** | The third star's mass can't be read off simply; needs a full gravity model |
| TIC 167208380 (EBLM J0629-67) | Third star circling an eclipsing pair | **Survives, strongest and most unusual** | Outer orbit period not pinned down |
| TIC 55369219 (HD 34001) | Third star on a 623-day orbit | **Survives, strong** | Same mass caveat as above |
| TIC 167304040 | Third star on a long orbit (about 9 years) | **Survives, but weakest** | The timing drift is real, but the orbit can't be measured yet, and Gaia shows no independent sign of a third star |

---

## What was done differently this time

The exoplanet work taught us six lessons. Each was applied here.

### 1. Is the signal on the right star? (all six)

TESS pixels are 21 arcseconds wide, so several stars share each pixel. A planet lead recently turned out to be a faint neighbour 23" away.

For each star, in 4 to 8 separate TESS sectors, we made a "difference image": the picture taken during eclipse subtracted from the picture taken outside eclipse. The light that goes missing shows where the eclipse really happens. Every Gaia star within 100" was then tested, one at a time, as the possible source.

We also used a simple rule that needs no pixels at all: **a star can't lose more light than it gives out.** If the dip takes away 4% of our star's light, any culprit must be at least 4% as bright as our star, i.e. no more than 3.5 magnitudes fainter. Fainter neighbours are ruled out no matter where they are.

| Star | Missing light comes from | Faintest possible culprit | Gaia stars bright enough within 100" | Result |
|---|---|---|---|---|
| TIC 53820968 | 0.8 ± 0.1" from the target (8 sectors) | 3.5 mag fainter | 6, all rejected | On target |
| TIC 64143368 | target (joint fit), free centroid 4.3" south | 0.9 mag fainter | 2, both rejected | On target, see note |
| TIC 300560295 | 0.9 ± 0.2" | 4.0 mag fainter | 5, all rejected | On target |
| EBLM J0629-67 | 0.4 ± 0.2" | 3.5 mag fainter | 1, rejected | On target |
| HD 34001 | 0.8 ± 0.2" | 3.1 mag fainter | none exist | On target |
| TIC 167304040 | 0.9 ± 0.1" | 2.2 mag fainter | none exist | On target |

Offsets under ~1" are the usual error of this simple method; TESS pixels are 21".

**TIC 64143368** was the riskiest, because its eclipses were first spotted in the light of a brighter neighbour (TIC 64143376, 22" away, nearly twice as bright in TESS). Fitting the target and its bright neighbours together, the target loses 1,200 to 1,700 units of light during eclipse and the neighbour loses none (its fitted share is slightly negative in every sector). The free centroid sits 4" south of the target, pulled towards a very bright hot star 35" away that takes a small share (50 to 290 units). We read that as a modelling imperfection near a very bright star, not as the source, but it is noted. Gaia also reports that it sees a double image of this star in 34% of its scans (and a slightly high RUWE of 1.46), which suggests a companion closer than about 1". If so, either star of that close pair could be the eclipsing one. That doesn't change "there is an eclipsing binary here", but it matters for any physical description.

**NASA's pipeline agrees for TIC 53820968.** NASA's own search (SPOC) flagged the 4.99-day signal not on our star but on its bright neighbour TIC 53820984, 62" away. Its own difference-image test then measured that the signal comes from 61.7 ± 2.5" and 61.4 ± 2.5" away from that neighbour: exactly where our star is. So NASA's pipeline independently pointed at our star. It never became a TESS Object of Interest.

### 2. Make every check fail on purpose (the four triples)

A third star makes eclipses arrive early, then late, then early again, because the eclipsing pair is pulled around and its light has further to travel. That is the "timing wobble". To check that our method doesn't invent wobbles, we:

- **Made fake eclipses with no wobble** (12 per star). We copied each star's own eclipse shape into its own light curve at times when nothing happens, keeping its real starspots, instrument drifts and noise. Whatever "wobble" the method then measures is produced by noise alone.
- **Hid known wobbles** in the fake eclipses (same shape as the real one, at full, half and quarter size, 9 per star) and checked the method finds them.
- **Ran pure computer noise** (3 per star): it must find nothing.

| Star | Real wobble (peak to peak) | Largest wobble from noise alone | Real ÷ noise | Hidden wobbles found? |
|---|---|---|---|---|
| TIC 300560295 | 34.8 min | 1.7 min | 20× | Yes: size within 2%, period within 5% |
| EBLM J0629-67 | 127 min | 5.9 min | 21× | Yes: size within 6%, period within 1% |
| HD 34001 | 16.0 min | 0.36 min | 47× | Yes: size within 2%, period within 0.5% |
| TIC 167304040 | 29.5 min | 1.4 min | 21× | Wobble yes; **its period and size no** (see below) |

Pure noise gave flat results in all 12 runs (at most 2.5 minutes). The cutoff we set for "real" is 5× the largest noise wobble; all four clear it by 4 to 9 times more.

**TIC 167304040's weakness.** When we hid its own best-fit wobble (38 min, 27-year orbit) in fake eclipses, the method found a wobble every time, but reported orbits from 9 to 27 years and sizes from 17 to 34 minutes. In plain words: TESS has watched it for 6.5 years, which is too short to see a full cycle, so we only see part of a curve. The bend is real; the orbit is unknown. Gaia also sees nothing unusual about this star (RUWE 1.12, no acceleration), unlike the other three. Gaia's own orbit for it (0.756 days, oval) doesn't match the 5.82-day eclipses and looks like a Gaia error.

### 3. Separating a third star from a turning orbit

An oval orbit that slowly turns also shifts eclipse times, but it pushes the two kinds of eclipse (primary and secondary) in opposite directions. A third star moves both the same way. In all three stars with both eclipses, they move together: the difference between them varies by only 0.4 to 1.2 minutes, against 16 to 35 minutes of common motion. (TIC 167304040 also shows a slow turning of its orbit on top; we separated the two.)

### 4. Star sizes from Gaia and 2MASS vs the eclipse shapes (the two binaries)

We worked out each star's temperature from its colours (Gaia and 2MASS), its total brightness from Gaia's distance, and its mass from the temperature. We then fitted the eclipses with a two-star model, which gives the star sizes as a fraction of their separation, and turned those into actual sizes with Kepler's law. If the two routes disagree, the eclipse is probably not on this star, or the stars are not what we think.

| Star | Stars | Orbit tilt | Brightness predicted from eclipse sizes | Brightness measured by Gaia | Match |
|---|---|---|---|---|---|
| TIC 53820968 | 5,950 K + 5,630 K (Sun-like) | 84°, grazing | 2.5 Suns (1.9 to 2.8) | 2.9 Suns | Yes, within ~15% |
| TIC 64143368 | 6,170 K + 5,850 K | 88.5°, e = 0.039 | 3.2 Suns | 3.3 Suns | Yes, within 3% |

For TIC 53820968 the eclipses are grazing, so the size of each star separately is uncertain (the fit trades the size ratio against extra light from other stars). Their combined size is well measured, and that is what the test uses. The eclipse fits are in `figures/ebfit_*.png`.

### 5. Cross-matching early

Searched again on 26 Nov 2026:
- **NASA ADS** (full text, abstracts, titles) under every name of each star: nothing new. EBLM J0629-67 appears only in Triaud et al. 2017 (its discovery orbit). TIC 300560295 appears in a 2024 planet-candidate list (DTARPS) and is on ExoFOP's community planet-candidate list. Neither is a claim of a third star.
- **SIMBAD:** TIC 167304040 has 19 papers. Two study its eclipse timing and orbit shape: Kim et al. 2018 classed it as having **no** detected apsidal motion or third body (using older, less precise surveys), and Tang et al. 2025 measured its orbit shape only. No third-star claim for any of the four.
- **VSX** (variable star index): none of the six listed as anything new. HD 34001 is listed with a wrong period (2.513 d, from Gaia). The 2 binaries have no entries.
- **NASA SPOC detections (TCEs),** all 133 lists, 342,199 detections: discussed above for TIC 53820968. TIC 64143368 has no NASA light curve of its own, so it couldn't have one. Not a TOI either.
- **Gaia DR3:** independent signs of a third star (an "acceleration" solution, meaning the star's motion across the sky is curving) for TIC 300560295 (RUWE 8.4), EBLM J0629-67 (RUWE 3.2) and HD 34001 (RUWE 4.3). Gaia's spectroscopic orbits confirm HD 34001's true period (3.959 d, which our earlier work had found as twice the catalogue value) and EBLM J0629-67's (18.33 d).

### 6. Headline numbers re-derived from raw output

All 116 TESS light curves were downloaded again and every eclipse was re-timed from scratch. The numbers agree with 24 Nov:

| Star | Wobble size | Outer period | Agrees with 24 Nov? |
|---|---|---|---|
| TIC 300560295 | 18.6 min | 2,217 d (6.1 yr) | Yes ("±18 min, ~6 yr") |
| EBLM J0629-67 | 127 min peak to peak | not determined | Yes ("jumps 50-110 min"); see below |
| HD 34001 | 4.9 min | 623 d | Yes (4.9 min, 623 d) |
| TIC 167304040 | 29.5 min peak to peak | not determined (≥ 6.5 yr) | Partly. "~9 yr" was over-precise |

Nothing timed out and nothing was recorded as unmeasured.

**Something we fixed along the way.** For EBLM J0629-67 the eclipses shift by up to two hours, which you can see by eye in the raw data. The original method looked for each eclipse in a fixed time window, and when an eclipse had moved far enough, the window clipped it. We changed the method so each window follows its own eclipse. The answers barely moved, but the method is now safe for big wobbles.

---

## What the numbers mean physically (one caution)

The simplest model ("the wobble is only light travel time") lets you compute the third star's minimum mass. For three of the four stars that model isn't enough on its own, because at these orbit sizes the third star's gravity also tugs the eclipse times directly, by a similar amount:

- **EBLM J0629-67:** a two-hour wobble over about a year would need a third star of over 70 Suns if it were only light travel time. That is impossible, so most of it must be gravitational tugging by a fairly close third star. The eclipses also got 30 to 50% deeper between 2020 and 2026, which means the pair's orbit is tilting. That is the classic sign of a tight triple star. Of the six, this is the most interesting object.
- **TIC 300560295:** light travel alone would need a third star of at least 1.6 Suns, which would outshine the eclipsing pair and contradict Gaia's brightness. So gravity tugging is a large part. Its eclipses also deepened from about 2% to 4% (confirmed in our own pixel images, not just NASA's light curves), again a tilting orbit.
- **HD 34001:** light travel gives a third star of at least ~1 Sun, which is plausible, but the tug effect is about as large, so treat the mass as rough.
- **TIC 167304040:** the orbit is too long for tugging to matter, but since we can't measure the orbit, there is no mass yet.

None of this argues against a third star. It means the right next step is a full gravity model of each system before quoting masses.

---

## Gaia DR4 (2 December 2026): worth checking

Yes, mainly for the triples:
- **HD 34001:** a 623-day outer orbit fits easily inside DR4's ~5.5-year span. If DR4 includes epoch positions or velocities for it, the third star's wobble should show up directly at 623 days. That would be a decisive, independent confirmation.
- **TIC 300560295** (~6-year orbit) and **EBLM J0629-67**: DR4's longer span should turn the DR3 "acceleration" into a curved path or a full orbit.
- **TIC 167304040:** DR4 is the first chance of any independent sign of a third star.
- **The two binaries:** DR4 epoch brightness and velocities could confirm the eclipses and give the stars' masses.

A short check on 2 Dec, alongside the planet's DR4 check, is worth it.

## What was not done

- No full gravity ("photodynamical") models of the triples. That is the next real step and is a bigger job.
- The all-catalogue VizieR sweep was not repeated (it was done on 24 Nov; specific catalogues were checked today).
- For TIC 64143368, the eclipse-fit uncertainty ranges came from the fit's formal errors, because the scan over sizes didn't converge. The fit itself is good (see figure).

## Files

`scripts/` (all code, including the 24 Nov timing method it builds on), `data/` (every result table), `figures/`, `PROCESS_NOTES.md` (new or changed steps, for the transit-trial guide).
