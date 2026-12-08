# TTS-0241: do Gaia's own speed measurements show a star-sized swing in the 25 giant-planet wobble stars?

**Result: no star-sized swing in any of the 25, but the test is too coarse to say much. Two stars are "flat" (nothing bigger than 1 km/s), the other 23 are unmeasured, and no star changes tier.** Gaia measures how fast each star moves toward and away from us. A star pulled by a Jupiter-sized companion swings by about 0.03 to 0.5 km/s over its orbit; a star pulled by another star swings by several km/s. Gaia's speed readings are good to 0.2 to 3 km/s each, so they can only rule out the second case, and only for some stars. Run 8 Dec 2026, Pacific morning. Gaia source: ESA TAP (`gea.esac.esa.int`, answered) for the catalogue columns and ESA's bulk files (CDN) for the per-visit speeds; the Heidelberg copy was not needed.

## Why this check
The hunt "giant planets in Gaia wobbles, plus TESS" (Derek, 8 Dec 2026) was already largely run: [Search 5](../../docs/gaia_dr4_wobble/DR4_RESULTS.md) selected every DR4 orbit of 1 to 13 Jupiter masses (1,215 Weak candidates, 25 not on Gaia's list and passing our own refit), checked each for neighbours, the known-answer recovery passed, and [TTS-0229](../TTS-0229/README.md) checked 1,424 wobble stars for TESS dips (none of the 25 has a usable transit window). What had not been used on the 25 are Gaia's per-visit speeds, which are in the bulk files ([note](../TTS-0230/README.md)). A hidden star is "the main way to fake a small wobble", so this is the cheapest new test of it.

## Rule (written before reading any speed): [RULE_WRITTEN_FIRST.md](RULE_WRITTEN_FIRST.md)
Fit the speeds at Gaia's astrometric period (a constant plus two harmonics, so stretched orbits work), compare with the largest swing a planet-like companion could make from the orbit's own size. "Star-sized swing" lowers the tier; "flat" never raises it; anything else is unmeasured. Fewer than 8 visits is unmeasured.

## Numbers ([results.csv](results.csv); script [s03_fit.py](scripts/s03_fit.py))
- 25 of 25 had 16 to 63 usable speed visits spread over 1,600 to 2,000 days.
- Star-sized swing: **0**. Flat: **2** (Gaia ids 5530262601162712064 and 3882616561177688576; fitted swing 0.06 and 0.36 km/s, well under 1 km/s). Unmeasured: **23**, because each visit's error (0.2 to 3 km/s) is bigger than the swing we would need to rule out, or too big to exclude 1 km/s.
- Two stars (5922125556008846208 and 6201508952353102464) carry a large "speeds do not agree" number in Gaia's catalogue (49 and 54). Their per-visit errors are 2 to 3 km/s and the scatter matches that, with no swing at the orbit's period, so the number reflects noisy speeds (an unusually broad-lined star), not a companion. Nothing downgraded.
- A planet would swing the star by only 0.03 to 0.5 km/s, so none of this supports a planet. It only means no star-sized swing was seen where the test could see one.

## Tiers
Unchanged: HD 121271 A (6176833914259261568) Unconfirmed signal; the other 24 Weak candidate. Nothing is a planet.

## What we do not know
- The test could not exclude a faint red-dwarf companion that nearly cancels its own pull on the light centre; a spectrograph (HARPS, CARMENES) at one or two dates would decide.
- Only the 25 of the 1,215 not on Gaia's list were checked. The speeds for the 1,190 on Gaia's list were not read.
- The bootstrap errors assume independent visits.

## Suggested test improvements
1. Add the per-visit speeds as a labelled, never-raising gate W7 to the wobble gates, for every Weak candidate (cheap: about 3 seconds a star).
2. For G 82-48 (3232591299792476672) new speeds at 1 to 2 dates would settle it (6 archival HARPS speeds from one week are too few).
