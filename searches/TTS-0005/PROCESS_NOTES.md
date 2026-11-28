# Process notes: candidate 3 run (changes vs. the TIC 38699429 process)

Purpose: every gate (with its threshold) and every step added or changed relative
to the TIC 38699429 run, so it can be merged into the transit-trial process guide.
Gate names match candidate2/PROCESS_NOTES.md so the two runs can be merged.

## Sample (CHANGED: new star type)
- TESS-SPOC FFI light curves, sectors 1-86 (target lists archive.stsci.edu/hlsps/tess-spoc/target_lists/).
- K dwarfs: TIC Teff 3900-5200 K, radius < 0.9 Rsun, lumclass DWARF or logg > 4.3,
  distance < 150 pc, >= 10 sectors. 4,557 stars.
- No overlap with run 1 (M dwarfs, >= 20 sectors) or run 2 (M dwarfs, 10-19 sectors): disjoint by Teff.
- Light-curve URLs built directly from the HLSP path pattern instead of downloading the
  86 per-sector download scripts (faster, same files).

## Search (CHANGED for K dwarfs)
- Same semi-coherent box search (srch3), but durations scaled for K dwarfs:
  reference duration D0(P) = 0.13 d x (P/10 d)^(1/3) (was 0.065 d for M dwarfs);
  trial durations 0.33-1.5 x D0; period grid spacing scales with D0.
- Detrending window lengthened 0.5 d -> 0.75 d so 3-5 h K-dwarf transits are not eaten by the filter.

## Triage gates (code: scripts/gates.py; `python3 gates.py` runs the self-test that makes every gate fail on purpose)

| Gate | What | Threshold (run 3) |
|---|---|---|
| G0 search | strongest dip signal vs strongest signal in the same star's upside-down light curve; season spread; peak contrast | dip/bump ratio > null maximum (37.2); >= 2 seasons each > 15% of signal; no season >= 80%; contrast > 1.5 |
| G0b known | TOI, CTOI, NASA Exoplanet Archive planet, or any SPOC TCE on the same star | period ratio n/m (n,m <= 10) within 0.3% -> drop |
| G1 light curve | odd/even (errors from transit-to-transit scatter), secondary at phase 0.5, out-of-transit chi2, rotation alias, single-event share, weakest season, SNR | < 3 sigma; < 3 sigma; < 3; not P, 2P, P/2; < 0.3 of SNR^2; every season SNR > 2; SNR > 7 |
| G1b consistency (NEW) | median / mean of individual transit depths | > 0.5 |
| G2 transit count | individual transits observed | >= 3 |
| G3 size | radius from depth and stellar radius | < 8 Earth radii |
| G4 duration | observed / expected central-transit duration | 0.25 - 2.0 |
| G5 centroid | in-transit shift of SPOC flux-weighted centroid | < 3 sigma |

Every gate fails on empty input. Results per signal: data/gate_r2.csv (first failed gate), data/allpeaks.csv (G0, G0b for all 22,785 peaks).

## Expensive-test tooling changes
- TRICERATOPS 1.1.0 on Python 3.13: fbpca and memoization have no wheels; built from sdist with
  `setup.py build` and copied into site-packages; triceratops installed --no-deps.
- Patch 1 (same as run 1): pytransit evaluate_pv -> evaluate(k, ldc, t0, P, a, i, e, w).
- Patch 2 (CHANGED): Gaia background population read from the Heidelberg ARI Gaia DR3 TAP
  mirror (gaia.ari.uni-heidelberg.de/tap/sync) instead of VizieR; ESA archive still offline.

## Steps added or changed during this run
(appended as the run proceeds)
- ADDED (Derek, 2026-11-26): null distribution from the search itself. The identical search is run on every
  star's light curve turned upside down (flux -> 2 - flux), so dips become bumps and any "detection" is
  pure noise/systematics. The SDE detection threshold must sit ABOVE the maximum SDE of this null over all
  stars (not a number quoted from an old note); re-checked from the raw null output at triage time.
- ADDED (Derek): derive R* ourselves (Gaia DR3 parallax + 2MASS Ks, Mann et al. 2015 / Stefan-Boltzmann),
  not the TIC value; fit impact parameter b and compare transit-derived stellar density with the measured
  star. Grazing (b > ~0.9) or density mismatch > 3 sigma -> not called a planet.
- ADDED (Derek): every gate is made to fail once on purpose (a fake or known-bad input) to prove it can go red;
  every gate treats an empty input (no data, no transits, no sectors) as FAIL, never PASS.
- ADDED (Derek): headline numbers in the report are re-derived from raw output files by a separate script,
  not copied from a summary.
- ADDED (Derek): difference image states the faintest neighbour it can rule out within 1-2 TESS pixels
  (a 50%-deep EB must be <= ~0.7 x 10^(0.4 dm) ... i.e. quote the delta-mag limit).
- ADDED (Derek): SPOC TCE cross-match moved EARLY (gate G0b, alongside TOI/CTOI), not at the end.
- CHANGED (2026-11-26): from the vetting stage on, TESScut cutouts, Gaia cones, VSX, TOI/CTOI/TCE lists come
  from the shared cache (/mnt/project-files/shared-data, lccache). The search-stage light curves for this
  run were downloaded before the cache existed (own copies, same MAST files). lc.FetchError -> "unmeasured".
