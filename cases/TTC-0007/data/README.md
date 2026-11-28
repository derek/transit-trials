# Data for the TIC 38699429 case

Small result files are committed here. Large raw files are not (over ~1 MB of binary data, or over 5 MB of anything).

## Committed
| File | What it is |
| --- | --- |
| `targets_M.csv` | The 4,028 red dwarfs searched (TIC ids and stellar parameters) |
| `peaks_all.csv` | Top periodogram peaks for every star |
| `shortlist.csv`, `shortlist2.csv` | Signals that stood out, before and after removing known planets |
| `vet1.jsonl`, `vet2.jsonl`, `pass1.csv`, `pass2.csv` | Automatic vetting results and survivors |
| `pix_<TIC>.json/.log`, `pix2_<TIC>.csv` | Pixel-level (which star is dimming?) fits for each survivor |
| `fit_38699429.json` | MCMC transit fit for TIC 38699429 |
| `triceratops_run1.txt`, `triceratops_run2.txt` | TRICERATOPS false-positive runs |

## Not committed, and how to regenerate
| File | Size | How to get it back |
| --- | --- | --- |
| `res_M.jsonl` | 7.5 MB | Full search output for all 4,028 stars. Re-run `scripts/srch3.py` over the light curves. |
| `tesscut_38699429.npz`, `tesscut_167088080.npz`, `tesscut_289623211.npz` | 5–7 MB each | Image cut-outs from MAST TESScut (`https://mast.stsci.edu/tesscut/api/v0.1/astrocut`). `scripts/pix.py` downloads and saves them. |
| `lcs/<TIC>.npz` | ~129,000 FITS files in total | TESS-SPOC FFI light curves. Per-sector target lists: `archive.stsci.edu/hlsps/tess-spoc/target_lists/sNNNN.csv`; download scripts: `archive.stsci.edu/hlsps/tess-spoc/download_scripts/`. `scripts/fetch.py` downloads and packs them. |
| `toi.csv`, `ctoi.csv`, `ps.csv` | small | ExoFOP TOI/CTOI lists (`exofop.ipac.caltech.edu/tess/download_toi.php?output=csv`, `download_ctoi.php?output=csv`) and NASA Exoplanet Archive `pscomppars` via TAP. Used by `scripts/triage.py`. |

`../falsify/data/lc_psf_det.npz` (8.8 MB) is also left out; see `../falsify/REPORT.md`.

Gaia ESA TAP was flaky during the work; VizieR catalogue I/358 is a working substitute.
