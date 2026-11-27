# Referee-style review of the two paper drafts (27 Nov 2026)

Reviewed as a tough journal referee would, by Claude at Derek's request. Nothing was submitted or sent anywhere. Nothing in the papers, cases or website was changed; this file only lists problems and fixes.

- **Paper A:** "TIC 300560295: a tilted triple star whose eclipses are switching on" (the draft document; the repo copy from PR #67 was not on `main` yet when this was written). Checked against `cases/TIC300560295/orbit-model/`.
- **Paper B:** "A Habitable-Zone Sub-Neptune Candidate Transiting the Nearby M5 Dwarf TIC 38699429" (`discovery-tess-planets/paper/TIC38699429_paper.tex` in the project files). Checked against that folder's `data/` and `scripts/`, the earlier `falsify/` and `data/` folders, and MAST.

## Plain-language summary

**Both results look real. Neither paper is ready for a referee yet, and one sentence in the planet paper is wrong.**

**The planet paper (TIC 38699429).** The dip is real and the paper is honest that it is a candidate, not a confirmed planet. Three things need fixing first:

1. **The paper says NASA's pipeline never flagged this signal, and explains why. That is not correct.** NASA's pipeline did flag it. A public report dated September 2024 lists a signal on this star every 11.7183 days, the same one. It is a machine-made list entry that nobody followed up, so the candidate is still unreported as a planet candidate as far as I can find, but the paper's "why no detection exists" section and the abstract have to be rewritten. The good news: NASA's report is an independent second detection, and its own checks (odd/even dips, position of the dip) agree with ours.
2. **The "7.5% chance it is a false positive" number was not computed from the paper's final measurements.** It used an older, shallower dip depth and settings that do not match the data. It needs a clean re-run before it is quoted.
3. **Several arguments assume the orbit is a perfect circle.** If it is slightly oval, the arguments that the planet circles this star (and not a faint hidden companion star) get weaker than the paper says.

The planet's size is also less certain than quoted: different ways of measuring the dip give 2.7 to 3.1 Earth radii, wider than the paper's 3.07 ± 0.14.

**The triple-star paper (TIC 300560295).** The main story holds up well: a third star is clearly there, the eclipses really are deepening, and my own arithmetic checks of the orbit sizes, speeds and brightness shares all agree with the paper. The weak spots are in how strongly the tests are worded:

1. **The "predict the future" test was not a clean prediction.** The fit to the early data was started from the answer that had already seen the late data.
2. **The error bars are too small.** One fixed assumption about how the stars' discs darken toward the edge moves two of the numbers by more than their quoted uncertainty.
3. **The Gaia check is reported one-sidedly.** Three matching numbers are in the table; a fourth that misses by about three times its uncertainty is computed in the repo but not mentioned in the paper.
4. **One sensitivity test did not actually test anything** (the fit did not move at all, to ten digits), and the search for other possible outer orbits was narrow.

None of these is likely to overturn the result. All are things a referee would send back.

**One finding matters beyond these two papers:** our "has NASA already detected this?" check reads only one of NASA's two detection lists. See "Process findings" at the end.

---

## Paper B: TIC 38699429 (sub-Neptune candidate)

**Recommendation a referee would give: major revision.** Detection secure; "candidate" status is correctly claimed; one factual error; the false-positive number and host-star argument need redoing.

### What holds up (checked)
- Arithmetic from the fitted values reproduces the paper: stellar radius from the Mann et al. (2015) relation (0.166 R☉), density 42 g/cm³, a = 0.0520 AU, insolation 0.71, T_eq 256 K, T14 1.43 h, RV semi-amplitude about 10 m/s, and the 13 Dec 2026 transit time. Source: `paper/data/tfit.json`, `stellar.json`, `next_transits.json`.
- The paper never calls it a planet and states that the FPP is above the validation threshold. Good.
- The "would a blended eclipsing binary also pass?" column is exactly what a referee wants to see.

### Major issues

**B1. "No TCE exists" is wrong: a TESS-SPOC TCE exists for this star at this period.**
The abstract ends "…which explains why no TCE exists", Section 2 is titled "Detection, and why no TCE exists", and the text says the published SPOC searches are "as far as I can tell" searches of 2-minute targets. But since 2021 the SPOC pipeline also searches full-frame-image targets (the TESS-SPOC products the paper itself uses), including all stars within 100 pc. MAST holds Data Validation products for TIC 38699429 from the multi-sector search of Sectors 56-69 (report created 14 Sep 2024):

| Quantity | TESS-SPOC DV | Paper |
|---|---|---|
| Period (d) | 11.71829 | 11.718161 |
| Epoch (BTJD) | 2970.0709 | 2970.0703 (paper T0 + 140 periods) |
| Detection strength (MES) | 11.9, 16 transits | "about 28" for all sectors |
| Depth | 2.6-2.7% for impact parameter ≤ 0.5 | 2.89% |
| Flagged as eclipsing binary? | no; odd/even consistent | odd/even agree to 0.4σ |
| Dip position relative to catalogue position | 4.5 ± 3.0″ (RA −3.0 ± 3.1, Dec +3.3 ± 2.9) | (+0.4 ± 1.1, −2.2 ± 0.8)″ |

Source: `reviews/data/tic38699429_tess_spoc_ffi_dv.json` (values read from the DV XML on MAST, fetched 2026-11-27T06:50Z).
*Fix:* rewrite the abstract's last sentence and Section 2. The correct statement is: single-sector searches miss it (the paper's S/N argument still explains that), the multi-sector full-frame search of Sectors 56-69 found it, and it was never promoted to a TOI. Cite the DV report as an independent detection and use its checks. Re-word the novelty statement to "not listed as a TOI or CTOI, and not in the literature"; re-check those lists on the day of any submission. I found only the Sectors 56-69 DV product; I did not open the PDF reports.

