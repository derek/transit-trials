# HD 160861 (TIC 233193944, "Beacon"): a bright, known binary whose eclipses reveal a third star

**Status: vetted.** A third star is the likely cause, and the pixel test puts the eclipses on this star. The timing change is clean and large, but its full cycle is longer than the data so far.

* **What it is.** HD 160861 is an F5 star about 340 light-years away (V = 8.1). A 1976 study measured its 2.506-day spectroscopic orbit; TESS shows that the partner also eclipses it.
* **What we found.** We timed 481 eclipses over 2019–2024 in the round-2 hidden-third-star search ([TTS-0060](../../searches/TTS-0060/README.md)).
  * They drift from about 5 minutes late to 5 minutes early and back.
  * Deeper and shallower eclipses move together (4.95-minute average swing, 0.12-minute difference): the mark of a third star.
* **Orbit.**
  * The full light-travel fit gives 3,089 ± 141 days with eccentricity 0.71, longer than the 1,897-day span of usable data. So the period is rough: roughly 6 to 8 years ([fit](../../searches/TTS-0060/data/fits/233193944.json)).
  * The third star weighs at least about 0.4–0.5 Suns, about 1% of the light. That fits nobody having seen it.
* **Noise checks.**
  * The swing is 68 times the largest of 12 fake wobbles from the star's own data.
  * A planted wave of the same size came back at every size (9 of 9).
* **Independent hints.**
  * Gaia DR3 gives a strongly curving path across the sky (Acceleration9, RUWE 5.9).
  * The 1976 orbit paper noted that 1919–21 velocities sat above its curve.
* **Pixel test.** In all 28 sectors of TESS images, the light lost in eclipse comes from this star (0.6 ± 0.2 arcseconds off). The nearest other Gaia star is 7 arcseconds away and 7.4 magnitudes fainter, far too faint to make these eclipses ([summary](../../searches/TTS-0060/data/pixel/pixel_summary.json)).
* **Not this companion.** A 0.3-arcsecond companion was reported in 1984 and 1993. At this distance it would be about 30 AU away, on a century-long orbit, too slow for this wobble.
* **Known?** As far as we found, no timing study or measured third star exists (checked 28 Nov 2026).
* **Next.** Gaia DR4 (December 2026) should measure the orbit on the sky, and more TESS sectors should close the cycle.
