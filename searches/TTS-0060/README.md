# TTS-0060: hidden third stars, round 2 (eclipse timing of 363 more eclipsing pairs)

**Result: three new probable third stars, each with a measured timing orbit**: TIC 237290473 ("Waltz", 3.6-year orbit), BD+70 1123 (TIC 255921197, "Anchor", 2.8 years) and HD 160861 (TIC 233193944, "Beacon", roughly 6 to 8 years). A pixel test, run the same day, puts the eclipses on the target star in every sector for all three. Waltz and Beacon have now passed every vetting test we can run and are **Vetted**. Anchor stays an unconfirmed signal until its third star's light is looked for. Nine more pairs show a real timing change that we can't yet pin down. Run on 28 Nov 2026. Nothing was sent outside the project.

## In plain words

When two stars eclipse each other, the eclipses keep time like a clock. If a third star circles the pair, the pair is pulled nearer to us and then farther away. The light then arrives a few minutes early, then a few minutes late, over and over. Round 1 ([TTS-0002](../TTS-0002/)) timed 280 pairs in the far south of the sky and found Carousel, Trinity and two more. This round times 363 pairs nobody in the project had timed. 207 sit near the north ecliptic pole, which TESS watches for months every year. 156 are in a southern band next to round 1. One northern pair (TIC 441794509) is listed twice in the catalogue with two slightly different periods; it was timed once, at the 14.82-day period.

## The sample

- Taken from the TESS eclipsing-binary catalogue (Prša et al. 2022, VizieR J/ApJS/258/16), keeping detached pairs (morphology below 0.6).
  - North: ecliptic latitude above +72°.
  - South: ecliptic latitude between −60° and −72°. Round 1 covered south of −72°.
- 364 catalogue rows for 363 stars. None was in the shared verdicts table under `etv.screened`. List: [`data/targets.csv`](data/targets.csv).
- Light curves: every SPOC 2-minute sector through sector 98, from the shared cache (`lccache`, source `spoc2min`).
  - On 28 Nov, MAST's TIC look-up returned HTTP 500, so the list of sectors came from the TESScut footprint at the catalogue position ([`scripts/fetch2.py`](scripts/fetch2.py)).
  - 4.4 GB, kept on local disk. Run `fetch2.py` to download it again.

## What was done, step by step

| Step | What | Stars |
|---|---|---|
| 1 | Odd/even period check before timing (lesson from Carousel). Compare odd and even main eclipses, then the eclipse at half phase. Double the period if odd and even differ. Halve it if the half-phase eclipse is identical **and** a separate dip shows up at half the period. | 344 checked: 320 kept, 20 halved, 4 doubled, 3 unmeasured |
| 2 | Time every eclipse with a template fit. Each eclipse is fitted in a window centred on its own previous time, over 3 passes. The deeper and shallower eclipses are timed separately. | 334 timed. 15 skipped (fewer than 3 sectors or under 300 days of data), 1 skipped (period under 0.2 d), 13 unmeasured (timing or period check failed) |
| 3 | Average the times in each sector, then compare a straight line against a straight line plus a wave. The score is how much the wave improves the fit. | 334 |
| 4 | Null run on the whole sample. Copy each star's own eclipse into a quiet part of its own light curve at a perfectly constant period, then time the copies with the same code. Any "wobble" in the copies is noise. | 270 measured (64 had no quiet room or failed: unmeasured) |
| 5 | Shortlist: real score above the 95th percentile of the null scores (3,098), plus the first-pass shortlist | 43 |
| 6 | Noise ceiling (process guide step 8). 12 fakes per star at 12 quiet phases. A real wobble must be at least 5 times the largest fake. | 18 of 43 pass |
| 7 | Sort the 18. Do the deeper and shallower eclipses move together (a third star) or in opposite directions (a turning orbit)? Is the pair already published? | 12 third-star-like and not in the north-pole timing papers |
| 8 | Injection recovery. Plant the measured wobble at full, half and quarter size into fakes at 3 phases, and check whether its size and period come back. | 6 of 12 recovered at every size: their orbits can be measured |
| 9 | Light-travel-time orbit fit to every eclipse time, with the shallower eclipse given its own zero point. Gives the minimum third-star mass for an assumed pair mass. | 6 |
| 10 | Gaia DR3 check (RUWE, acceleration and orbit solutions), a Gaia neighbour check, and the literature look-up (`tools/literature.py`, plus ADS) | 24 |

