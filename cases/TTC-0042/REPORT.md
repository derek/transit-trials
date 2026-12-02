# TTC-0042 Escort: HD 71143 (TIC 271924412), a triple-star candidate

**Result: HD 71143 is very likely three stars: a bright, hot star and a faint pair of stars that eclipse each other every 4.151 days, circling each other every 113 days. Gaia DR4's new orbit for the bright star and our TESS eclipse timing agree on that 113-day period, the pixel test and Gaia's own snapshots put the eclipses on this star, and no vetting test failed. Tier: Vetted (triple-star candidate). The eclipse-timing test we had written in advance came back undecided, because it modelled only the light-travel delay; the closer match uses models chosen after seeing the data, and is reported as such.**

Written 2 Dec 2026. Nothing here has been sent outside the project.

## In plain words

TESS sees HD 71143 dim by 2.9%, then 2.2%, every 4.151 days. That is the signature of two stars taking turns to pass in front of each other. Astronomers had already catalogued it as an eclipsing pair (Prsa et al. 2022). Our timing search of full-frame TESS images ([TTS-0090](../../searches/TTS-0090/README.md), 30 Nov) noticed that the eclipses do not keep a steady schedule: they come up to about 13 minutes early or late, far more than the star's own noise can make. With only five observing seasons we could not pin down why.

Gaia's fourth data release (2 Dec 2026) answered it. Gaia sees the bright star (an A0 star at about 9,450 K, 4,500 light-years away) swing round a 112.9-day orbit, both in its position on the sky and in its speed towards and away from us. From that swing, its partner weighs about 2.4 Suns, yet it gives only about 4% of the bright star's light. A single star of 2.4 Suns would be a hot star itself and would give something like 15-20% of the light. Two ordinary stars of about 1.2 Suns each weigh the same but give only a few percent. So the simplest reading is that the heavy, faint partner is the eclipsing pair itself.

If that is right, the eclipses should run early and late on Gaia's 113-day cycle. They do. Searched on their own, without Gaia, the eclipse times repeat every 112.9 days (Gaia: 112.92 ± 0.08). The swing is mostly the bright star's gravity tugging on the pair, which speeds its orbit up and slows it down as the two come closer and move apart; the light-travel delay (the pair's light needing longer to reach us from the far side of the orbit) adds only a few minutes.

## What was measured

| | Value | Source |
|---|---|---|
| Eclipses | every 4.15101 days; 2.93% and 2.25% deep, the second at phase 0.5025 | [data/timing.json](data/timing.json) |
| Eclipses timed | 63 (33 and 30) in 6 TESS sectors (8, 34, 35, 61, 88, 110), 2019-2026; median error 0.5 minutes | [data/timing.json](data/timing.json) |
| Gaia DR4 orbit | AstroSpectroSB1: 112.92 ± 0.08 d, e 0.252 ± 0.039, K 36.3 ± 1.5 km/s, tilt 84.4 ± 2.3°, significance 22.7 | [gaia_dr4/nss_two_body_orbit.csv](gaia_dr4/nss_two_body_orbit.csv) |
| Gaia DR4 masses | bright star 2.77 (2.69-2.86) Suns, partner 2.39 (2.25-2.53), light ratio 0.038 (0.009-0.068) | [gaia_dr4/nss_masses.csv](gaia_dr4/nss_masses.csv) |
| Bright star | A0 IV (Houk 1982); Gaia DR4 9,448 K, log g 3.50, line width 176 km/s | [gaia_dr4/gaia_source.csv](gaia_dr4/gaia_source.csv) |
| Distance | Gaia DR4 parallax 0.732 ± 0.011 mas, about 4,450 light-years | [gaia_dr4/gaia_source.csv](gaia_dr4/gaia_source.csv) |

## Vetting tests

All scripts are in [scripts/](scripts/); each writes the file named.

1. **Odd/even and period** ([s1_timing.py](scripts/s1_timing.py), the TTS-0073 timing code unchanged). Alternate main eclipses agree at 4.151 days (0.02 sigma); the two eclipses of each turn differ (2.93% against 2.25%). Two different stars, true period 4.151 days. NASA's 2-minute pipeline filed the signal at half that period (2.075-2.079 d), counting both eclipses as one. The second eclipse sits at phase 0.5025, so the pair's orbit is nearly circular (Justesen & Albrecht 2021 give e cos w = 0.0007).

2. **The Gaia timing test as written in advance** (TTS-0073, PROCESS_GUIDE step 8, with the DR4 orbit instead of DR3). It fits the eclipse times with the light-travel delay that Gaia's orbit predicts, only its size `c` free. Result: `c` = -1.40 ± 0.56 (errors scaled by 17 to chi2r = 1); 12 fakes reach at most 0.14; a planted Gaia-sized delay comes back at 0.99 (0.86-1.07). That is 10 times the fakes but only 2.5 sigma, so the rule says **undecided**. The reason is plain in the numbers: the delay Gaia predicts swings by only 6 minutes from end to end, while the eclipses swing by about 26 (scatter 8.5 minutes around a steady schedule), so the light-delay shape explains little of it (scatter 8.5 down to 8.0 minutes). The sign is negative, which is what is expected if the pair is Gaia's faint partner (`c` = -M1/M2 = -1.16), not the bright star itself (+1); +1 is 4.3 sigma away. Per PROCESS_GUIDE we do not lean on the sign, since it was mixed on four published triples.

3. **The timing period, without Gaia** ([s2_period_scan.py](scripts/s2_period_scan.py), exploratory: written after seeing step 2). Every eclipse time fitted with zero points, a period and a two-harmonic cycle at a trial outer period, 4,000 trial periods from 30 to 1,000 days. Best: **112.86 days (112.73-112.93)**, removing 97.1% of the timing scatter (chi2 18,849 to 542). At Gaia's exact 112.92 days: 97.1%. Second valley: 270 days (chi2 600, 96.8%), a little worse; with only five seasons, the scan alone cannot fully exclude it, and Gaia's period decides. On 200 shuffles of the timing residuals the best cycle anywhere removed at most 42% (median 19%): 0 of 200 shuffles came near (under 3/200).

4. **The third star's pull** ([s3_dynamical_fit.py](scripts/s3_dynamical_fit.py), exploratory). Gaia's period, eccentricity, periastron time and w held fixed; fitted: the light-delay size and the standard leading-order terms for the pull of a third star on a near-circular pair (Borkovits et al. 2003, 2016). The model brings the scatter from 8.5 to 1.9 minutes (chi2 18,849 to 466). The pull's size, 17.9 ± 0.7 minutes, is close to the 20.7 minutes that Gaia's masses predict (from (1/2pi) (M_bright/M_total) (P_pair^2/P_outer) (1-e^2)^-1.5, with no free numbers); the split between its two shapes points to the two orbits being tilted by about 19 degrees to each other. Letting the periastron time float, the eclipse times put it 11 days after Gaia's (1-sigma range -7 to +14 days; Gaia's own error 2.1 days). Misses, reported in full: the light-delay part comes out at -2.87 ± 0.11 times Gaia's prediction, 2.5 times larger than expected (-1.16), and with it fixed at -1.16 the fit is much worse (chi2 2,357); the scatter left (1.9 minutes) is 4 times the timing errors (chi2r 8.3). So this simple model catches the main effect but is not a full description; a full three-body fit is the next step.

