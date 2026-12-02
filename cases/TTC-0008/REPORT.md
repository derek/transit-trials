# TIC 4206066 (TOI-7930): someone else's two signals, tested

**Claim:** P. Rabtsevich (2026), "Two Transit-like Signals in TESS Photometry of the Nearby K Dwarf TIC 4206066", Zenodo, https://zenodo.org/records/22967456. NASA later listed both signals as TOI-7930.01 (11.13 d) and TOI-7930.02 (3.18 d), alerted 6 Nov 2026.

**Our verdict: a lead, not settled.** Both dips are real. Sector 110, imaged in November 2026 after the claim and after the TOI alert, shows both at the predicted times (3.18 d: 410 ± 98 ppm; 11.13 d: 1301 ± 171 ppm).

The 3.18-day signal (about 1.4 Earth radii if on the target) fails three of our tests:
- **Pixels:** a faint star 11 arcseconds north is preferred by Δχ² 77. All of that comes from one sector (98), and the star is too faint to cause the dip, so it is probably a Sector 98 systematic, but it is unexplained.
- **Noise test:** its search score, 18.8, is below the best score the flipped light curve reaches (21.5).
- **False-positive chance:** TRICERATOPS gives 2.5-3.0%, above the 1.5% needed for validation.

The 11.13-day signal (about 2.1 Earth radii) is much stronger than the author's "tentative" label. It is on the target, but it has a 9% false-positive chance and also narrowly misses the noise test.

The full comparison and every test are in [`searches/TTS-0010/REPORT.md`](../../searches/TTS-0010/REPORT.md). Sources: [`numbers.md`](../../searches/TTS-0010/numbers.md).

## Update, 27 Nov 2026
Still a lead. Sector 110's second half is not released. With the newer pixel fit the 3.18-day dip's pull to the 11" star shrinks from Δχ² 77 to 8.5, but against fake dips the real one still resembles the neighbour set more than the target set, though that star is too faint to cause it. The 11.13-day dip matches the target fakes. Details: [27 Nov report](../../searches/TTS-0029/REPORT.md).

## Update, 28 Nov 2026
The 3.18-day signal stays a **Weak candidate**. We rechecked it after the author pointed out that NASA lists it as a candidate. NASA's own QLP search found both signals in Sector 98, and on 6 Nov 2026 it listed them as TOI-7930.01 and .02 with the status "planet candidate" (PC). That status means "real and worth following up". It is not a confirmation. The follow-up working group has logged ground-based observations with LCO telescopes (12 Nov and 20 Nov), but the results are not public yet.

We corrected three things in our own record:
- The pixel test was listed twice, so the page showed 4 failed tests. There are 2: the pixel test and the noise test.
- The false-positive chance (2.5-3%) is now shown as a caveat, the same way we show it for other cases. Almost all of it is the scenario "a planet around an unseen companion star".
- The 11.13-day signal is now a Weak candidate, not an Unconfirmed signal. The old label was left over from before the tier ladder.

We also missed the author's pre-registered Sector 110 test (https://zenodo.org/records/23175179, 6 Oct 2026), which fixed the transit times in advance. Our Sector 110 check confirms that prediction for both signals. The author's TESS program #100 had Sector 110 recorded every 2 minutes. That light curve was not yet at MAST on 28 Nov, and it is the best data for settling the pixel question. The author's announcement and the discussion that followed: https://www.reddit.com/r/ClaudeAI/comments/1wzw8zd/i_think_i_found_a_planet_nobody_knew_existed_i/

## Update, 2 Dec 2026: Gaia DR4
Still a **Weak candidate**. Gaia's fourth data release lists no orbit for this star, and its fit as a single star is clean (RUWE 0.97). Its 34 speed measurements agree with one steady value: a swing in step with the 3.18-day dip can be at most about 1.7 km/s (95%), while a companion star making the dip would cause 14.8 km/s or more. That was our dated prediction P2, and it held ([`gaia_dr4/kcap.txt`](gaia_dr4/kcap.txt), [`gaia_dr4/t_gaia_source.csv`](gaia_dr4/t_gaia_source.csv)). A planet would be too light for Gaia to notice, so this fits a planet without proving one.

Gaia has 83 brightness snapshots of the star from 2014-2020. None falls surely inside a dip of either signal; one, on 21 Mar 2015, came about 50 minutes from the middle of a 3.18-day dip, too near its edge to count. So Gaia can't test the dips themselves ([`searches/TTS-0150/data/n6_results.json`](../../searches/TTS-0150/data/n6_results.json)).

The next real test is the pixel check in the Sector 110 2-minute data from the author's TESS program (prediction P1).
