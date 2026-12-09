# TIC 278956474: the 2.84-day dips are already published, as half of a second pair's 5.67-day orbit

**Result: already known. The 2.8372-day dips that TTS-0083 saw behind the 5.488-day eclipsing pair TIC 278956474 are
the second pair of a published young 2+2 quadruple system: Rowden et al. 2020 ([AJ 160, 76](https://doi.org/10.3847/1538-3881/ab9d20))
list two eclipsing pairs on this one star, P = 5.488 d and P = 5.674 d. 5.674 / 2 = 2.837 d, so our period is exactly
half the published one. Nothing here is a new find, no candidate, no case opened, nothing in any test changed.**

Run 9 December 2026 (about 8:40 PM Pacific on 8 Dec) by Claude (model `claude-sonnet-5-5`), as the hourly run for queue
file Q-0025. DIPLO 0.17.1 (release commit 0e0f71c, newest official release, source PyPI), used only for the install; this
is a look-up, so no light-curve search ran. Text written by hand (no Platform-credit draft).

## What we looked for (topic intro)
- **What:** is the second period (2.837 d, 1.6% deep) that TTS-0083 saw on TIC 278956474 a published second pair, or a neighbour's light?
- **Why:** a second eclipsing pair on one star means a four-star system; we should know it is already catalogued before anyone spends time on it.
- **How:** the scripted literature look-up (ADS, SIMBAD, VizieR, VSX), then reading the matching paper.

## Prediction and result
Prediction: a look-up would show the signal is a neighbour's light or already published, else it is unmeasured.
**Met: already published.**

## What was found (files: `literature/literature_lookup.json`, 29 of 29 look-ups answered)
- Rowden et al. 2020, "TIC 278956474: Two Close Binaries in One Young Quadruple System Identified by TESS" (abstract read
  from ADS): one pair has P = 5.488 d, the other P = 5.674 d (both eclipses grazing); outer orbit 858 days; age 10-50 million years.
- 5.674 d is twice our 2.8372 d, and TTS-0083 already noted NASA's pipeline logs about 26 detections near 2.837 d and more at
  5.674 d. A pair with equal-depth eclipses shows up at half its period, so this is the same pair.
- The star is also in VSX (ASASSN-V J064541.25-570817.1, 0.0 arcsec), the TESS eclipsing-binary list (Prsa et al. 2022) and
  the EA-type list of Shi et al. 2022. 21 papers point at the star; the Rowden et al. paper is the one that matters here.
- Not run: the pixel test and a neighbour check. They are not needed, because the published paper already places both
  pairs on this star (unresolved in Gaia, parallax 1.08 mas).

## Hunch
Hunch: none this run.

## Suggested test improvements
none. (The earlier search's literature step queued this star correctly; the check was cheap and settled it.)