**B2. The FPP was not computed from the paper's own analysis.**
`scripts/tri.py` (the run behind `data/triceratops_run1.txt`, `run2.txt`) used: depth 2.36% (paper: 2.89%); an earlier ephemeris; the search light curve, not the PSF photometry the paper fits; three sectors (31, 64, 90) for the aperture; the tool's default 2-minute exposure time although most of the data are 30- and 10-minute exposures (which blurs the dip's edges and so affects exactly the planet-versus-binary comparison); and two runs, where the tool's authors advise averaging many. The 7.5% then comes from removing nearby-star scenarios by hand afterwards. Both raw logs also contain 326 lines reading "Archive down for maintenance"; the patch note says the Gaia archive was replaced by a mirror, but which query printed those lines, and whether it changed the list of stars considered, is not recorded. By the project's own rule an outage is "unmeasured" until shown otherwise.
*Fix:* re-run on the final PSF light curve and ephemeris with the exposure time set per cadence, drop the pixel-excluded neighbours inside the tool instead of afterwards, run at least 20 times, report mean and spread of FPP and NFPP, and trace the outage lines. Until then call it "provisional, about 7%".

**B3. A circular orbit is assumed everywhere, silently.**
The "transit density matches the star's density" argument and the companion-host test both assume zero eccentricity. An orbit with e of 0.1 to 0.3 changes the density inferred from the transit by tens of percent, comparable to the differences the test is trying to detect. At 11.7 days around so small a star, the orbit is not guaranteed to have been made circular by tides.
*Fix:* state the assumption; repeat both tests with eccentricity free under a standard prior and report how the excluded companion masses change. Separately, the text says 0.10-0.13 M☉ companions are "disfavoured at about 2-3σ", but its own numbers (Δχ² 7-8, divided by the red-noise factor 2.1; `data/comphost.json`, `rednoise.json`) give under 2σ for 0.11-0.13 M☉.

**B4. The radius uncertainty is too small.**
The depth depends on how the photometry is done: 2.89% (PSF fit, `tfit.json`), 2.54% (LEO-Vetter on SPOC data, `leo_vetter.json`), 2.6-2.7% (SPOC DV), 2.36% (the value fed to TRICERATOPS), 1.6-3.7% sector by sector (`cdpp_mes.json`). That spread is about 2.7 to 3.1 R⊕, against the quoted 3.07 ± 0.14. Also, `falsify/data/psfinfo.json` gives the fitted target brightness as about 85-97 e⁻/s in the first sectors, where I estimate about 117 e⁻/s for a T = 15.27 star (my estimate, from the standard TESS zero point). If some of the star's light is being absorbed by the background or neighbour terms, the PSF depth is too deep.
*Fix:* show that the PSF fit recovers the star's catalogue brightness, or inject a dip of known depth into the images and recover it; quote a statistical and a systematic error.

