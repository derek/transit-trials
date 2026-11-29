# TTC-0031 Cinder: TIC 399694500

**Result (Unconfirmed signal): Unconfirmed signal, held back until Gaia DR4 checks it: the timing passed only after a fix to the timing step that we made after seeing the first run. The eclipses keep time with Gaia's independently measured 612-day orbit, and the pixel test puts them on this star. Which object in Gaia's orbit is the eclipsing pair is not settled.**

Two small orange stars, about 840 light-years away, orbit each other every 0.94 days (23 hours) and
take turns passing in front of each other: the star dims by 2.1% at one eclipse and 1.4% at the other.

Gaia had seen this star swing round a partner every 612 days, a partner that seemed too dark to be an
ordinary star. From 2018 to 2025 the eclipses arrive up to about five minutes early and five minutes
late in step with that orbit: the light-travel delay of a pair carried round a third body.

## What was measured (29 Nov 2026, search [TTS-0073](../../searches/TTS-0073/README.md))

| | |
|---|---|
| Eclipse period | 0.944333 days (search period 0.944326 d; period check: keep) |
| Eclipse depths | 2.10% and 1.39% (second eclipse at phase 0.497) |
| Eclipses timed | 276 in 6 TESS sectors (sectors 70, 97 from our own photometry of TESS cut-outs) |
| Gaia DR3 orbit used | Orbital: 612.4 ± 5.6 days, eccentricity 0.38 |
| Delay Gaia's orbit predicts | 7.7 minutes from earliest to latest, if the eclipsing pair is the star Gaia sees |
| Fitted size c | -1.32 ± 0.07 (deeper eclipses -1.25 ± 0.08, shallower -1.42 ± 0.13) |
| Noise ceiling | largest of 12 fakes 0.13: the real size is 10 times larger (rule 5) |
| Planted delay of size 1 | recovered at 0.95 |
| Leave one season out | sizes -1.65 to -1.17 over 5 seasons |
| Timing scatter | 4.7 minutes around a constant schedule, 3.4 minutes after the Gaia delay |
| Pixel test | pass: target is the best host (6 sectors; frozen deep_tests_v6) |

How the test works, in plain words: Gaia measured the star going round a partner and so knows when the
star is on the near and the far side of that orbit. If the eclipsing pair is part of that orbit, its
eclipses must come a little late on the far side and a little early on the near side, because the light
has further to travel. We fix the orbit's period, shape and timing to Gaia's numbers and let only the
size of the delay (c) float. c = 0 would mean the eclipses ignore Gaia's orbit; a size near 1 means the
eclipses ride on it. The sign of c would say whether the pair is the star Gaia sees (+) or its partner
(-), but our check of that sign on four published triples was mixed, so no reading here depends on it.

![Eclipse timing](figures/oc_399694500.png)

## Tests
- **null_run** (pass): In the search that found these eclipses (TTS-0071), the same rule found repeating eclipses on 26 of 38 real light curves and 1 of 38 upside-down ones (a known variable star).
- **independent** (pass): The eclipse times follow the light-travel delay that Gaia DR3's 612-day orbit predicts (its period, shape and timing fixed, only the size free): size 1.32 ± 0.07 times Gaia's (sign not fixed for an orbit seen only on the sky). The timing scatter drops from 4.7 to 3.4 minutes.
- **noise_ceiling** (pass): The star's own eclipse copied into 12 quiet parts of its own light curve and timed the same way gave sizes up to 0.13: the real 1.32 is 10 times larger (rule: 5 times).
- **wobble_recovery** (pass): The Gaia-sized delay planted on those fakes came back at 0.95 times its true size.
- **seasons** (pass): Leaving out each of the 5 observing seasons in turn gives sizes between 1.17 and 1.65, always the same sign.
- **pri_sec** (pass): Both kinds of eclipse move together, as a third body causes: sizes 1.25 ± 0.08 and 1.42 ± 0.13.
- **pixels** (pass): On target in all 6 sectors of TESS images: every other Gaia star within 60 arcseconds fits the lost light far worse.
- **faint_neighbour** (pass): No other Gaia star within 60 arcseconds is bright enough to fake eclipses this deep (it would need to be within 4.2 magnitudes).
- **known** (pass): No eclipse, timing or triple-star study found: scripted look-up of ADS, SIMBAD, VizieR and VSX (29 Nov 2026), Czavalinga et al. 2023 by Gaia id, and Gaia's own eclipsing-binary table. VSX lists it only as a Gaia variability-classifier entry with no period.
- **physics** (unmeasured): Not checked: whether the eclipsing pair is the star Gaia sees or its seemingly dark partner, and how much light each gives. The size 1.32 fits either reading for an orbit seen only on the sky.

## Caveats
- Held at unconfirmed signal: in the first full run every TESS sector with 10- or 30-minute images was silently dropped from the timing; we fixed that (for every star and every fake alike, no cutoff changed) and only then did this star pass. A result that passes only after a change made after seeing it waits for new data, here Gaia DR4. Before the fix: size -2.03 ± 0.99 from 2 sectors, not measured.
- The eclipse times scatter by about 3 minutes even after the orbit is taken out, more than their error bars; the eclipses are shallow and short (0.8 hours).
- The sign of the timing curve is not fixed for an orbit Gaia saw only on the sky, so the timing cannot yet say whether the pair is the bright star or its partner.
- Two of the six sectors were timed from our own photometry of TESS full-frame cut-outs.

## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)
- **P1** (2 Dec 2026, Gaia DR4): Gaia DR4 again fits an orbit to this star, with a period between 590 and 635 days (DR3: 612 ± 6). *How checked:* Gaia DR4's orbit table. A single-star fit with RUWE below 1.4, or an orbit far from 612 days, would undercut the third-body reading.
- **P2** (2 Dec 2026, Gaia DR4 epoch photometry): Gaia's own brightness measurements show the eclipses: looks taken inside an eclipse (about 7% of the time, on the schedule 1386.4843 + n × 0.944333 days in BTJD, plus the Gaia-orbit delay) are fainter than the rest by about 2% in G; at least 1% fainter on average. *How checked:* Fold Gaia DR4's G-band epochs on our schedule. No dimming at all would mean the eclipses come from a star Gaia sees separately.
- **P3** (2 Dec 2026, Gaia DR4 orbit): Refitting our eclipse times with Gaia DR4's orbit instead of DR3's still finds the delay, at a size between 1.0 and 1.8 times DR4's prediction, sign aside (with DR3: 1.32 ± 0.07). *How checked:* Rerun searches/TTS-0073/scripts/s02_timing.py gaia_fit with the DR4 orbit row. A size near 0 would mean the eclipses do not follow DR4's orbit.

## Records
- Verdicts table run `2026-11-29_gaia-dark-partner-triples-followup_ee1174` (tests `pixel.host`, `novelty.literature`,
  `etv.period_check`, `etv.gaia_orbit_timing`, `etv.injection_recovery`, `verdict`).
- Numbers: `searches/TTS-0073/data/survivors.json`, `results.csv`, `timing/399694500.json` (every eclipse time in `timing/399694500.npz`),
  `pixels/399694500.json`, `leave_one_out.json`. Literature look-up: `literature/literature_lookup.json`.
- Nothing has been sent outside the project.
