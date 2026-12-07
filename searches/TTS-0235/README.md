# TTS-0235: star report, first try on 50 stars with known answers (25 eclipsing binaries, 25 controls)

**Result: the report format works, the companion flags and the "already listed?" check behave, but the repeating-brightness detector gives too many false alarms to trust yet.** It found a repeating signal in 22 of 25 known eclipsing binaries (95% range 70-96%) but also in 21 of 25 control stars (65-94%), and named the right period for only 16 of the 25 binaries (45-80%). This is a feasibility test for [docs/STAR_REPORT.md](../../docs/STAR_REPORT.md) (step 1); nothing here changes a planet verdict, a gate or a tier.

Files: `data/sample.csv` (the 50 stars), `data/summary.csv` (one row per star), `data/reports/TIC*/report.{json,md,png}` (one star report each), `data/prefilter/` (the "already listed?" check, `tools/prefilter.py`), `data/tess_ebs_prsa2022_subset.tsv` (VizieR Harvard copy of the TESS-EB catalogue columns used), `scripts/` (s01_sample.py, s02_report.py).
Data: TESS 2-minute (SPOC) light curves and Gaia DR3 rows through DIPLO 0.13.0; TESS-EB catalogue (Prsa+2022) from VizieR Harvard (the Strasbourg copy reset the connection); TIC cone queries at MAST; Gaia DR4 lists and orbits for the prefilter: Heidelberg TAP.

## What was tested

- **25 known eclipsing binaries** from the TESS-EB catalogue (12 sharp-eclipse "detached" and 13 smooth "contact-like"; Tmag < 11.5, periods 0.3-12 d, drawn with a fixed seed). The truth is the catalogue period.
- **25 control stars**: random bright TESS dwarfs (Tmag 8-10.5, 4,500-6,500 K) that are not in the TESS-EB catalogue and are not flagged variable in Gaia DR3. They are *assumed* quiet, not known quiet.
- **Detector 1, repeating brightness change.** Lomb-Scargle peak on the 10-minute light curve (0.2-15 d). Chance level = 99th percentile of the peak on 100 time-shuffled copies. If above chance, fold at twice the peak period and measure the fold's shape (skew below -1.0 = "eclipse-like") and odd/even minima. All rules were fixed before the run.
- **Detector 2, companion flags.** DIPLO's `gaia_checks` + `pma` (Gaia image shape, RUWE, orbit/acceleration flags, Hipparcos-Gaia motion change): information only, as in DIPLO.
- **Novelty check**: `tools/prefilter.py` on all 50 stars.

## Results (95% ranges are Wilson intervals)

| Question | Known binaries (25) | Controls (25) |
|---|---|---|
| Repeating signal above chance | 22 (70-96%) | 21 (65-94%) |
| ...and the period is right (peak = catalogue period or 1/2, 2x, 1/4) | 16 (45-80%) | not applicable |
| Eclipse-like fold (skew < -1.0) | 10 (23-59%) | 1 |
| Companion flags raised | 18 (52-86%) | 8 (17-52%) |
| On a list already (prefilter) | 25 of 25 | 0 of 25 |
| Not measured | 1 to 3 companion tests per star (no Hipparcos entry, no period for the eclipse test); 0 light curves unreadable | same |

What this says, in plain words:

1. **The chance level is too weak.** Shuffling the points in time makes noise with no slow wobble, but real stars have spots and slow instrument drifts. So most controls "pass". The detector as written cannot tell a binary from a spotted or drifting star. It needs a chance level built from real quiet stars (or a red-noise null), decided and graded on a different set than this one. I did not retune it on these 50.
2. **It misses the period of detached binaries.** Six binaries got a wrong period; three of them peaked at the 1/6 or 1/5 harmonic of the true period (8.22 d, 8.72 d and 6.48 d orbits: eclipses are narrow, so a smooth-wave search locks onto a harmonic), one is 13% off, one 1.8% off and one landed on the edge of the search grid. Three very short-period binaries (0.31-0.37 d) were missed because the search grid stops at 0.2 d. A box-shaped search (as for transits) is the right tool for these.
3. **Two "controls" are known binaries.** TIC 87553237 has a Gaia SB1 orbit of 3.578 d, and the detector's peak (1.7798 d, twice = 3.559 d) is within 0.5% of it. TIC 12587124 has a Gaia SB1 orbit of 133 d. "Not flagged variable in Gaia DR3" is not "quiet". The companion flags and the prefilter caught both, which is the report doing its job: 8 of 25 controls raised a companion flag and need a second look before they count as controls.
4. **The "already listed?" check is clean on this set:** all 25 binaries are on a list (they are from one), none of the 25 controls is. Sixteen of the 50 stars carry a Gaia orbit (the `known_binary` column), including 14 of the binaries.
5. Companion flags are not an accuracy test (no independent truth for hidden companions here): 72% of binaries versus 32% of controls raised at least one flag, so the flags carry signal, but the ranges overlap a little (52-86% vs 17-52%).

## Verdict for the proposal

The report format (`report.json`: each detector gives found / strength / chance level / not measured, plus one plain sentence) is fine and cheap: about a minute a star (4 stars at a time in the cloud). The first detector is not ready. Step 2 of the proposal (a variable-star classifier) should therefore start with the chance level and a box-shaped search, and be graded on a new sealed set of stars, not these 50.

## Suggested test improvements

- Build the chance level from stars the detector has not seen (a red-noise null, or quiet stars from Gaia), then grade on a fresh set.
- Search periods down to 0.1 d and add a box-shaped (BLS-style) search so detached binaries get their real period.
- Check each control against Gaia DR3/DR4 orbit lists *before* calling it a control (two of 25 failed).
- Run the novelty check on the detector's findings, not on the star: a known binary can hide an unlisted third body.