Known answers, run before the sample:
- **Carousel (TIC 300560295).** The period check halved the catalogue period to 10.294 d by itself and found the off-centre eclipse at phase 0.81. The wobble came back at about ±20 minutes over about 2,200 days, close to the published 2,127-day outer orbit.
- **EBLM J0543-57 (a triple known from velocities).** Recovered, 9.5 minutes over about 3,100 days.

Inside the sample, the published north-pole triple candidates TIC 377307592, 229910746 and 356896561 were found again (Mitnyan et al. 2024; Borkovits et al. 2026).

## Results

**Clean third-star orbits (new, as far as we found). Waltz and Beacon are Vetted; Anchor is an unconfirmed signal:**

| Star | Pair's period | Timing wobble | Third-star orbit | Minimum third-star mass | Gaia | Noise | Case |
|---|---|---|---|---|---|---|---|
| TIC 237290473 (two cool dwarfs, ~1,270 light-years) | 0.8324 d | ±7.7 min | 1,333 ± 6 d (3.6 yr), e 0.28 | 0.5–0.6 Suns | acceleration, RUWE 2.2 | 22x | [TTC-0026](../../cases/TTC-0026/) |
| BD+70 1123 (TIC 255921197, F star, ~950 light-years) | 0.8893 d | ±10.3 min | 1,040 ± 6 d (2.8 yr), e 0.38 | 1.4–1.6 Suns | acceleration, RUWE 4.5 | 34x | [TTC-0027](../../cases/TTC-0027/) |
| HD 160861 (TIC 233193944, F5 star, ~340 light-years) | 2.5055 d | ±5 min | longer than the data: roughly 6–8 yr (fit 3,089 ± 141 d, 1.6 times the 1,897-day span; a single wave gives 2,265 d) | about 0.4–0.5 Suns | Acceleration9, RUWE 5.9 | 68x | [TTC-0028](../../cases/TTC-0028/) |

Sources:
- Fits: [`data/fits/`](data/fits/)
- Noise ratios: [`data/ceiling_result.csv`](data/ceiling_result.csv)
- Injections: [`data/inject/`](data/inject/)
- Gaia: [`data/gaia_shortlist.csv`](data/gaia_shortlist.csv)

The minimum mass assumes a pair mass of 1.0–1.3 Suns (TIC 237290473), 2.0–2.6 (BD+70 1123) or 2.1–2.8 (HD 160861). These come from the TIC mass of the brighter star times 1.5–2. Nobody has weighed these pairs.

**Already known, now confirmed by timing:**
- **TIC 261746657.** Gaia DR3 fitted a 398.9 ± 1.8-day orbit to its position, and Czavalinga et al. 2023 listed it as a compact triple candidate from that. Our TESS eclipse times alone give 394.2 ± 0.4 days (±4.9 minutes), found blind.
  - Gaia's own orbit (period, eccentricity and time fixed) explains 95% of the timing change (χ² 56,923 → 2,640).
  - Our free fit does better (519), and its eccentricity (0.90) disagrees with Gaia's (0.52 ± 0.06). Only 5 seasons of data, so the eccentricity is poorly sampled.
- **TIC 377307592, 229910746, 356896561.** Published north-pole triple candidates.
- **SX Dra (TIC 353854078).** An Algol with published period changes.

**Unconfirmed signals** (a real timing change, 5 to 78 times the noise, but no measurable orbit):
- **Curvature only; the planted wobble did not come back at half or quarter size:**
  - TIC 237069277
  - HIP 32328 (TIC 237944385, Gaia acceleration, only 6 sectors)
  - AK Dra (TIC 289722957, a long ground-based record of eclipse times exists; not checked)
  - TIC 384031569 (7 sectors, Gaia acceleration)
  - TIC 387901176
  - TIC 441804888
- **TIC 364186087.** Passes the noise and injection tests, but its orbit is poorly fixed (1,110 ± 83 days, scaled χ² 3.2). Gaia acceleration.
- **TIC 333868181.** 20 times the noise, but the two eclipse types disagree and no single light-travel orbit fits (χ² ratio 186). Probably a turning orbit mixed with something else.

**Turning orbits, not third stars:** TIC 219771660 and TIC 362104293. Their deeper and shallower eclipses move in opposite directions.

