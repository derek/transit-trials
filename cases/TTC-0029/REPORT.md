# TTC-0029 Tandem: TIC 54041318

**Result (Vetted): Vetted. The eclipses keep time with Gaia's independently measured 288-day orbit, and the pixel test puts them on this star. Which of the two objects in Gaia's orbit is the eclipsing pair is not settled.**

Two similar, Sun-like stars, about 860 light-years away, orbit each other every 2.1 days and take
turns passing in front of each other: the star dims by 5.3% at one eclipse and 4.3% at the other.

Gaia had already seen this star swing round a partner every 288 days, a partner that seemed too dark
to be an ordinary star. The eclipses now show what that partner orbit means: from 2019 to 2026 they
arrive up to about 4 minutes early and 4 minutes late, exactly in step with Gaia's 288-day orbit.
That is the light-travel delay of a pair being carried round a third body: when the pair is on the far
side, its light needs a few minutes longer to reach us. So this is three bodies: a close eclipsing
pair and a third one on a 288-day orbit.

## What was measured (29 Nov 2026, search [TTS-0073](../../searches/TTS-0073/README.md))

| | |
|---|---|
| Eclipse period | 2.097977 days (search period 1.048991 d; period check: double) |
| Eclipse depths | 5.33% and 4.31% (second eclipse at phase 0.500) |
| Eclipses timed | 135 in 7 TESS sectors (sectors 90, 99, 100, 110 from our own photometry of TESS cut-outs) |
| Gaia DR3 orbit used | Orbital: 287.6 ± 0.8 days, eccentricity 0.24 |
| Delay Gaia's orbit predicts | 6.7 minutes from earliest to latest, if the eclipsing pair is the star Gaia sees |
| Fitted size c | +1.16 ± 0.03 (deeper eclipses +1.26 ± 0.04, shallower +0.98 ± 0.04) |
| Noise ceiling | largest of 12 fakes 0.07: the real size is 18 times larger (rule 5) |
| Planted delay of size 1 | recovered at 1.01 |
| Leave one season out | sizes +0.84 to +1.19 over 6 seasons |
| Timing scatter | 2.4 minutes around a constant schedule, 0.9 minutes after the Gaia delay |
| Pixel test | pass: target is the best host (7 sectors; frozen deep_tests_v6) |

How the test works, in plain words: Gaia measured the star going round a partner and so knows when the
star is on the near and the far side of that orbit. If the eclipsing pair is part of that orbit, its
eclipses must come a little late on the far side and a little early on the near side, because the light
has further to travel. We fix the orbit's period, shape and timing to Gaia's numbers and let only the
size of the delay (c) float. c = 0 would mean the eclipses ignore Gaia's orbit; a size near 1 means the
eclipses ride on it. The sign of c would say whether the pair is the star Gaia sees (+) or its partner
(-), but our check of that sign on four published triples was mixed, so no reading here depends on it.

![Eclipse timing](figures/oc_54041318.png)

## Tests
- **null_run** (pass): In the search that found these eclipses (TTS-0071), the same rule found repeating eclipses on 26 of 38 real light curves and 1 of 38 upside-down ones (a known variable star).
- **odd_even** (info): Alternate dips differ (55 sigma), so the true period is 2.098 days, twice the search period: two unequal stars, eclipsing each other twice per turn.
- **independent** (pass): The eclipse times follow the light-travel delay that Gaia DR3's 288-day orbit predicts (its period, shape and timing fixed, only the size free): size 1.16 ± 0.03 times Gaia's, where 1 is expected. The timing scatter drops from 2.4 to 0.9 minutes.
- **noise_ceiling** (pass): The star's own eclipse copied into 12 quiet parts of its own light curve and timed the same way gave sizes up to 0.07: the real 1.16 is 18 times larger (rule: 5 times).
- **wobble_recovery** (pass): The Gaia-sized delay planted on those fakes came back at 1.01 times its true size.
- **seasons** (pass): Leaving out each of the 6 observing seasons in turn gives sizes between 0.84 and 1.19, always the same sign.
- **pri_sec** (caveat): Both kinds of eclipse move the same way, as a third body causes (sizes 1.26 ± 0.04 and 0.98 ± 0.04), but the two sizes differ by more than their errors; a slowly turning orbit or underestimated errors could do that, not yet looked into.
- **pixels** (pass): On target in all 7 sectors of TESS images: every other Gaia star within 60 arcseconds fits the lost light far worse.
- **faint_neighbour** (pass): No other Gaia star within 60 arcseconds is bright enough to fake eclipses this deep (it would need to be within 3.5 magnitudes).
- **known** (pass): No eclipse, timing or triple-star study found: scripted look-up of ADS, SIMBAD, VizieR and VSX (29 Nov 2026), Czavalinga et al. 2023 (Gaia orbits of known eclipsing pairs) by Gaia id, and Gaia's own eclipsing-binary table.
- **physics** (unmeasured): Not checked: whether the eclipsing pair is the star Gaia sees or its seemingly dark partner, and how much light each part gives. The timing size (1.16) fits either reading for an orbit seen only on the sky.

## Caveats
- Gaia measured this orbit only from the star's motion on the sky, which leaves the sign of the timing curve open, so the timing cannot yet say whether the eclipsing pair is the bright star itself or its partner.
- Our check of that sign on four published triples (Czavalinga et al. 2023) was mixed (sizes +0.84, -0.37 and -1.68, one not measured), so the sign is not used for any reading on this page.
- Four of the seven sectors were timed from our own photometry of TESS full-frame cut-outs, because NASA's light curves cover only three.

## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)
- **P1** (2 Dec 2026, Gaia DR4): Gaia DR4 again fits an orbit to this star's motion, with a period between 284 and 291 days (DR3: 287.6 ± 0.8). *How checked:* Gaia DR4's orbit table. A single-star fit with RUWE below 1.4, or an orbit far from 288 days, would undercut the third-body reading; the eclipse timing would then need another cause.
- **P2** (2 Dec 2026, Gaia DR4 epoch photometry): Gaia's own brightness measurements show the eclipses: looks taken inside an eclipse (about 9% of the time, on the schedule 1546.4954 + n × 2.097977 days in BTJD, plus the Gaia-orbit delay) are fainter than the rest by about 4 to 5% in G; at least 2% fainter on average. *How checked:* Fold Gaia DR4's G-band epochs on our schedule. Gaia separates stars 0.4 arcseconds apart, so eclipses at full depth would confirm the TESS pixel test far more sharply; no dimming at all would mean the eclipses come from a star Gaia sees separately.
- **P3** (2 Dec 2026, Gaia DR4 orbit): Refitting our eclipse times with Gaia DR4's orbit instead of DR3's still finds the delay, with a size between 0.8 and 1.5 times the one DR4's orbit predicts (with DR3: 1.16 ± 0.03). *How checked:* Rerun searches/TTS-0073/scripts/s02_timing.py gaia_fit with the DR4 orbit row. A size near 0 would mean the eclipses do not follow DR4's orbit.

## Records
- Verdicts table run `2026-11-29_gaia-dark-partner-triples-followup_ee1174` (tests `pixel.host`, `novelty.literature`,
  `etv.period_check`, `etv.gaia_orbit_timing`, `etv.injection_recovery`, `verdict`).
- Numbers: `searches/TTS-0073/data/survivors.json`, `results.csv`, `timing/54041318.json` (every eclipse time in `timing/54041318.npz`),
  `pixels/54041318.json`, `leave_one_out.json`. Literature look-up: `literature/literature_lookup.json`.
- Nothing has been sent outside the project.