**B5. The dip-position offset is passed over.**
The centroid offset in declination is −2.2 ± 0.8″ (I recomputed −2.15 ± 0.84 from `falsify/data/directcen.npy`; 2.6σ, or about 3σ with a robust scatter). The paper reports this as "within 5″". A referee will ask whether there is a source 2″ south, which is inside the 2.4″ inner limit of the VHS check. The SPOC DV offset has the opposite sign in declination, which suggests a systematic from the crowded field, not a real source, but the paper must say so and say what Gaia would have resolved at 2″.

### Moderate issues
- **B6. The search itself is not described** and is cited as an unpublished repository. A paper needs the sample selection, detrending, the definition of the summed-season SDE, and how many candidates were examined before this one. Archive the code with a DOI.
- **B7. The star sits 0.34 mag above the main sequence and the paper leaves it at "ordinary scatter or a companion".** Add: (a) youth is unlikely, since the tangential speed is about 43 km/s (my arithmetic from 160 mas/yr at 57.35 pc) and the star is inactive (`cases/TIC38699429/star/`, PR #47, done after the paper); (b) the 0.34 mag limits any companion to about 30% of the light, roughly ≤ 0.10-0.11 M☉ by the flux ratios in `data/comphost.json`. Combined with the shape test, which already rules out hosts below 0.09 M☉, only a narrow window is left. That is a stronger statement than the paper makes, and worth a proper joint fit.
- **B8. "Secondary eclipse: none" needs a number.** LEO-Vetter's most significant secondary-like event is 3.3σ (all data) and 4.7σ in the held-out sectors, with upward spikes just as large (4.0σ, 5.2σ), so it is noise (`leo_vetter.json`). Report that and an upper limit in depth.
- **B9. Four supporting results are still copied from earlier summaries** (`numbers.md` says so): the archival plates, the pixel test on the 41-48″ stars, the main-sequence percentile and the common-proper-motion search. The plate limit in particular (nothing brighter than 3.6 mag below the target, 4-6″ from where the star then was, on plates with 2-3″ blur) needs an image and an injected-star test. Note 3.6 mag is slightly short of the 3.8 mag the paper says a total eclipse would need.
- **B10. No context.** Compare with known planets around equally small stars (LP 791-18 c is the obvious one) and say how common sub-Neptunes are around mid-M dwarfs. Check the candidate lists of other M-dwarf full-frame searches; the LEO-Vetter paper itself reports 172 candidates from about 200,000 M dwarfs, and this star should be looked up in it.
- **B11. Transit-timing variations** are not mentioned although there are 94 transits (the project has a `ttv/` folder). **RV follow-up** at 10 m/s is not realistic for a G = 16.8 star; say that the route to confirmation is a multi-colour ground transit plus high-resolution imaging.

### Minor
- "Habitable-zone" in the title invites objection for a 3 R⊕, probably gas-rich body; "temperate" is safer.
- Kunimoto et al. (2025) is cited as "AJ, 170, 280"; the arXiv record (2509.10619) shows no journal reference. Verify.
- 45, 43, 40, 37 and 24 sectors are quoted for different steps; add one sentence saying why each differs.
- The 30-minute red-noise factor is "NaN" in `rednoise.json`; the paper's β ≤ 1.44 comes from the other cadences.
- "TESS will not observe the star again before 2028": give the source.
- At about 2,500 words with a table this is too long for a Research Note (about 1,000 words) and too thin on methods for a full journal paper; choose one.

---

## Paper A: TIC 300560295 (tilted triple star)

**Recommendation a referee would give: major revision.** The third body, the deepening and the secondary eclipse are convincingly shown. The precision claimed, and the strength of two of the tests, are not yet supported.

### What holds up (checked by hand)
- Kepler's law reproduces both orbit sizes (21.8 R☉ and 4.34 AU) from the quoted masses and periods.
- The bright star's predicted velocity swing (11.4 km/s) and the light-travel-time delay (about ±16 min, most of the observed 36-minute swing) follow from the quoted masses and tilt.
- Ordinary dwarfs of 1.11, 0.75 and 0.55 M☉ would give the bright star about 79% of the TESS-band light by my rough estimate; the fit says 82%.
- Both eclipses deepen by different factors (1.9× and 7×). A change in contaminating light could not do that. This is the strongest single argument that the orbit is really turning, and the paper should say it in so many words.
- Relativity and tides are negligible on these timescales, as stated (I estimate a relativistic precession period of about 50,000 years against the 1,050-year cycle).

### Major issues

**A1. The hold-out test started from the full-data answer.**
`scripts/holdout.py` begins the 2018-2023 fit at `best`, the solution fitted to all data including 2025-26. The paper's own restart test shows the fit surface has several valleys (only 3 of 11 random starts reach the best one; three others land in the rival orientation). Starting in the right valley is information taken from the held-out data, so this is not a blind forecast. The result is also reported generously: the deep-eclipse forecast is late by 1.47 min on average with almost no scatter, four times the 0.4 min timing error, and the forecast's χ² on the held-out points is 3,476 against 2,805 for the full fit (`data/holdout.json`).
*Fix:* run the whole search (coarse search plus restarts) on the 2018-2023 data alone and show which solution wins. Report the offset as a small systematic bias and give the forecast's own uncertainty band.

**A2. The search for the outer orbit was narrow.**
The coarse search tried outer periods of 1,900-2,700 days only (`scripts/search.py`) and the restarts 1,500-3,200 days (`scripts/multistart.py`). The data cover about 1.4 outer orbits in four separate seasons, a pattern that can hide alias periods. Eleven restarts is few, and one of them (seed 10) reached a slightly lower χ² (13,035) than the published "best fit" (13,036) with masses 4% larger, so the quoted best fit is not the minimum.
*Fix:* search roughly 800-6,000 days with at least 100 restarts; show the timing-only periodogram as a figure; start the sampler from the true minimum.

**A3. The uncertainties are understated.**
Switching the fixed limb-darkening values moves the larger star's mass by −0.031 M☉ and radius by −0.041 R☉ (`data/sens_ld_sun.json`), against quoted errors of ±0.03 and ±0.02. The paper folds this shift into the third star's error only. The same limb darkening is used for two stars of different temperature, the noise is treated as uncorrelated, and the eclipses are grazing, where size and tilt trade off. Errors such as e = 0.5316 ± 0.0003 and i = 87.08 ± 0.01° are formal values under those assumptions.
*Fix:* fit limb darkening per star with priors inside the sampler; add a red-noise term or inflate by a measured factor; quote statistical and systematic errors separately.

**A4. The prior-sensitivity test did not test anything, and the text over-reads it.**
`sens_noprior.json` and `sens_loose.json` match the best fit to ten digits in every parameter, and `sens_loose.json` has the identical χ². The optimiser was restarted at the optimum and did not move, so this shows only that the prior is not pulling hard at that point. It does not show what the data constrain alone. Eclipse photometry has very little power to split the pair's total mass between the two stars, so the individual masses (0.75 and 0.55) probably lean on the main-sequence prior. "The assumption is doing little work" (case report) and "leaves the best fit unchanged" (paper) should go.
*Fix:* run the sampler with no stellar prior and show the resulting spread in each mass.

**A5. The Gaia comparison is reported selectively and worded too strongly.**
`headline.json` holds five rotation-free comparisons. The paper's table shows the three that match. The jerk (5.3 vs 6.0) is in the caveats. The angle between acceleration and jerk, predicted 37.4 ± 0.8° and measured 46.7° (I estimate about ±3° from Gaia's quoted errors, so roughly a 3σ miss), is not in the paper at all. The observed values are given without uncertainties. Also: Gaia's acceleration solutions are known to be poor descriptions of real orbits and to have underestimated errors (Nagarajan & El-Badry 2024, arXiv:2407.16760, find parallax errors too small by a factor 2.4-2.8); the model is sampled evenly in time, not at Gaia's real observing dates; and the fit is not fully blind to Gaia, because the stellar prior uses the Gaia distance (`scripts/priors.py`). Last, these comparisons mainly confirm that a roughly solar-mass body is on a roughly 6-year orbit. They do not test the 51° tilt; the eclipse depths do.
*Fix:* one table with all five quantities, both uncertainties, and the misses in the main text; soften "reproduces" to "is consistent in size with".

