# TOI-7871.01 (TIC 279475441): re-vetting an undecided NASA candidate

*Vetting of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright. Nothing has been submitted anywhere.*

## The short version

NASA lists TOI-7871.01 as a "planet candidate" that nobody has decided on yet. It is a 0.06% dip every 2.68 days on a bright, slightly evolved F-type star 790 parsecs away. We ran every vetting test in the transit-trial process on it, and added two new ones.

**We could not settle it.** We narrowed it down to two explanations:

1. **A planet grazing the edge of the target star.** If the dip comes from something orbiting the target itself, that something is planet-mass: under about 3 Jupiter masses. The star shows no tidal "egg-shape" stretching. Its size would be about 7 to 8 Earth radii, but because it only grazes the star, the size is uncertain.
2. **Two small stars eclipsing each other, hidden in the target's glare.** They would have to be a faint, unseen companion of the target (or a background pair) within a few arcseconds of it. Their light would be diluted about 20 to 100 times. No vetting test can rule this out.

TRICERATOPS rates the second explanation more likely: a false-positive probability of 0.87 as is, or 0.84 after removing the scenarios our tests exclude. Validation needs under 0.015. That number mostly reflects how little is known about close companions of this star, not a test the dip failed.

**What would settle it:** one high-resolution image (speckle or adaptive optics) to look for a companion within 2 arcseconds, plus one or two spectra to check for a second set of lines. Nobody has taken either; ExoFOP lists no follow-up of any kind.

![summary figure](figures/TIC279475441_summary.png)

## Why this candidate

We filtered NASA's list of 5,322 undecided candidates (TFOPWG PC or APC, list fetched 2026-11-26 02:34 UTC) for these properties:

- signal-to-noise over 25
- 8 or more TESS sectors
- TESS magnitude under 12.5
- period under 30 days
- **zero** follow-up observations on ExoFOP

13 candidates passed. TOI-7871.01 had the most data: 41 sectors, because it sits near the south pole of TESS's view. It also had two red flags a vetting test can check:

- **The dip is too short.** A body crossing the middle of this 2.2-solar-radius star would take about 5.2 hours. The dip lasts about 1.8 hours.
- **Gaia saw the star wobble.** Its RUWE of 1.75 can mean a hidden companion star.

The full-text ADS search found no paper about the star.

## The tests

The last column answers a question for each test: would a blended eclipsing binary (a faint pair of stars hidden in the light) also pass it? Where the answer is "yes", passing that test is no evidence against a blend.

