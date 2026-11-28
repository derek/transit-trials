# Where every number in the paper comes from

Rule from this run: each headline number is recomputed from raw output, or read straight from an
earlier run's raw output file, never copied from a summary. Paths are relative to
`discovery-tess-planets/`. "This run" means recomputed on 2026-11-26.

| Number in paper | Value | Source | Status |
|---|---|---|---|
| Distance, M_Ks, R*, M*, density | 57.35 pc, 8.616, 0.166 Rsun, 0.137 Msun, 42.3 g/cc | `paper/scripts/stellar.py` → `paper/data/stellar.json` (2MASS from VizieR CfA mirror, Gaia parallax from `falsify/data/gaia_field.csv`) | this run |
| Teff | 2960 / 2970 K | `stellar.py` (Pecaut & Mamajek table `paper/data/eem.txt`) | this run |
| P, T0, k, b, density, T14, a/R, depth | see paper | `paper/scripts/tfit.py` → `paper/data/tfit.json`, chain `tfit_chain.npy` (16,000 steps × 40 walkers, autocorrelation ≤ 337 steps) | this run |
| Rp, a, S, Teq | 3.07 Re, 0.0520 AU, 0.71, 256 K | arithmetic from `tfit.json` + `stellar.json` (k × R*, Kepler's law with M*, L = R²(T/5772)⁴) | this run |
| Season depths, χ² 4.7/3 | 2.64/2.93/2.77/3.07% | `paper/scripts/depths.py` → `paper/data/depths.json` | this run |
| Single-sector S/N (median 5.7, 1/24 > 7.1, combined ~28) | | `paper/scripts/cdpp.py` → `paper/data/cdpp_mes.json` (TESS-SPOC headers, CDPP2_0) | this run |
| CROWDSAP 0.55-0.81 | | same headers | this run |
| SDE 127 | | `data/res_M.jsonl` (original search raw output) | raw file, earlier run |
| Search null | see paper | `paper/scripts/nullsearch.py` → `paper/data/null_search*.jsonl` | this run |
| LEO-Vetter MES 29.2 / 24.3 / 17.6, pass | | `paper/scripts/leo.py` → `paper/data/leo_vetter.json` | this run |
| Injection results | | `paper/scripts/inject.py` → `paper/data/inject_fail.json`; `shapetest.py` → `shapetest.json` | this run |
| Shape Δχ² (7.3/17.9/29.6/42.2; V 55.8) | | `paper/data/shapetest.json` | this run |
| β ≤ 1.44 | | `paper/scripts/rednoise.py` → `paper/data/rednoise.json` | this run |
| Pixel dip amplitudes 2.63±0.18, −0.03±0.14, 0.00±0.12 | | recomputed from `falsify/data/diffimg.csv` (weighted mean, errors × √χ²ν) | this run, from earlier raw table |
| Centroid offset (+0.4±1.1, −2.2±0.8)″ | | recomputed from `falsify/data/directcen.npy` | this run, from earlier raw array |
| No dip on the 41-48″ stars; 6.6-16% eclipses needed | | earlier pixel test (`data/pix_38699429.json` and the vetting report) | **from earlier run's report, not re-derived** |
| DSS 1983/1997 plates empty to RP≈19 | | earlier falsification pass (`falsify/scripts/archival*.py`, figure `falsify/figures/archival.png`) | **from earlier run, not re-derived** |
| 0.34 mag above main sequence, 7th percentile | | earlier falsification pass (`falsify/data/cmd_sample.csv`) | **from earlier run's report, not re-derived** |
| No common-proper-motion companion within 1° | | earlier search thread | **from earlier run's summary, not re-derived** |
| Gaia metric percentiles vs 4,882 peers | | `paper/scripts/gaiapeers.py` → `paper/data/gaia_peers.json` | this run |
| VHS: nothing 2.4-12″ | | VizieR II/367/vhs_dr5 cone, queried this run | this run |
| Companion-host Δχ² | | `paper/scripts/comphost.py` → `paper/data/comphost.json` | this run |
| TRICERATOPS FPP 0.0144 ± 0.0022 (0.0105-0.0173), NFPP 0.0053 ± 0.0008 (0.0041-0.0071), 20 runs; inputs; scenario shares | | `paper/data/triceratops_20runs_2026-11-27.json` (`runs`, `FPP_sd`, `NFPP_sd`, `inputs`, `top`); mean and scatter recomputed from the 20 `runs` pairs. Made 2026-11-27 with the toolkit's new TRICERATOPS path (final fit, one cadence, Gaia field stars restored), which is in a toolkit pull request not yet merged when this was written | 2026-11-27 revision |
| (superseded) TRICERATOPS FPP 0.17/0.19, on-target 0.075 | | `data/triceratops_run1.txt`, `run2.txt`; old ephemeris, 2.36% depth, 2-min exposure default, 2 runs | replaced, see row above |
| No TCE match in the 2-minute bulk lists | | `falsify/data/tce_hits.csv` (all ephemeris matches in SPOC TCE lists; target absent) | raw file, earlier run |
| TESS-SPOC full-frame TCE: P 11.71829 d, epoch 2970.0709, MES 11.9, 16 transits, depth 2.6-2.7% (b ≤ 0.5), not EB, offset 4.5 ± 3.0″ (RA −3.0 ± 3.1, Dec +3.3 ± 2.9), report dated 2024-09-14 | | `paper/data/tess_spoc_ffi_dv.json` (read from the DV XML on MAST, 2026-11-27) | 2026-11-27 revision |
| Eccentricity factors 0.74-1.35 (e = 0.1), 0.40-2.5 (e = 0.3); e ≥ 0.06 for a density ratio of 1.18 | | arithmetic: (1 ± e)³/(1 − e²)^1.5; ratio 50.0/42.3 from `tfit.json` and `stellar.json`; e_min = (r^⅔ − 1)/(r^⅔ + 1) | 2026-11-27 revision |
| Depth by method 2.3-2.9%, Rp 2.7-3.1 Re | | 2.89% `tfit.json`; 2.6-2.7% `tess_spoc_ffi_dv.json` (fixed-b fits); 2.54% `leo_vetter.json`; 2.3-2.5% toolkit fits of 2026-11-27 (k = 0.151-0.156; one is the `inputs.depth` in `triceratops_20runs_2026-11-27.json`); Rp = sqrt(depth) × 0.166 Rsun | 2026-11-27 revision |
| Companion-host significances after red-noise scaling (≥ 3.5σ at ≤ 0.09 Msun; 2.2-2.4σ at 0.095-0.10; 1.8-2.0σ at 0.11-0.13) | | sqrt(Δχ² / 2.1) from `comphost.json` | 2026-11-27 revision |
| Secondary-eclipse statistic 3.3σ, upward 4.0σ | | `leo_vetter.json` (`all`: sig_sec, sig_pos) | 2026-11-27 revision |
| Next transit times | | `paper/scripts/ephem.py` → `paper/data/next_transits.json` | this run |

Four items are still taken from earlier summaries (marked in bold). They are supporting checks,
not headline numbers, but should be re-derived before any journal submission.

## Revision of 2026-11-27 (after the referee-style review)

Changed in the paper: the "no TCE exists" claim (wrong; NASA's full-frame search has a TCE), the
false-positive score (new 20-run value), the circular-orbit assumption (now stated, with what it
limits), the radius (a range across photometric methods next to the statistical error), the
declination offset of the dip (now discussed), the companion-host significances (recomputed), and
the title ("Temperate" instead of "Habitable-Zone").

Not done yet, and said so in the text: the density and companion-host tests with eccentricity free;
an injected dip of known depth in the PSF photometry; a TRICERATOPS run on the PSF light curve itself.
The review's other points (describing the search, re-deriving the four items above from raw data,
context from other M-dwarf planets, transit-timing) are also still open:
the referee review (kept outside the public repo).
