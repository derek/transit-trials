# A closer look at TIC 141975903 (BB Men): the 2.835-day dip is an echo of a known contact binary

**Result: no new eclipsing pair. TIC 141975903 is BB Men, a well-known contact binary. Its two stars touch each
other and go round every 0.2577 days. The 1.8% "dip every 2.835 days" that an earlier planet search noted (TTS-0034)
is exactly 11 turns of that binary: 11 x 0.2577053 d = 2.83476 d. It disappears completely once the binary's own
light variation is removed. One side result is worth keeping for Gaia's next data release (DR4, 2 Dec 2026).
The binary's eclipses arrive about 35 minutes later in 2025 than a steady clock would predict, and the drift does
not follow a simple steady change of period. That is a lead, not a measurement of anything: no upside-down check
or planted-orbit check was run on it.**

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for the project, as an extra discovery hunt (ledger line
"Possible eclipsing binary TIC 141975903", from PR #68 / TTS-0034). It is a one-star check, not a sample search, so
there is no detection cutoff and no batch of planted fake planets.

## What we looked for (topic intro)

- **What:** an earlier planet search had found a 1.8% dip on this Sun-like star every 2.835 days, with a second,
  shallower dip halfway between. NASA's pipeline also flagged a separate 0.515-day signal on the same star. The
  question was which star the dips come from, and what the second signal is.
- **Why:** TESS pixels are 21 arcseconds wide, so light from several stars mixes in one pixel. If the eclipsing pair
  were a fainter neighbour, the target would still be clean for planet searches. If both signals came from one place,
  it could be a system with more than two stars, which has been our most productive theme.
- **How:** cheap checks first. These were the eclipsing-binary catalogues and NASA's lists, the true period, the
  shape of the second eclipse, and Gaia's list of nearby stars. A pixel test was planned only if those left the
  question open. They did not (step 3).

## What happened

1. **Catalogues (cheapest check).** The star is **BB Men** (VSX: contact binary of W UMa type, P = 0.257707 d; also
   in GCVS and in the ASAS-SN variable-star catalogue). It is also in the TESS eclipsing-binary catalogue of Prša et
   al. 2022 (`searches/TTS-0001/data/tessebs_tic.txt` line 1309), and in Gaia DR3's eclipsing-binary table *on the
   target itself* (0.26" away, frequency 3.880377 per day = 0.257707 d). NASA's pipeline has many detections (TCEs)
   at 0.2577-0.2578 d. No TOI or CTOI. Source: `data/literature_lookup.json`, the cached TCE table and the TOI list
   fetched 2026-11-29T05:59Z.
2. **The 2.835-day dip is 11 turns of the binary.** In the 2-minute data (24 sectors, 2018-2025) the best 2.835-d
   period is 11.00004 times the binary's 0.2577061-d period; in the full-frame data (34 sectors) it is 11.00002 times.
   The 3.350-d signal the same search recorded is 13 times it (3.3502 d). A star that swings by 32% in brightness
   every 6 hours produces "dips" at whole multiples of its period when a planet search's smoothing doesn't remove
   it fully, and the "second dip halfway between" is just another cycle. Source: `data/fold_and_residual.json`,
   figure `figures/fold_2835.png` (left: the raw fold shows 11 identical binary cycles).
3. **Nothing left after removing the binary.** We subtracted the binary's average light curve, sector by sector, and
   folded what remained at 2.835 d. The best box-shaped dip there has a signal-to-noise of **5.5** (2-minute data)
   and **5.3** (full-frame). That is no more than at random periods: the same test at 141 random periods between
   2.5 and 3.2 d gives a median of 8.3 and a 95th percentile of 14.0 (2-minute), and 5.5 and 11.6 (full-frame).
   The upside-down residual at 2.835 d scores 1.4 and 16.7. The leftover noise is uneven (starspots on a contact
   binary), so these values are only a reference scale. Source: `data/residual_vs_other_periods.json`, figure
   `figures/fold_2835.png` (right).
4. **Which star varies.** The 32% swing has to come from BB Men. All catalogued neighbours together give 1.9% of the
   light in the TESS aperture (TIC contamination ratio 0.0187), and the brightest Gaia star within 30" is G = 15.8,
   24" away. Gaia, whose images are 100 times sharper than TESS's, also sees the eclipses on BB Men itself. A
   pixel test would add nothing here, so it was not run.
5. **The 0.515-d signal** in the earlier search is twice the binary's period (2 x 0.2577 = 0.5154 d). It is the
   binary, not a second system.

## A side result: BB Men's eclipses are drifting (lead for Gaia DR4)

Gaia DR3 gives BB Men an **acceleration solution**: its path across the sky curves, with significance 20.8
(`nss_acceleration_astro`, Acceleration9). Its Gaia measurement scatter is also high (RUWE 3.2). A curving path is
what a third star on a long orbit produces. Bashi & Tokovinin 2024 (2024A&A...692A.247B) list BB Men among Gaia
accelerated sources whose radial-velocity spread points to a close inner binary, the pattern of a possible
hierarchical triple. Pilecki et al. 2007 (2007MNRAS.378..757P) already found a fast period change in ASAS data.

We timed the binary's eclipses in every TESS sector, primary and secondary separately (`scripts/s03_eclipse_timing.py`,
`data/eclipse_times_by_sector.txt`). Starspots shift the two eclipses in opposite directions; a real change in the
orbit shifts both the same way. That comparison is the "branch test" of Pilecki et al. 2007.

- The two eclipses differ by 41 s on average (rms), from spots. Both move together by **about 35 minutes** between
  2018 and 2025 against a steady 0.2577053-d clock (figure `figures/eclipse_times.png`). So the drift is in the
  orbit's timing, not in the spots.
- A steady period does not fit (chi-square 9,583 for 39 degrees of freedom). A steadily changing period (a parabola,
  the usual pattern from mass flowing between the stars) does not fit either (458 for 38). Parabola plus one repeating
  wobble fits to the noise level (39 for 35): wobble period about **1,870 days (5.1 years)**, amplitude about **235 s**
  (`data/eclipse_timing_summary.json`, `scripts/s04_timing_fit.py`).
- **How far to trust it:** not far. The wobble period was picked from 3,000 tried. The data cover only 1.4 wobbles,
  in four observing seasons. We ran no upside-down or planted-orbit check, and spots can also move timings on a scale
  of years. So this is a lead, not a third-star measurement.
- **What Gaia DR4 could show (written before its release on 2 Dec 2026):** if the wobble is the light-travel time
  across a third star's orbit, the binary moves about 235 light-seconds = 0.47 AU (times 1/sin i) around the
  system's centre every ~5 years. At BB Men's distance (parallax 4.98 mas, about 200 pc) that is a wobble of
  roughly **2 milliarcseconds or more** in the photocentre, less if the third star adds much light. DR4's 5.5 years of
  positions could then give an orbital solution with a period of about 4-6 years where DR3 had only an acceleration.
  No DR4 orbit, or one with a very different period, would count against the wobble reading.

**Update 3 Dec 2026 ([TTS-0160](../TTS-0160/README.md)): the forecast missed.** DR4 has no orbit and no
acceleration for BB Men, and Gaia's 2014-2019 brightness readings put the 2016 eclipses about 40 minutes away from
the parabola + cycle model above. The third-star reading is not supported.

## Suggested test improvements

- **Likely (adds to a known weakness):** the periodic search reports whole multiples of a strong, known short-period
  variable as new signals. Here the 2.835-d and 3.350-d signals were 11 and 13 times a 0.2577-d contact binary already
  in VSX, Gaia's eclipsing-binary table and NASA's TCE list. They failed other gates (second eclipse), so nothing
  wrong got through, but the "matches a known object" checks (G0b) compare periods only up to ratios of 10, against
  TOIs and TCEs, not VSX or Gaia's variable tables. Evidence: 2 of 2 new signals on this star (TTS-0034
  `data/run/triage.jsonl`). The cost of the obvious fix (count ratios up to ~20 against the star's own VSX/Gaia
  period) to real planets is unmeasured. It overlaps the existing ledger line on pulsating stars and other strong
  variables (pre-whitening), so it is noted there rather than as a new line.

## Files

- `scripts/s01_fold_and_residual.py`: loads the 2-minute and full-frame light curves (lccache), finds the binary
  period, subtracts the per-sector binary shape, box search of what is left. Writes `data/fold_and_residual.json`
  (and local `.npz` light curves, not committed: re-run the script to regenerate them).
- `scripts/s02_residual_vs_other_periods.py`: the 11 x P fold compared with 141 random periods and upside-down.
- `scripts/s03_eclipse_timing.py`: per-sector primary and secondary eclipse times (printed output saved as
  `data/eclipse_times_by_sector.txt`, columns: sector, source, eclipse, mid-time BTJD, O-C s, error s).
- `scripts/s04_timing_fit.py`: the timing fits. `scripts/s05_figures.py`: the two figures.
- `data/literature_lookup.json`: `tools/literature.py` output (SIMBAD timed out, HTTP 504, so SIMBAD names and
  references are *unmeasured*; we then searched ADS by hand for "BB Men": 3 full-text hits, one relevant,
  2017BAAA...59....1F, a photometric monitoring programme of binaries with changing periods).
- Verdicts table: run `2026-11-30_tts0091-bbmen-check_bd8a51` (sample `tts0091-bbmen-check`).
