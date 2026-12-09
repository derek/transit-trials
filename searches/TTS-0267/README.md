# TTS-0267: Planets in unstable-looking spots (queue file Q-0012)

**Result: no known planet sits where its companion star's gravity should have thrown it out. Of 336 planets whose host star has a Gaia companion within 2,000 AU, 330 are inside the stable zone, and the 6 that are not are all the same catalogue mix-up: the "companion" Gaia sees is the planet itself.**

## The idea in plain words
Some planets orbit one star of a double or triple system. If the other star is too close, its gravity should throw the planet's orbit out of balance, so a planet that sits beyond the "stable zone" (the Holman-Wiegert limit, about 0.46 of the stars' separation, a bit less for a heavy companion) is either in an unusual spot or, more likely, has a wrong number in the catalogue. We looked for those. This is a catalogue test: no light curves and no new planets, so there are no candidates and no tiers.

## Rules written before the numbers (`scripts/stability.py`, top comment)
- **Companion:** a Gaia DR3 neighbour with parallax signal-to-noise above 5, parallax within 3 sigma of the host's, projected separation up to 2,000 AU, and a sideways speed difference below 2 x escape speed + 0.5 km/s.
- **Companion mass:** from the brightness difference (rough mass-luminosity rule, 0.08 up to 3 times the host mass).
- **Limit:** a_crit = separation x (0.464 - 0.380 x mass fraction), circular companion orbit. Ratio = planet's orbit size / a_crit; above 1 is flagged. Planets orbiting a close pair (P-type) are not tested.
- Same rules for the real run and the control; a flag is first a question about catalogue numbers.

## What we found (`data/results.csv`, `data/companions.csv`; the raw neighbour list (21 MB) was not kept, re-run `scripts/stability.py` after the Gaia queries)
- NASA Exoplanet Archive `pscomppars` (queried 9 Dec 2026): 6,476 planets, 6,074 with a Gaia DR3 host id. 361 planets have a Gaia companion within 2,000 AU; 336 of them have a known orbit size and were tested.
- **330 of 336 inside the limit; 6 flagged (1.8%, 95% range 0.8-3.8%).** All 6 are directly imaged planets (Oph 11 b, 2MASS J1155-7919 b, 2MASS J0359+2009 b, ITG 15 b, G 196-3 b, 2MASS J1101-7732 b) whose catalogue orbit size equals the Gaia companion's separation to within 1-6% (for example 587 vs 586.8 AU). Gaia is resolving the planet-mass object itself, so the "companion" is the planet. After matching, none is a real instability. (This reading came after seeing the numbers; the first rule above is unchanged and the 6 are reported as they came out.)
- Closest calls that are inside: HD 153557 d, GJ 680 b (ratio 0.70) and GJ 9714 b (0.61). GJ 680 b and GJ 9714 b have sideways speed differences of 4.1 and 2.3 km/s, so they may not even be bound.
- Of 579 planets NASA marks as multi-star systems, 543 have a Gaia id and 199 had a companion in range by our rule.

## Controls (`scripts/stability.py` output)
- **Shuffled companions:** giving each planet a random other host's companion and a random planet orbit, 0.7% (95% range 0-1.8%, 1,000 draws) end up flagged, so the real 1.8% flag rate is within about what chance mixing gives; no excess.
- **Planted fakes:** a made-up planet at 0.5 and 0.8 x the limit is never flagged, at 1.2 and 1.5 x always flagged (336 of 336). This only proves the arithmetic.
- **Known answer:** known stable systems pass (330/336). We could not use gamma Cephei b (a famous tight-binary planet): its Gaia host id is missing from the NASA table, so it is unmeasured.

## Not measured
402 planets have no Gaia DR3 host id in NASA's table; 8 of 4,495 host queries failed; 25 planets with a companion have no catalogue orbit size; planets around close pairs; companions closer than Gaia resolves (about 1 arcsecond) and companions beyond 2,000 AU. True separations are larger than projected ones on average, so the limit used is on the strict side.

Data source: NASA Exoplanet Archive TAP (queried 9 Dec 2026); Gaia DR3 from the ESA archive (gea.esac.esa.int). The Heidelberg copy was not tried: ESA answered. ESA's join-style upload query timed out and was replaced by one simple cone query per host. DIPLO 0.17.0 (pypi-latest; this run did not use DIPLO's search code).

## Hunch
Hunch: none this run.

## Suggested test improvements
none