**A6. The novelty statement must mention Gaia.**
The introduction says none of the earlier listings mentions a third star. But the paper itself uses Gaia DR3's non-single-star acceleration solution, RUWE 8.4 and velocity scatter for this star: the published Gaia catalogue already flags an unseen companion. The new result is the identification of that companion with the eclipse changes and the full orbit.
*Fix:* say this. Document the literature check with dates. I checked that Czavalinga et al. (2023, Gaia triples among eclipsing binaries) does not list the star; I did not check other triple-star lists, so that search is still owed.

### Moderate issues
- **A7. Distance and brightness bookkeeping.** The text says 256 pc, the prior uses 250 pc, and the Gaia parallax used elsewhere (4.0735 mas) gives 245.5 pc. "A main-sequence star with the third light's brightness would have 1.09 M☉" carries an error of ±0.002 in the repo, which reflects only the fit, not the rough brightness-mass formula; and it is not independent, since the prior ties the light shares to the masses. GALAH's surface gravity (4.16) and luminosity hint that the bright star has begun to evolve, where a main-sequence formula no longer applies. Add a proper three-star fit to the catalogue photometry.
- **A8. The table is not enough to reproduce the model.** It omits the outer orbit's orientation angles and timing, and the reference epoch and frame for all elements. The χ² wording is confusing: "scaled by 1.04 so reduced χ² is 1" next to χ² = 13,036 for 12,136 points (ratio 1.07); the quoted χ² values are before scaling.
- **A9. The "no third star" comparison (χ² 204,099) is a weak opponent,** since a fixed binary cannot change depth at all. The informative comparisons are the rival orientation and a wider period search (A2).
- **A10. The first sentence overstates.** "Most close binaries have a third companion" is established for periods under about 3 days (96%); for periods above 12 days the figure is about a third (Tokovinin et al. 2006). This binary is at 10.3 days.
- **A11. References are thin for a journal.** Missing at least: the original Kozai and Lidov papers and a modern review, a stability criterion for "comfortably stable", the Gaia non-single-star papers, the sources of the limb-darkening values and of the mass-radius relation, and earlier photodynamical triples.
- **A12. Predictions could be sharper.** Give dated predictions: the velocity of the bright star at specific dates in 2027-28, and the orbit Gaia DR4 should report. Archives worth trying for pre-TESS eclipses, none of which I verified cover this star: ASAS-3, KELT-South, Evryscope, and ASAS-SN through its current interface.

