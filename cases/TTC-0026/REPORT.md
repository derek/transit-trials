# TIC 237290473 ("Waltz"): an eclipsing pair with a probable third star on a 3.6-year orbit

**Status: vetted.** A third star is the likely cause. Its orbit, fitted to every eclipse time, is 3.66 years, and Gaia's curved path agrees with it; the pixel test puts the eclipses on this star. The pair has not been weighed.

* **What it is.** Two cool stars, about 1,270 light-years away, eclipse each other every 0.8324 days. TESS watched them in 25 sectors from 2019 to 2024.
* **What we found.** We timed 1,304 eclipses in the round-2 hidden-third-star search ([TTS-0060](../../searches/TTS-0060/README.md)).
  * The eclipses swing up to about 8 minutes early and late on a repeating cycle.
  * The search's first light-travel fit gave an orbit of 1,333 ± 6 days, with a swing of 7.69 ± 0.04 minutes and eccentricity 0.28 ([fit](../../searches/TTS-0060/data/fits/237290473.json)).
  * For a pair of 1.0–1.3 Suns, the third star weighs at least about 0.5–0.6 Suns.
* **Both eclipses move together.** The deeper and shallower eclipses shift by the same amount: an average swing of 7.8 minutes, against a 0.3-minute difference. A third star moves both the same way; a turning orbit would move them apart.
* **Noise checks.**
  * The swing is 22 times the largest of 12 fake wobbles made by copying the star's own eclipse into quiet parts of its light curve.
  * The same wobble planted in those fakes came back at full, half and quarter size (9 of 9).
* **Independent hint.** Gaia DR3 gives the star an accelerating path across the sky (RUWE 2.2).
* **Pixel test.** In all 25 sectors of TESS images, the light lost in eclipse comes from this star (1.1 ± 0.5 arcseconds off, much less than a TESS pixel). The two Gaia stars bright enough to fake the eclipses, 35 and 52 arcseconds away, fit far worse ([summary](../../searches/TTS-0060/data/pixel/pixel_summary.json)).
* **Full orbit (29 Nov 2026).** We re-timed all 1,262 eclipses from 2020 to 2024 and fitted the third star's orbit ([orbit model](orbit-model/README.md)).
  * The orbit takes 1,338 days (3.66 years, give or take about 9 days) and is slightly oval (eccentricity about 0.3).
  * The third star weighs at least 0.50 to 0.61 Suns, depending on the pair's unmeasured mass.
  * It last passed closest to the pair in June 2023 and will again in February 2027.
* **Gaia agrees, and says the third star shines.** Re-making Gaia's curved path from this orbit, at the moments Gaia actually looked, gives about the curve Gaia measured if the third star is an ordinary small star. A dark third star, such as a white dwarf, would curve the path about twice as much.
* **A miss, reported.** A fit using only the eclipses before mid-2023 chose a different, shorter orbit and got the 2024 eclipses wrong by about 25 minutes. Those early data show only one peak of the cycle; the 2024 peak is what pins the orbit. So the orbit's error ranges may be too narrow, and Gaia DR4 is the real test.
* **Third star's light.** The eclipse shape can't tell whether the third star adds light: fits with none and with half the light are equally good.
* **Known?** As far as we found, no. That covers the scripted look-up and both north-pole timing papers (2024, 2026), checked 28 Nov 2026.
* **Forecast for Gaia DR4, written before its release on 2 Dec 2026.** The star's light centre should trace a loop 0.7 to 1.3 thousandths of an arcsecond across (half its long axis), repeating every 1,329 to 1,347 days. A loop of about 2.4 would mean a dark third star.
