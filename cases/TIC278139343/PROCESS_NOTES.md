# Process notes: candidate 2 run (changes vs. the TIC 38699429 process)

Purpose: list every gate (with its threshold) and every step that was added or
changed relative to the TIC 38699429 run, so it can be merged into the
transit-trial process guide and scaled up.

## Sample
- TESS-SPOC FFI light curves (sectors 1-86), M dwarfs: TIC Teff < 3900 K,
  radius < 0.6 Rsun, luminosity class DWARF.
- CHANGED: 10-19 sectors per star (first run used >= 20 sectors). 3,821 stars.
  No overlap with the first run's 4,028 stars.

## Triage gates (cheap first; a candidate that fails any gate is dropped and the
## reason is logged in `data/gate_log.csv`)

| Gate | What | Threshold | Cost |
|---|---|---|---|
| G0 search | Semi-coherent box search, strongest peak per star | SDE > 9; >= 2 seasons each giving > 15% of the signal; no season > 80%; peak/noise contrast > 1.5 | automatic |
| G0b known | Not already a TOI, CTOI or catalogued planet at the same period (or 1/2, 2, 1/3, 3x) | period match within 0.3% | automatic |
| G1 light-curve vetting | odd/even depth, secondary at phase 0.5, out-of-transit structure, rotation alias, single-event dominance, per-season detection, SNR | odd-even < 3 sigma; secondary < 3 sigma; folded OOT chi2/dof < 3; rotation period not equal to P, 2P, P/2; no event > 30% of total SNR; every season SNR > 2; total SNR > 7 | ~seconds per star |
| G2 transit count (NEW explicit gate) | individual transits observed | >= 3 | automatic |
| G3 physical size (NEW) | radius implied by depth and TIC stellar radius (undiluted) | Rp < 8 Earth radii (anything larger is not a small-planet lead worth the expensive tests) | automatic |
| G4 duration vs star (NEW) | observed duration vs duration expected for a central transit of the TIC star at this period | ratio 0.25-2.0 (too long = background giant/EB; very short is still allowed as grazing, down to 0.25) | automatic |
| G5 eye check | phase-folded plot looks like a transit (flat-bottomed or U), not a sinusoid, step or single glitch | human-style visual check of a one-page plot per survivor | minutes |
| G6 neighbours / pixels | PSF-fit difference imaging (TESScut) on target and all Gaia stars within ~2.5 arcmin | dip must sit on target; any neighbour fit > 3 sigma that could host the eclipse = drop | ~10 min per star |
| G7 held-out data | new TESScut sectors not used by the search (s87+) | dip recovered at the predicted time and depth (within 2 sigma) when data exist | ~10 min per star |

Only candidates passing G0-G7 get the expensive battery: TRICERATOPS,
archival plates, Gaia companion check, transit shape (radius-ratio) test,
systematics nulls, NEOWISE, ADS/SIMBAD literature check.

## Steps added or changed during this run

1. NEW gate G0b-TCE: cross-match against all 342,199 SPOC TCEs (133 DV
   tce-stats files, sectors 1 to latest) before any vetting. A period match
   (0.3%, incl. 1/3-3x harmonics) means SPOC already flagged it, so it is not
   new; dropped. (First run only did this at the end.)
2. NEW gate self-tests (`scripts/test_gates.py`): every gate is forced to fail
   once with a synthetic input to prove it can go red, and empty / NaN /
   missing inputs (no seasons, one season, NaN chi2, missing stellar radius)
   are checked to FAIL, never pass. Gates live in one file (`gatelib.py`) so
   the tested code is the code that runs.
3. CHANGED season gate: needs >= 2 seasons, each SNR > 2. A one-season star
   cannot pass, because it has no held-out season (an empty list used to be
   able to slip through as "min of nothing").
4. NEW null distribution from our own pipeline: the identical search + triage +
   gates run on flux-inverted light curves of all 3,821 stars. Anything found
   there is a false alarm by construction. The SDE threshold must sit above the
   inverted run's maximum among stars that pass the same gates; the number
   that pass is the expected false-alarm count. Recomputed for this run, not
   copied from the first run. (Inversion turns flares into dips, so this null
   is on the pessimistic side.)
5. NEW own stellar radius: R* derived independently from 2MASS Ks + Gaia DR3
   parallax (Mann et al. 2015 M_K-radius relation, Mann 2019 mass), not copied
   from TIC. Transit fit then reports impact parameter b and transit-derived
   stellar density, compared with the measured star; > 3 sigma disagreement
   or b > 0.9 (grazing) = flagged, not a clean candidate.
