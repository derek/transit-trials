# TIC 237290473 ("Waltz"): an eclipsing pair with a probable third star on a 3.6-year orbit

**Status: vetted.** A third star is the likely cause. The timing orbit is measured, and the pixel test puts the eclipses on this star. The pair has not been weighed.

* **What it is.** Two cool stars, about 1,270 light-years away, eclipse each other every 0.8324 days. TESS watched them in 25 sectors from 2019 to 2024.
* **What we found.** We timed 1,304 eclipses in the round-2 hidden-third-star search ([TTS-0059](../../searches/TTS-0059/README.md)).
  * The eclipses swing up to about 8 minutes early and late on a repeating cycle.
  * Fitted as light-travel time, the third star's orbit is 1,333 ± 6 days, with a swing of 7.69 ± 0.04 minutes and eccentricity 0.28 ([fit](../../searches/TTS-0059/data/fits/237290473.json)).
  * For a pair of 1.0–1.3 Suns, the third star weighs at least about 0.5–0.6 Suns.
* **Both eclipses move together.** The deeper and shallower eclipses shift by the same amount: an average swing of 7.8 minutes, against a 0.3-minute difference. A third star moves both the same way; a turning orbit would move them apart.
* **Noise checks.**
  * The swing is 22 times the largest of 12 fake wobbles made by copying the star's own eclipse into quiet parts of its light curve.
  * The same wobble planted in those fakes came back at full, half and quarter size (9 of 9).
* **Independent hint.** Gaia DR3 gives the star an accelerating path across the sky (RUWE 2.2).
* **Pixel test.** In all 25 sectors of TESS images, the light lost in eclipse comes from this star (1.1 ± 0.5 arcseconds off, much less than a TESS pixel). The two Gaia stars bright enough to fake the eclipses, 35 and 52 arcseconds away, fit far worse ([summary](../../searches/TTS-0059/data/pixel/pixel_summary.json)).
* **Not yet checked.** Whether the third star's light shows up in the eclipse shape.
* **Known?** As far as we found, no. That covers the scripted look-up and both north-pole timing papers (2024, 2026), checked 28 Nov 2026.
* **Next.** Gaia DR4 (December 2026) should show the 3.6-year orbit in the star's position.
