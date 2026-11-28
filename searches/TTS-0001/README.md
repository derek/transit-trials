# Reproducibility package: two new eclipsing binaries in public TESS data

This package covers TIC 53820968 (P = 4.992027 d) and TIC 64143368 (P = 6.620050 d), found on 2026-11-24.

## What was done and by whom
The analysis was done by an AI assistant (Claude, Anthropic): it wrote and ran every script here, at Derek's request. Derek reviews the results and is the submitter.
No photometry was created or edited by hand. Every number traces to unmodified public data:
- TESS-SPOC FFI light curves (MAST HLSP `tess-spoc`, PDCSAP_FLUX, QUALITY == 0)
- TESScut FFI cutouts (MAST astrocut, FLUX, QUALITY == 0)
- ASAS-3 V photometry (grades A/B)
- Gaia DR3, the TIC v8.2, and catalogue tables (VSX, VizieR, SIMBAD, IOP machine-readable tables).

The scripts were written for research, not packaged as a library. They run from one working directory and use relative paths
(`lc/` for the TESS-SPOC light curves, `cut/` for the TESScut cutouts). Several later scripts hard-code periods and epochs found by earlier ones.
Those values are listed below, so each step can be checked on its own.

## Software
Python 3.13.18. Package versions are in `requirements.txt`: numpy 2.5.3, scipy 1.18.1, astropy 8.0.3, astroquery 0.4.11, matplotlib 3.11.2, pandas 3.0.5, requests 2.34.2.
Main algorithms:
- `astropy.timeseries.BoxLeastSquares` for the eclipse search and period refinement
- `astropy.timeseries.LombScargle` for the periodogram
- `scipy.optimize.curve_fit` (Gaussian plus linear-trend model) for individual eclipse times
- `numpy.polyfit` for linear ephemerides
- `scipy.ndimage.median_filter` for detrending
- `astropy.wcs` for pixel-to-sky positions in the difference images
- `astropy.coordinates` for proper-motion propagation and BJD to HJD conversion

## Pipeline, in run order
| Step | Script | What it does | Output |
|---|---|---|---|
| 1 | `q2.py` | Lists the TESS-SPOC FFI light curves (sectors 33–34) within 3° of RA 105°, Dec −30° | `data/uris.txt` (3,907 files; download each from `https://mast.stsci.edu/api/v0.1/Download/file?uri=<uri>` into `lc/`) |
| 2 | `search.py` | Per star: quality mask, sector-normalise, 30-min bins, 1-day median detrend, BLS over 0.3–25 d (8,000 periods, durations 0.04/0.08/0.15 d), Lomb-Scargle | `data/bls.csv` (2,255 stars) |
| 3 | `cats.py`, `xm.py` | Cross-match against VSX (HEASARC copy, 18 Oct 2026), Gaia DR3 variability, the TOI list, Prša+2022, Justesen & Albrecht 2021 and Kostov+2025 (TTT) | `data/xm2.csv` |
| 4 | `plot.py`, `vet.py`, `raw.py` | Phase-fold and inspect candidates with SNR > 15 and SDE > 7; refine periods | `data/vet.csv`, `figures/` |
| 5 | `diff.py`, `loc.py`, `diff2.py` | Difference imaging (in-eclipse minus out-of-eclipse) on TESScut cutouts; centroid compared with Gaia positions, in every sector | printed offsets (in the report) |
| 6 | `phot.py`, `deblend.py` | Pixel photometry at each source; deblended depth = total difference-image flux / TIC-predicted TESS flux (zero point T = 20.44) | depths 38% and 34% for TIC 64143368 |
| 7 | `ids.py`, `simbad.py`, `vizcheck.py`, `parsev.py`, `ads_search.py` | Identifiers, plus novelty checks: SIMBAD, a full VizieR sweep at 4", and ADS full text (needs `ADS_API_TOKEN`) | `data/final_ids.csv` |
| 8 | `times.py`, `eph.py`, `oos.py`, `aps.py` | Individual eclipse times; out-of-sample check (2020–21 ephemeris tested on 2019, 2023, 2025, 2026 data); full-baseline ephemeris; apsidal-motion check | `data/eclipse_times_*.csv`, `data/tesscut_photometry_*.csv` |
| 9 | `oddeven.py`, `Esec.py` | Odd/even depth test; secondary-eclipse test | printed |
| 10 | `asas.py` | ASAS-3 V data folded on the TESS ephemeris | `data/asas3_V_*.csv` |
| 11 | `vsx2.py` | VSX phase plots and Pan-STARRS1 finding charts | `../vsx-drafts/*.png` |

## Key derived values (inputs to later scripts)
| Star | P (d) | T0 (BTJD) | Secondary phase | Photometry used |
|---|---|---|---|---|
| TIC 53820968 | 4.992027 | 2202.2618 | 0.500 | SPOC PDCSAP (s33–34); TESScut 3×3 aperture for other sectors |
| TIC 64143368 | 6.620050 | 2203.9768 | 0.5248 | TESScut single pixel at the Gaia position (the star has no SPOC light curve of its own) |

## Falsification pass (summary)
Four candidates came out of step 4. Two (TIC 65538814, TIC 96795845) turned out to be published already (IJspeert et al. 2021, 2024) and were dropped.
The two survivors passed every test:
- Pixel centroid on the target in every sector (7–9 sectors)
- Odd and even eclipses of equal depth
- Real secondary eclipses present
- No shared period with other stars in the field
- Every predicted eclipse found in 2019, 2023, 2025 and 2026 data (up to 424 and 322 cycles ahead)
- No prior identification in VSX, SIMBAD, a full VizieR sweep or ADS full text. Both appear only in the unvetted Kostov+2025 Table 2, which gives no period.

## Known limitations
- TESS pixels are 21"; TIC 64143368's photometry and depths rely on deblending (±0.05 mag).
- The V-band ranges assume the TESS-band eclipse amplitudes.
- ASAS-SN, ATLAS and ZTF photometry were not used: the ASAS-SN server was unreachable from the analysis environment, ATLAS needs an account, and ZTF saturates at these magnitudes.
- BLS SDE thresholds missed at least one known long-period eclipsing binary in the field. The search was not complete, so no completeness statistics are claimed.
