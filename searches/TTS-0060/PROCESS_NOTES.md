# Process notes: hidden third stars, round 2 (28 Nov 2026)

These are new or changed steps for the guide, following Derek's standing rule to log them.

## New: a scripted period check before timing (Carousel lesson)
- For each pair, measure the depth of every single main eclipse. Compare the odd and even ones, using the error from the scatter of single eclipses.
  - If they differ by more than 5σ and by more than 10%, the true period is twice the catalogue's.
- Then compare the eclipse at half phase with the main eclipse.
  - If the two are equal, either the pair is twins or the true period is half. Halve the period only if a separate dip shows up at half the period (that is what Carousel's 0.81-phase eclipse did). Otherwise keep the period and flag it as twins. Timing doesn't depend on which it is.
- Known answer: on Carousel this step halved 20.589 d to 10.294 d and found the 0.81-phase dip without being told.
- In this sample it halved 20 periods and doubled 4.
- Code: `scripts/etv2.py` `period_check`.
- The shared verdicts table has no test name for this step yet. The decision is written into the `etv.screened` reason. Adding a row `etv.period_check` to `verdicts/tests.csv` needs a person: this session was not allowed to edit the shared file.

## Changed: per-sector averages allow one eclipse per sector
- Round 1's code needed at least 2 eclipses per sector, which silently dropped most of a long-period pair's data. Carousel kept 8 of 42 sectors.
- A single eclipse now counts, with its own error. Sectors with 3 or more eclipses still use the scatter between them if that is larger.

## New: a sample-wide null before the per-star noise ceiling
- Step 8's 12-fake noise ceiling costs about 12 timings per star, which is too much for every pair.
- First, one fake per star, copying the star's own eclipse into a quiet phase at a perfectly constant period. Time it with the same code as the real eclipses and score it the same way.
- Shortlist the stars whose real score beats the 95th percentile of the fakes, then run the full 12-fake ceiling on those.
- One fake per star is noisy: the same star's single fake can land anywhere in its 12-fake range. So the single-fake ratio is only a pre-filter, and the decision is the 12-fake 5x rule.
- A fake needs quiet room: at least 3 eclipse half-widths away from both real eclipses. Short-period pairs with wide eclipses have none, and are *unmeasured* (64 of 334 here).

## New: fit the orbit to every eclipse time, not to sector averages
- For fast third-star orbits (TIC 261746657, about 400 days), the timing changes by minutes *within* a sector, and 8 sector averages can't fix a 7-parameter orbit.
- `scripts/fit_ltte.py` `run_raw` fits every eclipse time. The shallower eclipses get their own zero point.
- The errors are scaled so the best fit has χ²r = 1, because the real scatter is about 2–4 times the formal error.

## New: compare with Gaia's orbit by fixing it
- When Gaia DR3 gives an orbit, fix its period, eccentricity and time of closest approach, and fit only the size and orientation. Report how much of the timing change it explains.
  - Gaia time of periastron is in days from 2016.0, which is BTJD 389.0.
- TIC 261746657: Gaia's orbit explains 95% (χ² 56,923 → 2,640). The free fit gives 519.

## Changed: the pixel test on stars with big timing changes and fast-moving stars
- Mask and stack each eclipse at its own measured time from the timing run, not at a constant period: the eclipses here move by up to 10 minutes.
- Take the target as the nearest Gaia star to the catalogue position, after proper motion. HD 160861's catalogue position is 1.3″ from its Gaia DR3 position, so a fixed 1″ match flagged the target itself as a "neighbour bright enough to cause the eclipse".
- Quote the mean offset with an error from the sector-to-sector scatter. For the faint TIC 237290473, the scatter (0.3–7.9″) is well beyond the formal errors.
- Code: `scripts/pixel3.py` (from TTS-0002's re-test), `scripts/pixel_summary.py`. Verdict rows: run `2026-11-28_etv-ncvz-sband-ebs_efb532`, tests `pixel.host`, `pixel.centroid`, `pixel.faint_neighbour`.

## Notes
- **Literature.** The 2024 and 2026 north-pole timing papers (Mitnyan et al. 2024, arXiv 2402.01486; Borkovits et al. 2026, arXiv 2604.04004) are not on VizieR.
  - Their TIC numbers were pulled from the arXiv source files and matched by number. 14 of our 363 stars appear in them.
  - Czavalinga et al. 2023 (J/A+A/670/A75) lists stars by Gaia DR3 id, so match on that, not on the TIC.
  - The scripted literature look-up (`tools/literature.py`) found the Czavalinga entry for TIC 261746657.
- **Archive outage.** MAST's TIC look-up returned HTTP 500 on 28 Nov. `lccache.lightcurve(..., sectors=...)` with a sector list from the TESScut footprint API worked around it.
- **Cloud restart.** The container restarted once mid-run. Detached (`nohup`) jobs died; output written up to then survived, and the run was resumed for the missing stars.
- **Cost.** About 2 hours to time 363 pairs on 4 cores, 30 minutes for the sample null, 1 hour for 12-fake ceilings on 43 stars, 30 minutes for injections on 12.