**Clean negative for the rest.** 25 of the 43 noise-tested pairs fail the 5x rule, and the other 291 timed pairs were not shortlisted. That does not rule out third stars in them: wobbles under about 1–3 minutes, or slower than about 5 years, are below this search's reach for most stars (see the noise ratios).

## Caveats

- **The pixel test is our own script, not yet a shared toolkit gate.** It is the round-1 test (`scripts/pixel3.py`, adapted from TTS-0002's re-test). It uses TESScut difference images, fits every Gaia star within 100″ as the source, and places each eclipse at its own measured time. The eclipses are on the target in 25 of 25 sectors (TIC 237290473), 15 of 15 (BD+70 1123) and 28 of 28 (HD 160861). Mean offsets: 1.1 ± 0.5″, 0.05 ± 0.21″ and 0.6 ± 0.2″, against 21″ pixels. Every Gaia neighbour bright enough to cause the eclipses fits worse by Δχ² above 390,000. TIC 237290473's offsets scatter from sector to sector (0.3–7.9″) more than their formal errors allow, so the error quoted comes from that scatter. HD 160861's catalogue position is 1.3″ from its Gaia DR3 position, so the target is taken as the nearest Gaia star. Files: [`data/pixel/`](data/pixel/).
- **BD+70 1123's third star comes out heavy (at least about 1.4 Suns).** A normal star of that mass would supply a third or more of the system's light. That has not been checked in the eclipse shape, and it could rule the light-travel reading out. Only one eclipse type is visible, so the "both eclipses move together" check can't be made.
- **HD 160861 is a known single-lined spectroscopic binary.** Its 2.5057-day orbit was measured in 1976 (SB9 980). The double-star catalogue lists a 0.3″ companion seen twice (CHR 62, 1984 and 1993). At 104 pc that is about 30 AU, an orbit of about a century, so it can't be what makes a 6–8-year wobble.
- **Error bars on single eclipse times are too small.** Fits are rescaled so the best fit has χ²r = 1, but these are still statistical errors only.
- **The shortlist cutoff (95th percentile of the sample null) was set after the first null run.** When 70 short-period pairs needed a fix to fit a fake (quiet-zone margin 4 → 3 eclipse half-widths), the null was re-run for every star with the same rule. The first run is kept in [`data/null_sample_v1_4hw.csv`](data/null_sample_v1_4hw.csv). Its 95th percentile was 1,835, against 3,098 in the final run, so the final cutoff is the stricter one. The deciding 5x rule is the frozen step-8 rule.

## Files

- [`scripts/`](scripts/) is the code. `etv2.py` is the timing and period check. `run_star.py` and `batch.py` run the sample. `null.py` and `null_batch.py` make the fakes. `inject.py` and `inject_batch.py` do the injections. `fit_ltte.py` fits the orbits. `record_verdicts.py` writes the verdict rows. `plot_oc.py` makes the figures. Paths point at the working folder `/root/work2/` and should be changed to rerun.
- [`data/etv_summary.csv`](data/etv_summary.csv) has one row per star (period check, timing scores). [`data/etv_with_null.csv`](data/etv_with_null.csv) adds the null score.
- [`data/null_sample_all.csv`](data/null_sample_all.csv) is the sample null. [`data/ceiling12.csv`](data/ceiling12.csv) has the 12-fake ceilings. [`data/ceiling_result.csv`](data/ceiling_result.csv) has the 5x decisions.
- [`data/literature/`](data/literature/) holds the scripted literature look-ups.
- [`figures/`](figures/) has the eclipse-timing diagrams. The top panel shows deeper (blue) and shallower (orange) eclipses, per eclipse and per sector. The bottom panel shows each eclipse's depth scale.
- Verdicts table: sample `etv-ncvz-sband-ebs`, runs `2026-11-28_etv-ncvz-sband-ebs_1be047` (all rows) and `_3655f5` (corrected tier of the three cases: the first run's verdict rows called them weak candidates, a tier the site keeps for planet candidates; those rows are marked superseded) and `_efb532` (pixel tests `pixel.host`, `pixel.centroid`, `pixel.faint_neighbour`, and the tiers after them; the `_3655f5` verdict rows are marked superseded).

New process steps are in [PROCESS_NOTES.md](PROCESS_NOTES.md).

This search was first filed as TTS-0058 and then TTS-0059. Both numbers went to Gaia DR4 star-list runs that merged first, so this folder was renumbered to TTS-0060 before it reached main.
