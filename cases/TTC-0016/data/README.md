# Data for the TIC 278139343 case (search run 2)

## Committed
| File | What it is |
| --- | --- |
| `targets_M10.csv` | The 3,821 red dwarfs searched (10-19 TESS-SPOC sectors) |
| `shortlist10.csv`, `shortlist10_inv.csv` | Signals that passed the search stage (real data / flipped data) |
| `vet10.jsonl`, `vet10_inv.jsonl` | Light-curve vetting numbers for every shortlisted signal |
| `gate_log.csv`, `gate_log_inv.csv` | First failed gate per signal (real / flipped) |
| `null_summary.json` | Flipped-data (false-alarm) summary |
| `recovery_toi.csv` | Which known TOIs the search found (completeness check) |
| `diffcen.json` | Per-sector difference-image offsets and depths for TIC 278139343 |
| `hostfit.csv`, `hostfit_injected_control.csv` | Which Gaia star best explains the dip; the same with a fake dip on the target |
| `pix_278139343.json` | Old pixel script output (see the bug note in `scripts/pix.py`) |
| `fit_278139343.json`, `fit.log` | MCMC transit fit (b, a/R*, implied stellar density) |

## Not committed, and how to regenerate
| File | Size | How to get it back |
| --- | --- | --- |
| `res_M10.jsonl`, `res_M10_inv.jsonl` | 9 MB each | Full search output; re-run `scripts/srch3.py` / `scripts/srch_inv.py` over the light curves |
| `lcs/<TIC>.npz` | 49,692 FITS files | TESS-SPOC FFI light curves; `scripts/fetch.py` (or the project's shared data cache) |
| `star_samples.npy` | 2.3 MB | Monte Carlo radius/mass/density samples; 2MASS Ks 10.775 +- 0.021 and Gaia DR3 parallax 11.846 +- 0.012 mas, Mann et al. 2015 / 2019 relations |
| `tce_all.csv` | 342,199 rows | All SPOC TCE stats files from `archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html` |
| TESScut cut-outs | 23 sectors | `mast.stsci.edu/tesscut/api/v0.1/astrocut`, 11x11 px |

Novelty lists (ExoFOP TOI and CTOI, NASA Exoplanet Archive, SPOC TCEs) were downloaded on 25 Nov 2026.
