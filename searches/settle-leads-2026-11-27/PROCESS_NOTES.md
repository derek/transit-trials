# Process notes: settle-leads run, 2026-11-27

New or changed steps, for the guide (Derek's standing rule).

## New: extend eclipse timing with old ground-based surveys
- For a timing drift too slow for TESS, look for pre-TESS photometry. ASAS-3 (2000-2009, V < 13, declination < +28°) is
  reachable without a login: `https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?<ASAS id>,asas3`.
- Method: build an eclipse template from TESS (eclipses aligned on their measured times), then fit one time shift per ASAS
  season bin (depth scale and zero point free; errors by bootstrap). Pick the aperture with the smallest out-of-eclipse scatter;
  use grades A and B. ASAS times are HJD in UTC: add 64-65 s to compare with TESS (BJD in TDB).
- Would it fool us? Three controls: (1) hindcast: fit TESS only, then score the old points with nothing adjusted;
  (2) leave out each old season; (3) hide the best-fit orbit at the real dates and recover it.
- Time each TESS sector in every pipeline (2-minute, TESS-SPOC, QLP). They agreed to 0.1 minutes here and filled gaps.

## New: brightness check for a heavy third star
- A timing orbit gives a minimum mass. If that is about a solar mass or more, the star must add light. Check two ways:
  third light in a two-star eclipse fit (and how much worse zero is), and Gaia's absolute brightness against the pair's
  brightness from the fitted radii. Agreement is support; no extra light would contradict the third star (or mean a dark one).
- This is the `luminosity` test applied to a triple; it had not been run on the triples.

## New check: calibrated two-host pixel comparison (`scripts/pixel/s_pix_cal.py`, `cal_sum.py`)
- When the standard host fit's target control wobbles, inject fakes of the real lost light on the target **and** on the named
  neighbour at 3-5 other orbital phases, and compare the real dip's score (chi2 neighbour − chi2 target) with both sets.
- Reading used here: neighbour excluded if the real dip is > 3 scatters from the neighbour fakes and < 3 from the target
  fakes. If the two fake sets overlap, the test has no power: unmeasured.
- It is its own fail-on-purpose test: the fakes on the neighbour must come back looking like the neighbour (they did for
  TOI-7900, 7879 and 7930; they did not separate for TOI-7673).
- Not a toolkit gate. Promoting it to `tools/transit` would be a testing-flow PR (frozen cutoff, test in `tests/`, deep
  scorecard). Three fakes per side is thin; use five or more.
- Cost: about 9 minutes per fake for a 44-sector star on one core.

## Changed: use every sector for the pixel test
- The batch re-vet sub-sampled to 16 sectors. With all of them (up to 33 usable) no verdict changed, so sub-sampling was
  not the limit; scattered light is. Many sectors carry almost no weight.

## Notes
- TESScut cutouts are cached forever, so a half-released sector (110) stays half. To check for the rest, download a fresh
  cutout to a scratch folder and compare time ranges; never edit the cache.
- NSC DR2 on Data Lab TAP: `q3c_radial_query` is rejected by the parser; use a coordinate box. `nsc_dr2.meas` has no `exptime`.
- ADS full-text search returned 0 hits for every name of TIC 167304040 on 27 Nov although SIMBAD lists 19 papers; SIMBAD's
  reference table (`has_ref` joined to `ref` on `oidbib`) was used instead.
- A two-star eclipse fit on 18,500 points takes about 20 minutes; give the time-shift parameter room (±0.06 d) or it sits on its bound.

## Added later on 27 Nov: weigh an eclipsing pair from archive spectra before quoting a third star's mass
- **Why:** the third star's minimum mass depends on the pair's mass. We had assumed 2.4 to 2.8 Suns from the temperature; one public spectrum gave 1.9, which moved the minimum from 1.2 to 1.0 Suns.
- **Step:** look up GALAH, RAVE, TESS-HERMES and the Gaia DR3 two-body orbit tables (VizieR J/MNRAS/506/150, III/283, J/MNRAS/473/2004, I/357) for every eclipsing-binary case. If a high-resolution spectrum exists, download it (GALAH: Data Central) and cross-correlate it with a sharp-lined single star of similar temperature from the same survey. Two peaks give the velocity gap; the eclipse fit's phase and orbit shape turn it into the full swing and the pair's mass.
- **Checks built in:** compare with Gaia's velocity swings and centre velocity when Gaia has a double-lined solution (its period can be wrong, as here: 0.756 d against 5.819 d). A survey's single-star velocity, temperature and metallicity for such a star are not to be trusted.
- **Third lines:** plant fake third stars in the line profile at several strengths, positions and line widths before saying "no third star seen". Here only a slow rotator would have been found, so the result is *unmeasured* for a fast one.
- Code: `cases/TIC167304040/spectrum/` (`line_profile.py`, `masses.py`). New test names in the shared table: `spectrum.double_lined`, `spectrum.third_lines`.