| Test | What we found | Result | Would a hidden eclipsing pair also pass? |
|---|---|---|---|
| Is it known already? | TOI-7871.01, found by MIT's QLP faint-star search (sectors 1-96). No other TOI, CTOI, NASA TCE or catalogued variable within 10 arcminutes at any related period. No papers. SPOC never searched it, because it is not a 2-minute target. | info | n/a |
| Real signal, two pipelines | QLP (41 sectors) and NASA's TESS-SPOC (25 sectors) both show it at about 600 ppm. Signal-to-noise 17.5 and 15.7. | pass | yes |
| Same depth over time | 520-660 ppm in each of the four observing years. | pass | yes |
| Held-out data | Sectors 97-98 are newer than the search that found it. The dip is there at the predicted time: 585 ± 77 ppm, versus 603 ± 35 before. | pass | yes |
| Odd vs even dips | 596 vs 605 ppm (QLP). If it were an eclipsing binary at twice the period, the two eclipses would have to be nearly identical. | pass | yes, if the two stars are twins |
| Secondary eclipse | None (SPOC: −7 ± 40 ppm at phase 0.5). | pass | yes: a diluted one would be too faint to see |
| LEO-Vetter | No flags on either pipeline. Sectors 97-98 alone are flagged as too weak to judge (signal-to-noise 7). | pass | yes |
| Pixels: which star dims? | The dip sits 3.6 ± 1.7 arcseconds from the target, averaged over 39 sectors. Fitting every Gaia star within 100" as the source, the target fits best. The nearest alternative (a G 18.4 star 15" away) fits worse by Δχ² 88. Controls: a fake dip placed on the target came back on the target (0.9"), and one placed on a neighbour 18.6" away came back on that neighbour (15.4", 17σ). | pass | **yes, if it is within about 2-4"** |
| Faint-neighbour limit | A source can be up to 8.05 magnitudes fainter than the target and still cause the dip. Gaia lists 32 such stars within 2 arcminutes; the pixel test excludes every one. Stars closer than about 2-4" may not be in Gaia, and the pixels cannot separate them. | pass (with a gap) | yes, inside the gap |
| Own star size | From Gaia brightness and distance: radius 2.22 ± 0.11 solar radii, density 0.19 g/cm³. This agrees with NASA's catalogue (2.21). | info | n/a |
| Shape vs star (density) | On this star the dip only fits if the body grazes the edge (impact parameter 0.97-0.98), which leaves its size poorly pinned down. The dip's shape alone allows a host star anywhere from 0.04 to 10 g/cm³. | **fail** (project rule: grazing means not called a planet from photometry alone) | yes |
| Hidden companion host | We refitted the dip as if it came from an unseen companion star of 0.1-1.2 solar masses, diluted by the target's light. Hosts of 0.3-1.2 solar masses fit as well as the target; hosts of 0.2 or less do not. | not excluded | yes |
| **New: egg-shape (ellipsoidal) test** | A star or brown dwarf orbiting this close would stretch the target and make it brighten and dim twice per orbit. A 0.08-solar-mass star would cause about 1,000 ppm. We measure 3.9 ± 7.4 ppm (SPOC) and 18.5 ± 9.8 ppm (QLP raw), which limits any companion **on the target** to under 1.9 and 3.4 Jupiter masses. A fake 200 ppm wiggle comes back at 204 and 219 ppm. | pass | yes: the pair would be elsewhere |
| **New: Gaia velocity scatter** | Gaia's 15 velocity measurements scatter by only 6.2 km/s, which excludes a companion over about 0.11 solar masses orbiting the target. | pass | yes |
| Gaia vs similar stars | RUWE 1.75 is the 84th percentile of 842 similar stars nearby. That is not unusual, so it neither proves nor rules out a companion. | info | n/a |
| TRICERATOPS | False-positive probability 0.872, 0.874 and 0.879 in three runs. After removing the scenarios our pixel, egg-shape and velocity tests exclude: 0.84. The biggest remaining scenario (61%) is an eclipsing pair bound to the target, at twice the period. | **fail** (needs < 0.015) | n/a |
| Asteroids | Not relevant: 349 repeating dips over 6 years, and the star is 80° from the ecliptic. | n/a | n/a |
| Old photographs | Not useful: the star moves only 7 milliarcseconds per year, so old plates cannot see behind it. | n/a | n/a |

## Making each test fail once

- **Pixels:** a fake dip placed on a neighbour is found on that neighbour (see the table).
- **Egg-shape test:** a fake 200 ppm wiggle is recovered in both pipelines. In `tests/test_case_tic279475441_gates.py` the gate goes red on that wiggle and on a star-mass companion, and returns "unmeasured" (never "pass") on missing or useless input.
- **Velocity gate:** returns "unmeasured" when the scatter is too large to exclude stars, or when inputs are missing.
- **LEO-Vetter:** it flagged injected odd/even differences and a secondary eclipse. An empty light curve made it crash, which we record as unmeasured. Injected V-shaped and oversized eclipses were also flagged, but partly because the real dip then sat at the wrong phase, so those two are not clean tests.

## What it all means, in plain words

The dip is real, comes from the target's direction, and repeats perfectly for six years. If it really is on the target star, it is a planet. Nothing heavier fits, because the star would visibly stretch.

The trouble is the dip's short length. A planet can only make a dip that short by skimming the very edge of the star. The other way to get it is a smaller, denser star hidden right next to the target, eclipsed by a partner. From TESS's blurry 21-arcsecond pixels, those two pictures look the same. Only a sharper telescope image, or a spectrum, can tell them apart.

So the honest status is: **still undecided, but narrowed to one question**: is there a companion star within about 2 arcseconds?

## Caveats

- The free-density transit fits disagree between pipelines. QLP prefers a low-density grazing host; SPOC is split between grazing and a dense host. Their MCMC chains ran 11-16 autocorrelation times, below the usual 50, because the grazing solutions are strongly degenerate. The profile scan in `hosts_qlp.json` is the more reliable summary.
- The ESA Gaia archive was offline (DR4 preparation). Gaia DR3 queries went to the ARI Heidelberg mirror instead.
- The peer comparison used 842 stars within 7°, not the ~5,000 the guide suggests, because a wider query timed out.
- The TRICERATOPS false-positive probability uses TESS's apertures and no imaging, so it says as much about what is unknown as about the dip.

## Files

Project folder: `discovery-tess-planets/toi-revet/TIC279475441/`

- `scripts/`: how everything was made. Run `prep.py` first; the light curves come from the shared cache.
- `data/numbers.md`: every number above, recomputed from the raw output by `rederive.py`.
- `data/provenance.json`
- `PROCESS_NOTES.md`

Verdicts table run: `2026-11-26_toi-revet-TOI7871_033eea`.

AI assistance: the selection, analysis, code and this report were produced by Claude (`claude-opus-5-5`).
