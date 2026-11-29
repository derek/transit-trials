# TTC-0030 Pendulum: TIC 324115214

**Result (Unconfirmed signal): Unconfirmed signal, held back until Gaia DR4 checks it: the timing passed only after a fix to the timing step that we made after seeing the first run. The eclipses keep time with Gaia's independently measured 261-day orbit, and the pixel test puts them on this star. The swing is less than half the expected size, and which object in Gaia's orbit is the pair is not settled.**

Two stars, about 1,750 light-years away near the south celestial pole, orbit each other every
1.12 days (27 hours) and take turns passing in front of each other: the star dims by 3.4% at one
eclipse and 2.9% at the other.

Gaia had seen this star swing round a partner every 261 days on a strongly stretched orbit, a partner
that seemed too dark to be an ordinary star. From 2019 to 2025 the eclipses arrive up to about two
minutes early and two minutes late in step with that orbit: the light-travel delay of a pair carried
round a third body. The swing is less than half the size Gaia's orbit predicts, which we cannot yet
explain.

## What was measured (29 Nov 2026, search [TTS-0073](../../searches/TTS-0073/README.md))

| | |
|---|---|
| Eclipse period | 1.123076 days (search period 0.561536 d; period check: double) |
| Eclipse depths | 3.35% and 2.94% (second eclipse at phase 0.503) |
| Eclipses timed | 298 in 7 TESS sectors (sectors 65, 66, 93 from our own photometry of TESS cut-outs) |
| Gaia DR3 orbit used | AstroSpectroSB1: 260.8 ± 1.0 days, eccentricity 0.62 |
| Delay Gaia's orbit predicts | 9.6 minutes from earliest to latest, if the eclipsing pair is the star Gaia sees |
| Fitted size c | -0.45 ± 0.04 (deeper eclipses -0.39 ± 0.05, shallower -0.51 ± 0.07) |
| Noise ceiling | largest of 12 fakes 0.07: the real size is 6 times larger (rule 5) |
| Planted delay of size 1 | recovered at 0.97 |
| Leave one season out | sizes -0.55 to -0.33 over 4 seasons |
| Timing scatter | 1.5 minutes around a constant schedule, 1.3 minutes after the Gaia delay |
| Pixel test | pass: target is the best host (7 sectors; frozen deep_tests_v6) |

How the test works, in plain words: Gaia measured the star going round a partner and so knows when the
star is on the near and the far side of that orbit. If the eclipsing pair is part of that orbit, its
eclipses must come a little late on the far side and a little early on the near side, because the light
has further to travel. We fix the orbit's period, shape and timing to Gaia's numbers and let only the
size of the delay (c) float. c = 0 would mean the eclipses ignore Gaia's orbit; a size near 1 means the
eclipses ride on it. The sign of c would say whether the pair is the star Gaia sees (+) or its partner
(-), but our check of that sign on four published triples was mixed, so no reading here depends on it.

![Eclipse timing](figures/oc_324115214.png)

