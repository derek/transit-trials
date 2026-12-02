# TTS-0074: the third-star sweep (eclipse timing of 1,569 more eclipsing pairs)

**Result: five new probable third stars, each with a measured timing orbit and the eclipses on the target star in a pixel test, plus first timing orbits for three triples others had already found.** Five pairs already published as triples or for period changes were found again blind. One of the five, TIC 470124714, is now a Vetted case ([TTC-0032 Chorus](../../cases/TTC-0032/)); the other four stay **Unconfirmed signals**. Run 29 Nov 2026, from 04:38 UTC. Nothing was sent outside the project.

> **Corrected 29 Nov 2026 (case follow-up, same day).** The first version of this page listed seven new probable third stars. Two of them are not new: **HD 22220** (CU Cam) was reported as a spectroscopic triple by Oblak et al. 2007, and **NLTT 51361** (LP 107-25) as a triple-lined system by Irwin et al. 2018. Our literature step missed the first because it searched ADS for "V* CU Cam" exactly as SIMBAD writes it (fixed in `tools/literature.py` the same day), and the second because its log was not read closely enough. NLTT 51361's outer orbit was also wrong: **322 days, not 230**. The sweep's fit tried 30 trial periods and stopped in the wrong valley; a 160-period re-scan finds 322 days with a 7 times better fit, and the third star's own speeds from Irwin's 2013-2016 spectra follow that orbit. Both now have case pages as known triples with our timing orbits as the new part, and both moved from the table below to [Already proposed elsewhere](#already-proposed-elsewhere) ([TTC-0033 Glare](../../cases/TTC-0033/), [TTC-0034 Huddle](../../cases/TTC-0034/)). Details in [Case follow-up](#case-follow-up-29-nov-2026).

## In plain words

When two stars eclipse each other, the eclipses keep time like a clock. If a third star circles the pair, the pair is pulled nearer to us and then farther away, so its eclipses arrive a few minutes early, then a few minutes late, over and over. Rounds 1 and 2 ([TTS-0002](../TTS-0002/), [TTS-0060](../TTS-0060/)) timed 643 pairs near the two poles of the sky, where TESS looks every year, and found Carousel, Trinity, Metronome, Jitter, Waltz, Beacon and Anchor. This sweep times the rest of the TESS eclipsing-pair catalogue: pairs all over the sky that TESS has seen in at least three sectors spread over three or more years.

Each orbit below is written down before Gaia's next data release (DR4, 2 Dec 2026), which will include five and a half years of Gaia position measurements. If a third star is real, Gaia should see the pair's position wobble with the same period. That is a test made in advance.

## The sample

- TESS eclipsing-binary catalogue (Prša et al. 2022, VizieR J/ApJS/258/16, Harvard mirror, fetched 29 Nov 2026): 4,584 rows, 3,072 detached (morphology below 0.6).
- Left out: the 643 pairs already timed in rounds 1 and 2 (list from their `targets.csv`). 2,423 pairs remained, 2,426 catalogue rows.
- Kept: at least 3 TESS sectors in the TESScut footprint with at least 40 sectors (about 3 years) between the first and last: **2,295 pairs** ([`data/targets.csv`](data/targets.csv), footprint in [`data/footprint.json`](data/footprint.json)).
- None of the 2,295 had an `etv.screened` row in the shared verdicts table.
- Light curves: SPOC 2-minute sectors only, from the shared cache (`lccache`, `spoc2min`), sector list from the TESScut footprint ([`scripts/fetch3.py`](scripts/fetch3.py)). 10,343 sectors, 7.5 GB on local disk; rerun `fetch3.py` to download them again.
- **1,696 pairs have 3 or more 2-minute sectors.** The others were seen only in full-frame images; they are left for a later slice (full-frame timing is in the process guide's to-do list).

## What was done, step by step

The code is round 2's, unchanged except for paths ([`scripts/`](scripts/)).

| Step | What | Pairs |
|---|---|---|
| 0 | Known answers, before the sample: Carousel (TIC 300560295) and EBLM J0543-57 (TIC 350480660, a triple known from star speeds), timed with the same code ([`data/known.json`](data/known.json)) | Carousel: the period check halved 20.589 d to 10.294 d by itself, wobble ±19.7 min over 2,342 d (published outer orbit 2,127 d). EBLM J0543-57: ±9.5 min over 3,125 d. Both as in round 2 |
| 1 | Period check before timing (odd/even and half-phase eclipses) | 1,692 checked: 1,414 kept, 235 halved, 9 doubled, 34 unmeasured |
| 2 | Time every eclipse with a template fit; deeper and shallower eclipses separately | **1,569 timed.** 600 skipped (fewer than 3 two-minute sectors or under 300 days), 23 skipped (period under 0.2 d), 100 unmeasured (timing or period check failed), 3 errors (unmeasured) |
| 3 | Per-sector averages; score = how much a wave improves on a straight line | 1,569 |
| 4 | Sample null: copy each pair's own eclipse into a quiet part of its own light curve at a perfectly constant period, and time the copies the same way | 861 measured; 708 had no quiet room for a copy (unmeasured) |
| 5 | Shortlist: score above the null's 95th percentile (410) | 178 |
| 6 | Noise ceiling: 12 copies per pair at 12 quiet phases. The real timing change must be at least 5 times the largest copy's | 169 measured, **80 pass** ([`data/ceiling_result.csv`](data/ceiling_result.csv)) |
| 7 | Orbit fit (light travel time) to every eclipse time, shallower eclipse with its own zero point, errors scaled to χ²r = 1 ([`data/fits/`](data/fits/)) | 80 |
| 8 | Sort ([`data/sort80.csv`](data/sort80.csv)): at least 7 sectors (the orbit has 7 numbers); deeper and shallower eclipses move together (half-difference under half the average: a third star, not a turning orbit); period pinned to 10% and no longer than 1.5 times the data; minimum third-star mass under 5 Suns | 39 → 36 → 20 → **18** |
| 9 | Injections: plant the measured wobble at full, half and quarter size, 3 phases each; size within 30% and period within 20% ([`data/inject/`](data/inject/)) | 9 recovered at every size; 3 at 7-8 of 9 |
| 10 | Literature (`tools/literature.py`: SIMBAD, ADS full text, VizieR, VSX; logs in [`data/literature/`](data/literature/)), Czavalinga et al. 2023 by Gaia DR3 id, Gaia DR3 (Heidelberg mirror: RUWE, accelerations, orbits; [`data/gaia18_*.csv`](data/)) | 18 |
| 11 | Pixel test (TESScut difference images, each eclipse at its own measured time, every Gaia star within 100″ tried as the source; [`scripts/pixel3.py`](scripts/pixel3.py)) | 7 new pairs: the target is the best source in all 7; 1 unmeasured |

The null in step 4 has a lower 95th percentile than round 2's (410 against 3,098) because most of these pairs have 5 to 9 sectors instead of 15 to 40, so their scores are smaller too. The deciding rule is step 6, which compares each pair only with copies in its own data.

## Results

### New probable third stars

As first published; HD 22220 and NLTT 51361 are struck through because others found them first (see the correction above), and NLTT 51361's orbit was wrong.

| Star | Pair's period | Sectors | Timing wobble | Third-star orbit | Min. third-star mass* | Gaia DR3 | Noise | Pixel test |
|---|---|---|---|---|---|---|---|---|
| TIC 470124714 (TYC 4612-481-1, ~460 light-years) | 5.5194 d | 13 | ±6.8 ± 0.8 min | 765 ± 7 d (2.1 yr), e 0.18 | 1.1 Suns | Acceleration7, RUWE 3.1 | 101x | on target, 0.39 ± 0.12″ |
| BD+81 47 (TIC 396486931, ~810 ly) | 1.0238 d | 9 | ±4.7 ± 0.3 min | 581 ± 5 d (1.6 yr), e 0.48 | 0.8 Suns | RUWE 20.6 | 19x | best source is the target; offset 2.8 ± 0.6″ (a close unresolved companion would do this) |
| V919 Cep (BD+64 1740, TIC 434437489, ~2,800 ly) | 1.8520 d | 7 | ±5.5 ± 0.2 min | 682 ± 11 d (1.9 yr), e 0.23 | 0.9 Suns | RUWE 1.9 | 94x | on target, 0.31 ± 0.15″ |
| HD 210055 (HIP 109494, TIC 270204401, ~870 ly) | 2.2382 d | 8 | ±3.0 min | 1,342 ± 11 d (3.7 yr), e 0.74 | 0.3 Suns | RUWE 4.3 | 32x | on target, 0.71 ± 0.52″ |
| HD 228426 (TIC 312230566, ~650 ly) | 1.9507 d | 8 | ±1.4 ± 0.2 min | 517 ± 5 d (1.4 yr), e 0.12 | 0.2 Suns | RUWE 6.8 | 6x | on target, 0.66 ± 0.42″ |

\*For a pair of 2 Suns in total; nobody has weighed these pairs. Wobble and orbit from [`data/fits/`](data/fits/); noise ratio from [`data/ceiling_result.csv`](data/ceiling_result.csv); Gaia from [`data/gaia18_gaia_source.csv`](data/gaia18_gaia_source.csv) and [`data/gaia18_nss_acceleration_astro.csv`](data/gaia18_nss_acceleration_astro.csv); pixel numbers from [`data/pixel/`](data/pixel/). Every one recovered its planted wobble at every size except HD 210055 and HD 228426 (8 of 9 each).

Things to know before reading too much into the table:

- **TIC 470124714's orbit fits the shape but not the detail** (scaled χ²r 157): single eclipse times scatter about 0.5 minutes around it. The star is listed as a spotted, rotating variable, and starspots are the likely cause. Its third star should weigh at least about a Sun; the system's brightness fits that but can't prove it (case [TTC-0032](../../cases/TTC-0032/)).
- **V919 Cep is a known eccentric pair** (Kim et al. 2018, eclipse-timing catalogue of eccentric pairs). A turning orbit moves its two eclipses in opposite directions; here they move together (half-difference 0.2 min against an average 5.0 min), which a third star does. Both effects may be present.
- **BD+81 47's RUWE of 20.6** means Gaia's single-star fit is very poor. That fits a third star, but also any close companion.
- **HD 228426's wobble is small** (±1.4 min, 6 times the noise): the weakest of the five.

### Already proposed elsewhere

- **TIC 366972961** is listed as a compact triple candidate from Gaia DR3 data (2024, A&A 692, A247). Our timing alone gives a 1,455 ± 11-day orbit, ±5.3 min (Acceleration9 in Gaia DR3). That is a first timing orbit for a proposed triple, not a new find. Its pixel test didn't run (the cut-out download stopped before it): unmeasured.

- **HD 22220 (V* CU Cam, TIC 418292424)** was published as a spectroscopic triple: the third star's speed and the pair's centre-of-mass speed change over a long period (Oblak, Kurpinska-Winiarska & Carquillat 2007, IAU Symp. 240, 125, [2007IAUS..240..125O](https://ui.adsabs.harvard.edu/abs/2007IAUS..240..125O/abstract)). Our timing gives ±7.7 ± 0.1 min on a 1,350 ± 4-day orbit (e 0.51, 9 sectors, 41 times the noise, pixel test on target): a first timing orbit for a known triple, not a new find ([TTC-0033 Glare](../../cases/TTC-0033/)). The first look-up missed the paper because it searched SIMBAD's name "V* CU Cam" verbatim, which no paper uses; fixed in `tools/literature.py` on 29 Nov 2026 (re-run log [`data/literature/418292424.rerun-2026-11-29.log`](data/literature/418292424.rerun-2026-11-29.log)).
- **NLTT 51361 (LP 107-25, TIC 427240420)**, a nearby red-dwarf pair about 160 light-years away, was published as an eclipsing pair (1.388 d) in a triple-lined system, with light from a distant third star (Irwin et al. 2018, AJ 156, 140, [2018AJ....156..140I](https://ui.adsabs.harvard.edu/abs/2018AJ....156..140I/abstract)). The first look-up found this paper, but it was not read before the run was written up. The sweep's fit gave ±1.4 ± 0.1 min on a 230-day orbit, but that was a wrong valley: a 160-period re-scan gives **322 ± 1 days** (e 0.33, 10 sectors, 22 times the noise; best pixel source is the target, free-fit offset 5.0 ± 0.4″ for a fast-moving star). The third star's own speeds in Irwin's 2013 and 2016 spectra follow this orbit (χ² 0.44 for 5 degrees of freedom, against 33 for a constant speed), so it is the published third star ([TTC-0034 Huddle](../../cases/TTC-0034/)).

### Published triples and period-change pairs found again blind (a check of the method)

- **CD-62 1257 (TIC 387107961):** Gaia DR3 orbit 450.8 ± 7.0 days (Czavalinga et al. 2023; spectroscopy in 2024, A&A 690, A153). Our timing alone: 465 ± 2 days.
- **KIC 5513861 (TIC 120251815), KIC 10583181 (TIC 164557531), KIC 9451096 (TIC 164784457):** Kepler triples published from Kepler eclipse timing (Borkovits et al. 2016 and others).
- **Z Dra (TIC 155894704):** a long-studied pair with cyclic period changes.
- TIC 137975907 (KIC 3241619) was in a published Kepler timing search (Gies et al. 2012); its orbit is not well recovered here (quarter-size wobble 1 of 3).

### Real timing changes without a usable orbit

Of the 80 pairs that beat their own noise, 62 were set aside at step 8 (41 with too few sectors, 3 whose eclipses move in opposite directions, 16 without a pinned-down orbit, 2 with an implausibly heavy third star), and 4 of the 18 recovered too little in the injections (TIC 219435542, GT Cas, V654 Cas, TIC 417765877). These are real changes in eclipse timing, but this data can't say what causes them. They are listed in [`data/sort80.csv`](data/sort80.csv) for the next TESS years.

**Clean negative for the rest.** That doesn't rule out third stars in them: wobbles of a minute or two, or slower than the 4-8 years of data, are mostly out of reach with 5 to 9 sectors.

## What Gaia DR4 should show (written 29 Nov 2026, before the release)

If each third star is real, Gaia DR4's per-scan positions should show the pair moving on an orbit with the period below. The size of that motion is at least the pair's orbit size times the parallax, for a dark third star. A bright third star shrinks it, and any tilt makes it larger than the minimum. A missing orbit at a clearly larger predicted size counts against the third star.

| Star | Period Gaia should see | Photocentre wobble, if the third star is dark | Gaia DR3 hint |
|---|---|---|---|
| TIC 470124714 | 765 ± 7 d | at least ~5.8 mas | Acceleration7 |
| HD 22220 | 1,350 ± 4 d | at least ~5.0 mas | RUWE 3.7 |
| BD+81 47 | 581 ± 5 d | at least ~2.3 mas | RUWE 20.6 |
| NLTT 51361 | ~~230 ± 0.2 d~~ 322 ± 1 d (corrected) | at least ~4.3 mas | RUWE 4.8 |
| HD 210055 | 1,342 ± 11 d | at least ~1.3 mas | RUWE 4.3 |
| TIC 366972961 | 1,455 ± 11 d | at least ~1.3 mas | Acceleration9 |
| HD 228426 | 517 ± 5 d | at least ~0.9 mas | RUWE 6.8 |
| V919 Cep | 682 ± 11 d | at least ~0.8 mas | RUWE 1.9 |

**How to read the sizes (added 2 Dec 2026):** the "at least" column is for a *dark* third star. The case pages for Chorus, Glare and Huddle give smaller ranges for a third star that shines, so a case-page range can sit below this table without a conflict; see [docs/gaia_dr4_expectations/SUPERSEDED.md](../../docs/gaia_dr4_expectations/SUPERSEDED.md). The five stars without a case page (BD+81 47, HD 210055, TIC 366972961, HD 228426, V919 Cep) are scored on this table alone.

The wobble is a12 sin i (from the timing amplitude) times the Gaia DR3 parallax; numbers in [`data/new8.csv`](data/new8.csv). NLTT 51361's row was corrected on 29 Nov 2026 (322-day orbit, [`data/final_fit.json`](data/final_fit.json)). The three case pages carry fuller forecasts of the light centre's loop for a third star that shines ([`data/dr4_forecast.json`](data/dr4_forecast.json)): TIC 470124714 2.2-7.2 mas, HD 22220 2.8-4.4 mas, NLTT 51361 1.7-3.6 mas.

## Case follow-up (29 Nov 2026)

After the sweep, the three strongest candidates got case-level checks (code in [`scripts/`](scripts/), numbers in [`data/`](data/)):

| Check | TIC 470124714 | HD 22220 | NLTT 51361 |
|---|---|---|---|
| Outer period, 160-period re-scan ([`period_scan.py`](scripts/period_scan.py), [`final_fit.py`](scripts/final_fit.py)) | 764 d (759-771), e 0.18 | 1,348 d (1,348-1,352), e 0.52 | **322 d** (was 230), e 0.33 |
| Hold-out: fit on the first 70% of eclipses, predict the rest ([`holdout.py`](scripts/holdout.py); rule set before the run: under half a fixed schedule's error) | pass: 0.43 vs 7.8 min | pass: 2.6 vs 17.3 min | pass: 0.22 vs 1.24 min |
| Third star's light vs brightness and colour ([`light_check.py`](scripts/light_check.py)) | fits with or without it | hidden in the glare (4-14% of the light) | brighter than two stars alone; fits a third star |
| Published by others | nothing found | Oblak et al. 2007 (spectroscopic triple) | Irwin et al. 2018 (triple-lined) |
| Other evidence | Gaia DR3 Acceleration7 | Hipparcos and Hipparcos-Gaia accelerations | third star's 2013-2016 speeds follow our orbit ([`rv_check.py`](scripts/rv_check.py): χ² 0.4 for 5 dof, constant speed 33) |
| Case | [TTC-0032 Chorus](../../cases/TTC-0032/), Vetted | [TTC-0033 Glare](../../cases/TTC-0033/), known triple | [TTC-0034 Huddle](../../cases/TTC-0034/), known triple |

The period re-scan was prompted by NLTT 51361's two answers disagreeing (230 days from the fit, 322 days from the timing step's sine wave); it is logged in [docs/MOTIVATED_BY.md](../../docs/MOTIVATED_BY.md). Verdicts table run `2026-11-29_ttc-0032-0034-cases_7c3c58`; the sweep's `verdict` and `etv.ltte_fit` rows for these three stars are marked superseded.

## Caveats

- **Tier.** TIC 470124714 is Vetted after its case-level checks (above); the other new candidates and TIC 366972961 stay Unconfirmed signals until they have had them. Still to do for each: the third star's light in the eclipse fit and in Gaia's brightness, and the pair's mass from archive spectra (process guide step 8).
- **Literature.** The look-up ran on 29 Nov 2026 and was re-run for the stars with variable-star names (CU Cam, V919 Cep, GT Cas, V654 Cas) after the name fix; only CU Cam gained a relevant paper. Two VizieR all-catalogue look-ups failed (unmeasured, noted in the logs). "Nothing found" isn't proof a find is new. The first look-up also missed two published triples (see the correction above); V919 Cep and the other new names (BD+81 47, HD 210055, HD 228426) were also searched by hand in ADS full text on 29 Nov 2026 and nothing new turned up.
- **Fit valleys.** The sweep's orbit fit (`fit_ltte.run_raw`) tries 30 trial periods and can stop in the wrong valley, as it did for NLTT 51361. The three stars with case pages were re-scanned with 160 trial periods; the other new candidates and the 80 fits behind the sorting were not.
- **The sorting rules in step 8 are new for this sweep.** They were set before the 80 orbit fits were read, except that "7 sectors" follows from a 7-number orbit. They are logged in [`PROCESS_NOTES.md`](PROCESS_NOTES.md).
- **Two-minute data only.** 599 pairs with only full-frame images, and the full-frame sectors of the rest, are not used.

## Files

- [`scripts/`](scripts/): round 2's code with this sweep's paths (`/root/work3/`), plus `footprint.py`, `fetch3.py`, `known.py`, `fit_pool.py`.
- [`data/etv_summary.csv`](data/etv_summary.csv): one row per pair. [`data/etv_with_null.csv`](data/etv_with_null.csv): with the null score. [`data/null_sample_all.csv`](data/null_sample_all.csv), [`data/ceiling12.csv`](data/ceiling12.csv), [`data/ceiling_result.csv`](data/ceiling_result.csv), [`data/sort80.csv`](data/sort80.csv).
- Verdicts table: sample `etv-sweep-2026-11-29`; the run id is in [`provenance.json`](provenance.json).