- FOUND + CHANGED (2026-11-26): the SDE statistic (peak height vs running median/MAD of the periodogram) breaks on
  active K dwarfs: the MAD can collapse to ~0 and SDE reaches 1e12 in both real and null runs. Replaced as the
  G0 detection statistic by the DIP/BUMP RATIO = (strongest dip signal at that period) / (strongest signal of
  any period in the same star's upside-down light curve). The null distribution of this ratio is the reverse
  (bump/dip) over all stars; the threshold must exceed its maximum.
- FOUND (2026-11-26): the first upside-down null was unfair. The real search clips upward outliers > 4 sigma
  (flares) but keeps dips; flipping the light curve turned flares into deep "dips" that were kept, inflating the
  null maximum to a ratio of 37. Null re-run (null v2) clips both directions at 4 sigma after flipping, so flares
  are removed exactly as in the real search. Both null maxima are reported.
- CHANGED: odd/even gate now takes its error bars from the scatter of individual transit depths instead of
  white-noise photometric errors. White-noise errors overstate significance on spotted, active K dwarfs: 26 of the
  top 31 signals "failed" odd/even at 4-17 sigma with white-noise errors but only 0.3-1.7 sigma with real scatter.
  (They then failed other gates anyway.)
- ADDED gate G1b "consistency": median single-transit depth / mean single-transit depth > 0.5. A real planet
  gives similar dips every orbit; signals built from a few large glitches give median << mean (0.1-0.46 seen).
  Self-tested to go red.
- Order change: TOI/CTOI/confirmed-planet/SPOC-TCE cross-match (G0b) runs before any vetting. 59 of the 90
  strongest signals were already known (recovered TOIs incl. TOI 1144, 1184, 1255, 1259, 4129...), which doubles
  as a sensitivity check.
- BUG FOUND + FIXED (2026-11-26) in the known-object gate G0b: it only matched periods at 1, 2, 3, 1/2, 1/3, 3/2, 2/3
  times a catalogued period. The search often locks onto 4x or 5x the true period (dips then appear at phase 0.2/0.25
  in the fold), so TOI 409.01 (FP, P=1.6998 d, found at 8.499 d) and TOI 284.01 (FP, P=1.3091 d, found at 5.236 d)
  slipped through as "new". Now matches any ratio n/m with n,m <= 10 (tolerance 0.3%). Self-test includes the 5x case.
  Lesson: always look at the FULL phase fold (not just the zoom on the transit) for repeated dips at other phases.
- ADDED "can it go green" check: the gates were run on 69 known planets/candidates (TOI PC/CP/KP and CTOIs) that the
  search recovered: 43 of 69 pass all gates (62%). Passing known planets have median/mean single-transit depth 0.87-1.10;
  junk signals 0.1-0.46. Failures of known planets are mostly the out-of-transit chi2 gate (3.0-7.2) and odd/even
  on very bright or very high-SNR stars (white-noise errors again) and secondary eclipses on CTOIs that may be EBs.
  So the gates are strict: they lose more than a third of real planets.
  (These two numbers were first written as 45/69 and 0.83 from reading a table by eye; scripts/headline.py,
  which re-derives them from the raw files, gave 43/69 and 0.87. Exactly the kind of slip Derek warned about.) Recorded so later runs can loosen G1's
  out-of-transit test (use red-noise errors there too).

## Final thresholds and outcome (re-derived by scripts/headline.py -> data/headline_numbers.txt)
- Null maximum bump/dip ratio: 37.2 (null v1), 36.7 (null v2, flares clipped). So flares were NOT what inflated it.
  The top null stars show real periodic BRIGHTENINGS (e.g. TIC 38459686 at 1.024 d, the CTOI host TIC 233629963 at its
  own period): the upside-down null contains genuine astrophysics, so its maximum is a conservative (high) threshold.
  Recommendation for the next run: add an injection-recovery test (fake transits in real light curves) to measure
  what the gates actually catch, rather than relying only on the inverted null.
- Above the null maximum: 13 signals in 7 stars, all already known (TOI 1144.01, 1759.01, 4129.01 and SPOC TCEs).
- Below it (ratio > 2, 195 signals new at the time of vetting): 0 pass the cheap gates.
- Null v2 per-star ratios are NOT usable as a detection statistic: symmetric 4-sigma clipping erases the variability of
  strongly variable stars, so real/null-v2 ratios reach 95 on junk (TIC 232633119, 293968698; both fail G1 with
  out-of-transit chi2 ~1000-3600). Only its maximum (distribution) is used.
- Outcome: clean negative. No expensive tests (pixel, TRICERATOPS, archival, Gaia) were run, as designed.
- Side note: the eclipsing binaries seen among the new-at-the-time signals (TIC 259006174, 40340867, 382302241,
  199667092) all turn out to be already known (SPOC TCEs or TOI 151.01 FP) once the alias fix is applied. Nothing new there either.
