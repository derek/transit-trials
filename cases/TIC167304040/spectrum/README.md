# Spectrum check of TIC 167304040 (27 Nov 2026)

One public GALAH DR3 spectrum (sobject 170115004701185, 15 Jan 2017) was cross-correlated with the GALAH spectrum of a sharp-lined single star (171228002101151).

**Result:** two line systems 43.6 ± 0.9 km/s apart in all four bands (the two eclipsing stars). Pair mass about 1.9 Suns. No third line system; the test could only have found a slow rotator.

Files:
- `ccf.py`, `line_profile.py`: cross-correlation, fits with 1, 2 and 3 stars, and the planted-third-star test. Writes `ccf_fit.json` and `third_line_injection.json`.
- `masses.py`: orbital phase of the exposure, velocity swing, pair mass, third star's minimum mass, brightness check. Writes `spectro.json`.
- `figure.py`: `../figures/TIC167304040_line_profile.png`.
- `write_verdicts.py`: rows in the shared verdicts table (run `2026-11-27_settle-leads-spectrum_9e74c3`).
- `provenance.json`.

The spectra are not committed. Download the four bands (B, V, R, I) of each star as `galah_<band>.fits` and `tpl_<band>.fits`:

    https://datacentral.org.au/vo/slink/links?ID=170115004701185&DR=galah_dr3&IDX=0&FILT=B&RESPONSEFORMAT=fits
    https://datacentral.org.au/vo/slink/links?ID=171228002101151&DR=galah_dr3&IDX=0&FILT=B&RESPONSEFORMAT=fits

Catalogue values (GALAH DR3, RAVE DR6, TESS-HERMES, Gaia DR3 orbit) came from VizieR on 27 Nov 2026: J/MNRAS/506/150, III/283, J/MNRAS/473/2004, I/357/tbosb2.
