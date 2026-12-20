# HD 160861 (TIC 233193944, "HD 160861"): a bright, known binary whose eclipses reveal a third star

**Status: vetted.** A third star is the likely cause, and the pixel test puts the eclipses on this star. Its orbit, fitted to every eclipse time, is very oval and about 8.7 years long; Gaia's curved path prefers about 7.5 years.

* **What it is.** HD 160861 is an F5 star about 340 light-years away (V = 8.1). A 1976 study measured its 2.506-day spectroscopic orbit; TESS shows that the partner also eclipses it.
* **What we found.** We timed 481 eclipses over 2019–2024 in the round-2 hidden-third-star search ([TTS-0060](../../searches/TTS-0060/README.md)).
  * Against a fixed schedule they drift from about 5 minutes late to 5 minutes early and back.
  * Deeper and shallower eclipses move together (4.95-minute average swing, 0.12-minute difference): the mark of a third star.
* **Orbit (first estimate, 28 Nov).** The search's light-travel fit gave 3,089 ± 141 days with eccentricity 0.71 ([fit](../../searches/TTS-0060/data/fits/233193944.json)).
* **Full orbit (29 Nov 2026).** We re-timed all 576 eclipses from 2019 to 2024 and fitted the orbit again ([orbit model](orbit-model/README.md)).
  * The eclipses came slowly earlier from 2019 to early 2023, then jumped back 10 minutes within a year and a half. That is a third star on a very oval orbit swinging close past the pair, here in about November 2023.
  * The orbit is about 3,170 days (8.7 years, between 8.1 and 9.5), eccentricity about 0.72.
  * The pair is an F star and a red dwarf of about 0.44 Suns, about 1.9 Suns together (the search assumed 2.1 to 2.8). The third star then weighs at least 0.35 to 0.39 Suns and gives under 1% of the light, so nobody would have seen it.
* **A mild disagreement.** Re-making Gaia's curved path from the timing orbit doesn't match what Gaia measured. Somewhat shorter orbits, about 2,700 to 2,750 days, match Gaia well and the eclipse times a little less well. Gaia DR4 should decide; our forecast covers both.
* **A hold-out test that could not work.** A fit using only the eclipses before mid-2023 forecast no jump. Before the close pass the eclipses kept a straight schedule, so those data held no sign of the orbit.
* **Noise checks.**
  * The swing is 68 times the largest of 12 fake wobbles from the star's own data.
  * A planted wave of the same size came back at every size (9 of 9).
* **Independent hints.**
  * Gaia DR3 gives a strongly curving path across the sky (Acceleration9, RUWE 5.9).
  * The 1976 orbit paper noted that 1919–21 velocities sat above its curve.
* **Pixel test.** In all 28 sectors of TESS images, the light lost in eclipse comes from this star (0.6 ± 0.2 arcseconds off). The nearest other Gaia star is 7 arcseconds away and 7.4 magnitudes fainter, far too faint to make these eclipses ([summary](../../searches/TTS-0060/data/pixel/pixel_summary.json)).
* **Not this companion.** A 0.3-arcsecond companion was reported in 1984 and 1993. At this distance it would be about 30 AU away, on a century-long orbit, too slow for this wobble.
* **Known?** Hinted at, not measured. Bashi et al. (2024) list the star as a likely triple from Gaia's curved path, and Hipparcos-Gaia studies (Frankowski et al. 2007, Kervella et al. 2022) flag its changing motion. As far as we found, nobody has measured the third star's orbit (checked 29 Nov 2026).
* **Forecast for Gaia DR4, written before its release on 2 Dec 2026.** The light centre should follow a long oval path, 7.6 to 9.4 thousandths of an arcsecond in size (half the long axis times the sine of the tilt), with an orbit of 7.3 to 9.5 years and the previous close pass in 2014-16. The bright star's average speed should change by about 9 km/s over the orbit.