5. **Hold-out forecast** ([s9_holdout.py](scripts/s9_holdout.py), rule in [data/holdout_rule.json](data/holdout_rule.json), written before the run). The step-4 model fitted from scratch on the first 44 eclipses (to BTJD 3700.5, mid-2025) forecast the last 19 (2025-2026) with a scatter of 1.66 minutes, against 7.93 for a steady schedule fitted to the same 44; 18 of 19 (95% range 75-99%) fell inside the forecast's 95% band. **Pass.** The model itself was chosen after seeing all the times, so this shows the model forecasts, not that it was chosen blind.

6. **Both eclipses move together.** The shallower and deeper eclipses run early and late by the same amount at the same time (see the figure), as a third body causes. A slowly turning oval orbit (apsidal motion) would move them in opposite directions.

7. **Pixel test** ([s4_pixels.py](scripts/s4_pixels.py), the toolkit's `pixels.run` unchanged, frozen `deep_tests_v9`): the lost light sits on the target in all 6 sectors; every other Gaia star within 60" fits worse by chi2 258,000 or more; the planted control came back on target. Centroid offset 0.9" (median; single-sector error 0.4"), information only; NASA's own difference images give 1.0-1.2" (data/known.json). Gaia DR3 rows came from the Harvard VizieR copy because Gaia's archives were refusing connections on release day.

8. **Faint neighbours.** To fake a 2.9% eclipse a neighbour must be within 4.0 magnitudes of the target; the nearest Gaia stars (13-22") are 6.6 to 10.9 magnitudes fainter ([data/gaia_dr3_cone170.csv](data/gaia_dr3_cone170.csv)). **Pass.**

9. **Gaia's own snapshots** ([s6_gaia_snapshots.py](scripts/s6_gaia_snapshots.py), Gaia DR4 epoch photometry, 193 snapshots 2014-2019). The 6 taken during an eclipse (5 different eclipses) are 2.2 ± 0.4% dimmer than the rest, whose scatter is 0.15%. Gaia separates stars about 0.4" apart, so the eclipses are on this Gaia source. This was measured, not forecast in advance. Gaia DR4 did not list the star in its own eclipsing-binary table (gaia_dr4/dr4_vari_eclipsing_binary.csv is empty) nor fit it with more than one orbit (dr4_nss_multiple_orbits.csv).

10. **Weight and light.** Gaia DR4: partner 2.39 Suns, light 3.8% (0.9-6.8%) of the bright star's in Gaia's band. Rough estimate from typical main-sequence stars (L ~ M^4): one 2.4-Sun star gives about 33 Suns of light against about 170 for the bright star (from its radius ~5 Suns, set by its gravity, and 9,450 K), so roughly 15-20%; two 1.2-Sun stars give about 4 Suns, 2-3%. The eclipse depths need the pair to give at least 5.2% of TESS's light (the two depths added); TESS's band is redder than Gaia's, which favours the cooler pair, so that fits. Not a full brightness-and-colour model (the PROCESS_GUIDE's `light_check.py` was not run; it needs the Gaia archive).

11. **Gaia DR3 speeds.** DR3 already saw the speed vary by 86 km/s from lowest to highest over 35 passes spread across 19 visibility windows (no orbit published then), about the 73 km/s that the 113-day orbit gives, plus the scatter of a fast-spinning star's broad lines.

12. **NASA lists** ([s5_known.py](scripts/s5_known.py)): not a TOI or CTOI (lists fetched 2 Dec 2026 07:32 UTC); three SPOC 2-minute TCEs at 2.07506, 2.07632 and 2.07851 days (n/m = 1/2 of the eclipse period: the same pair); no TESS-SPOC full-frame report (MAST, 2 Dec 2026 17:16 UTC).

13. **Search null** (TTS-0090): the timing score (86) was above the 95th percentile of that search's null sample (60), and the wobble was 8 times its own 12 planted copies.

## Earlier work

Scripted look-up on 2 Dec 2026 ([literature/literature_lookup.json](literature/literature_lookup.json)): ADS full text on the TIC number, Gaia id, HD 71143, CD-27 5434, CPD-27 3169, TYC 6577-615-1 and 2MASS name (no full-text hits), SIMBAD (7 references), VizieR, VSX (none). Every catalogue row was read by hand:

- Prsa et al. 2022 (TESS eclipsing binaries): period 4.1506 d, eclipses at phases 0 and 0.50.
- Justesen & Albrecht 2021: period 4.15187 d, e cos w 0.0007, depths 3.7% and 3.3% (their normalisation).
- Fetherolf et al. 2023: one 1.04-day wave in sector 8 (a quarter of the period), no eclipse analysis.
- Gao et al. 2025: Algol-type eclipsing binary, 4.163 d.
- Valizadegan et al. 2025 (ExoMiner++): NASA's half-period signals scored as not planets.
- Houk 1982: A0 IV. Gontcharov 2012: listed among hot stars for Galactic kinematics.

None mentions a third star, an outer orbit or eclipse-timing changes. Nothing found is not proof that nobody has noticed it; it means we found no record.

## What it is not

- **Not a background eclipsing pair**: the pixel test, the faint-neighbour limit and Gaia's own snapshots all put the eclipses on this Gaia source, and the eclipse timing keeps step with this star's own Gaia orbit.
- **Not the bright star eclipsing**: if the A star itself were eclipsed every 4.15 days, the partner would have to be a dark object of 2.4 Suns, and the second eclipse (the companion hidden behind the bright star) would be very shallow unless the companion were as hot as the A star. Equal-ish eclipses and their 4.8-hour length fit two Sun-like stars of similar size far better (an A star 5 Suns across would give eclipses of roughly 10 hours or more, a rough estimate).
- **Not apsidal motion**: both eclipses move together.

## What next

- **Spectra** (professional): faint lines of two stars swinging ±75-100 km/s every 4.151 days, their average speed moving opposite to the bright star by 42 ± 3 km/s on the 113-day cycle (prediction P1 in case.yaml).
- **A full three-body fit** of the eclipse times (and depths), as done for Jitter and Metronome.
- **Zenodo**: worth a record once Derek has looked at this case (flagged in the thread).

## Data and reruns

- Gaia DR4 rows: `gaia_dr4/` (Heidelberg TAP `gaiadr4.nss_two_body_orbit`, `gaiadr4.gaia_source`; `nss_masses` from the wave-2 DR4 checks; ESA DataLink `EPOCH_PHOTOMETRY`, 2 Dec 2026).
- Light curves: SPOC 2-minute (sectors 8, 61) and our own aperture photometry on TESScut cut-outs (34, 35, 88, 110), through `lccache`; not committed, rerun `scripts/s1_timing.py` to fetch them again.
- Order: s1 (timing), s2 (period scan), s3 (pull model), s9 (hold-out), s4 (pixels), s5 (NASA lists), s6 (Gaia snapshots), s7 (figure), s8 (orbit player inputs). Toolkit DIPLO 0.4.0 (pinned). Provenance: [data/provenance.json](data/provenance.json).