## Tests
- **null_run** (pass): In the search that found these eclipses (TTS-0071), the same rule found repeating eclipses on 26 of 38 real light curves and 1 of 38 upside-down ones (a known variable star).
- **odd_even** (info): Alternate dips differ, so the true period is 1.123 days, twice the search period: two unequal stars, eclipsing each other twice per turn.
- **independent** (pass): The eclipse times follow the light-travel delay that Gaia DR3's 261-day orbit predicts (its period, shape and timing fixed, only the size free): size -0.45 ± 0.04 times Gaia's prediction, more than 10 sigma from zero.
- **noise_ceiling** (pass): The star's own eclipse copied into 12 quiet parts of its own light curve and timed the same way gave sizes up to 0.07: the real 0.45 is 6 times larger (rule: 5 times).
- **wobble_recovery** (pass): The Gaia-sized delay planted on those fakes came back at 0.97 times its true size.
- **seasons** (pass): Leaving out each of the 4 observing seasons in turn gives sizes between -0.33 and -0.55, always the same sign.
- **pri_sec** (pass): Both kinds of eclipse move together, as a third body causes: sizes -0.39 ± 0.05 and -0.51 ± 0.07.
- **pixels** (pass): On target in all 7 usable sectors of TESS images: every other Gaia star within 60 arcseconds fits the lost light far worse.
- **faint_neighbour** (pass): One other Gaia star within 60 arcseconds (G 16.2, 45 arcseconds away) is bright enough in principle to fake eclipses this deep; the pixel test rules it out.
- **known** (pass): No eclipse, timing or triple-star study found: scripted look-up of ADS, SIMBAD (no entry), VizieR and VSX (29 Nov 2026), Czavalinga et al. 2023 by Gaia id, and Gaia's own eclipsing-binary table.
- **physics** (caveat): The timing swing is 0.45 times the size Gaia's speed measurements predict for the star Gaia sees. Neither simple reading (the pair is that star: 1; the pair is its partner: about -1.1 from Gaia's masses) gives 0.45, so something in the picture is still missing.

## Caveats
- Held at unconfirmed signal: in the first full run every TESS sector with 10- or 30-minute images was silently dropped from the timing; we fixed that (for every star and every fake alike, no cutoff changed) and only then did this star pass. A result that passes only after a change made after seeing it waits for new data, here Gaia DR4. Before the fix: size +0.12 ± 0.18 from 3 sectors, undecided.
- The swing is less than half what Gaia's orbit predicts. Gaia's speed measurements of a star that is itself a fast eclipsing pair may be off, or the system may hold more than three stars; not yet looked into.
- The sign of the timing curve would say which object in Gaia's orbit is the eclipsing pair, but our check of that sign on four published triples was mixed, so it is not used here.
- Three of the seven sectors were timed from our own photometry of TESS full-frame cut-outs.

## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)
- **P1** (2 Dec 2026, Gaia DR4): Gaia DR4 again fits an orbit to this star, with a period between 256 and 266 days (DR3: 260.8 ± 1.0) and an eccentricity above 0.4 (DR3: 0.62). *How checked:* Gaia DR4's orbit table. A single-star fit with RUWE below 1.4, or an orbit far from 261 days, would undercut the third-body reading.
- **P2** (2 Dec 2026, Gaia DR4 epoch photometry): Gaia's own brightness measurements show the eclipses: looks taken inside an eclipse (about 11% of the time, on the schedule 1602.3026 + n × 1.123076 days in BTJD, plus the Gaia-orbit delay) are fainter than the rest by about 3% in G; at least 1.5% fainter on average. *How checked:* Fold Gaia DR4's G-band epochs on our schedule. No dimming at all would mean the eclipses come from a star Gaia sees separately.
- **P3** (2 Dec 2026, Gaia DR4 orbit): Refitting our eclipse times with Gaia DR4's orbit instead of DR3's still finds the delay with the same sign, at a size between 0.25 and 0.7 times DR4's prediction (with DR3: 0.45 ± 0.04 in size). *How checked:* Rerun searches/TTS-0073/scripts/s02_timing.py gaia_fit with the DR4 orbit row. A size near 0 would mean the eclipses do not follow DR4's orbit; a size near 1 would remove the mismatch.

## Records
- Verdicts table run `2026-11-29_gaia-dark-partner-triples-followup_ee1174` (tests `pixel.host`, `novelty.literature`,
  `etv.period_check`, `etv.gaia_orbit_timing`, `etv.injection_recovery`, `verdict`).
- Numbers: `searches/TTS-0073/data/survivors.json`, `results.csv`, `timing/324115214.json` (every eclipse time in `timing/324115214.npz`),
  `pixels/324115214.json`, `leave_one_out.json`. Literature look-up: `literature/literature_lookup.json`.
- Nothing has been sent outside the project.