6. NEW faint-neighbour limit: from the difference image, state the faintest
   neighbour (delta-mag) that could still cause the dip and is not excluded
   within 1-2 TESS pixels (a 50% eclipse 7.5 mag fainter gives ~500 ppm).
7. NEW re-derivation rule: every headline number in the report is recomputed
   from the raw script output files (listed next to each number), never copied
   from an earlier summary.
8. FIXED bug in the old pixel script (`scripts/pix.py` from run 1): inside the
   sector loop the PSF width variable `s` overwrote the sector number, so the
   per-sector labels in `pix_*.json` are PSF widths, not sectors. Its noise
   estimate (scatter of only 3-5 per-transit difference images per sector)
   also gave wildly unstable error bars (0.05 to 119 for the same star). The
   TIC 38699429 verdict does not rest on this script (the falsification
   thread's own PSF photometry and two-source fit carry it), but the script
   should not be reused as-is.
9. NEW pixel test, replacing it (`scripts/diffcen.py`, `scripts/hostfit.py`):
   - every pixel detrended with transits masked; per-pixel noise from the
     out-of-transit scatter / sqrt(N in-transit);
   - the dip's position is measured relative to the target's own measured
     position in the same image (removes WCS / pointing errors), turned into an
     East/North sky offset and averaged over all sectors (sectors have
     different orientations, so a real offset points the same way on the sky
     every time, while artefacts don't);
   - "host fit": the difference image is fitted with one PSF fixed at each Gaia
     star within 60" (proper motion applied); chi2 summed over sectors; the star
     with the lowest chi2 hosts the dip;
   - CONTROL (make it go red/green on purpose): a fake dip injected exactly on
     the target, with the real per-pixel noise, must come back on the target
     (`hostfit_ctrl.py`). It does (target best, next star worse by d-chi2 18.5).
10. NEW cheap check before pixel work: if SPOC made a TCE, read its
    difference-image centroid offset (`tce_dicco_msky` and the RA/Dec parts).
    For TIC 278139343 SPOC already reported 23.7 +- 10.5" in the same
    direction we later measured.
11. NEW: the transit fit reports b and the transit-implied stellar density next
    to the independently measured density (point 5); a grazing b ~ 1 together
    with a density far below the measured one is treated as a red flag (the
    dip is likely diluted light from another star, or an EB).

## Outcome of the gates on this run
See `data/gate_log.csv` (one row per shortlisted star, first failed gate).
234 shortlisted after G0. G0b SPOC TCE 76, G1 OOT chi2 65, G1 secondary 59,
G1 SNR 16, G1 single event 9, G1 odd-even 6, G1 seasons 3. Zero passed all.
One star (TIC 278139343) failed only the TCE gate; it was taken through the
expensive tests as a deliberate check of whether "TCE but never a TOI" leads
are worth following. It failed G6 (pixels) and the density test.

## Data access for future runs
From 2026-11-26 the project has a shared download cache (`/mnt/project-files/shared-data`,
`import lccache as lc`). This run's downloads were made before it existed (own copies
of TESS-SPOC FFI light curves, TESScut cutouts and SPOC TCE tables). Future runs
should pull light curves, cutouts, Gaia, TOI/CTOI/TCE lists through it, quote the
`fetched_utc` date of the novelty lists, and log any `lc.FetchError` as
"unmeasured" (never as a pass or a fail).

## Null and completeness results (added after the runs finished)
12. Null result: whole pipeline on flux-inverted data -> 202 shortlisted, 0 pass all
    gates (`data/null_summary.json`, `data/gate_log_inv.csv`). The SDE cut alone is NOT
    a valid threshold (inverted top-peak SDE max 984, 99th percentile 113, mostly
    flares). The threshold that controls false alarms is the full gate chain.
13. NEW per-run completeness check: recover the known TOIs in *this* sample, not
    quote run 1's figure. This run: 12 of 24 (run 1: 52 of 58). Causes found:
    - `srch3.sde()` zeroes the last 300 grid points; for stars whose longest season is
      one sector the grid is coarse, so this blanks P > ~28 d (P > 36 d at 100-d
      seasons). FIX: blank a fixed fraction of the period range, not 300 points.
    - The semi-coherent (per-season) scoring suits the continuous-viewing zones; stars
      with 1-2-sector seasons give <= 2 transits per season at P > 13 d. FIX: add a
      fully coherent search for stars with short seasons.
    - Only 5 peaks per star, so extra planets in multi-planet systems are missed
      (TOI 2267). FIX: keep 10 peaks, mask the found signal and search again.
