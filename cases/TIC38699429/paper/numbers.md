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
| TRICERATOPS FPP 0.17/0.19, NFPP 0.10/0.13, on-target 0.075 | | recomputed from `data/triceratops_run1.txt`, `run2.txt` scenario tables | this run, from earlier raw output |
| No TCE match | | `falsify/data/tce_hits.csv` (all ephemeris matches in SPOC TCE lists; target absent) | raw file, earlier run |
| Next transit times | | `paper/scripts/ephem.py` → `paper/data/next_transits.json` | this run |

Four items are still taken from earlier summaries (marked in bold). They are supporting checks,
not headline numbers, but should be re-derived before any journal submission.