### Minor
- Single author but "We".
- The title is fine for a note; a journal may want a plainer one.
- The inner period appears as 10.294, 10.29416 (mean) and 10.29427 (osculating); say once which is which.
- Rein & Liu (2012) is flagged in the draft as quoted from memory; the volume and page are right as far as I know, but check it.

---

## Process findings (beyond these two papers)

1. **The "already detected by NASA?" check has a gap.** `lccache.tce_tables()` reads the bulk TCE lists, which cover 2-minute targets. It does not see TESS-SPOC full-frame Data Validation products, which is where the TIC 38699429 detection sits. Every star we search from full-frame data within 100 pc or brighter than T = 13.5 can have such a product. This check should be added to the toolkit (a testing-flow change) and re-run on the surviving cases.
2. **TRICERATOPS inputs should be recorded and tied to the final fit** (depth, ephemeris, light curve, exposure time, number of runs), and a log with outage messages should count as unmeasured until traced.
3. **A sensitivity test that returns the starting point to ten digits should fail loudly,** not be reported as "unchanged".
4. **Hold-out tests should never be initialised from a fit that saw the held-out data.**

## What I did not do
- I did not re-run any fit, sampler or TRICERATOPS; findings come from reading the scripts and raw outputs, hand arithmetic, and the MAST query above.
- The literature check was a handful of searches, not a systematic one.
- I reviewed the triple-star text in the draft document; if the repo copy from PR #67 differs, the section numbers here may not line up.

## Sources consulted outside the project
- TESS-SPOC HLSP description, https://archive.stsci.edu/hlsp/tess-spoc (full-frame transit search from May 2021; DV products from Sector 36; multi-sector search of Sectors 56-69; targets include stars within 100 pc).
- Nagarajan & El-Badry 2024, arXiv:2407.16760.
- Czavalinga et al. 2023, arXiv:2212.02903.
- Kunimoto et al. 2025, arXiv:2509.10619.
