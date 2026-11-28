# TOI-7871.01 (TIC 279475441): numbers re-derived from raw output

Written by `scripts/rederive.py`. Every value is recomputed from the named file.

| Quantity | Value | Source |
|---|---|---|
| Star radius (own) | 2.22 (+0.12/-0.11) Rsun | `star.json` |
| Star density (own) | 0.186 (0.150-0.228) g/cm3 | `star.json` |
| Distance | 789 pc | `star.json` |
| QLP points / sectors | 226302 / 41 | `lc_qlp.npz (local; regenerate with scripts/prep.py)` |
| Depth, QLP s1-s96 (1 h box) | 603 +- 35 ppm | `heldout.json` |
| Depth, QLP s97-s98 held out | 585 +- 77 ppm (SNR 7.6, 26 transits) | `heldout.json` |
| Free-density fit qlp: host density | 0.07 (0.06-0.10) g/cm3; grazing fraction 0.94 | `fit_qlp.json` |
| Fit with own density qlp: b, k, T14 | b 0.982 (0.970-1.030); k 0.034 (0.029-0.067); T14 1.77 h | `fit_qlp_rhoprior.json` |
|   implied size if on target (qlp) | 8.3 (7.1-16.3) Earth radii | `fit_qlp_rhoprior.json x star.json` |
| Free-density fit tess-spoc: host density | 2.83 (0.08-8.83) g/cm3; grazing fraction 0.25 | `fit_tess-spoc.json` |
| Fit with own density tess-spoc: b, k, T14 | b 0.967 (0.959-0.982); k 0.030 (0.028-0.035); T14 1.83 h | `fit_tess-spoc_rhoprior.json` |
|   implied size if on target (tess-spoc) | 7.2 (6.8-8.5) Earth radii | `fit_tess-spoc_rhoprior.json x star.json` |
| Host densities allowed by the shape (dchi2<9) | 0.04 to 10.00 g/cm3 | `hosts_qlp.json` |
| Companion-star hosts allowed (dchi2<9) | 0.3-1.2 Msun | `hosts_qlp.json` |
| Companion-star hosts excluded | <= 0.2 Msun | `hosts_qlp.json` |
| Dip position vs target (all sectors) | 3.6 +- 1.7 arcsec (2.1 sigma), 39 sectors | `diffcen_real_summary.json` |
| Best host in pixel fit | 5480434967561783936 (the target) | `hostfit_real.csv` |
| Next-best host | Gaia DR3 5480434963265320448, G 18.4, 15.0" away: worse by dchi2 88 | `hostfit_real.csv` |
| Faint-neighbour limit | dmag <= 8.05; 32 Gaia stars within 120" are bright enough; 0 of them not excluded by pixels (dchi2<25) | `gaia_120.csv, hostfit_real.csv` |
| Pixel control inj_target | offset 0.9 +- 0.8"; best host 5480434967561783936 (next dchi2 354) | `diffcen_inj_target_summary.json, hostfit_inj_target.csv` |
| Pixel control inj_nbr | offset 15.4 +- 0.9"; best host 5480434967561783040 (next dchi2 619) | `diffcen_inj_nbr_summary.json, hostfit_inj_nbr.csv` |
| Ellipsoidal amplitude tess-spoc | 3.9 +- 7.4 ppm -> companion < 1.9 Jupiter masses (3 sigma, a/R* 3.86); injected 200 ppm recovered as 203.9 | `ellip_tess-spoc_inj0.json, ellip_tess-spoc_inj200.json` |
| Beaming / reflection tess-spoc | 11.5 +- 19.7 / -10.3 +- 32.6 ppm | `ellip_tess-spoc_inj0.json` |
| Ellipsoidal amplitude qlp | 18.5 +- 9.8 ppm -> companion < 3.4 Jupiter masses (3 sigma, a/R* 3.86); injected 200 ppm recovered as 218.5 | `ellip_qlp_inj0.json, ellip_qlp_inj200.json` |
| Beaming / reflection qlp | 40.4 +- 29.3 / -33.2 +- 32.4 ppm | `ellip_qlp_inj0.json` |
| Gaia RV scatter limit | epoch std 6.2 km/s -> companion < 114 Jupiter masses (99%) | `Gaia DR3 radial_velocity_error, rv_nb_transits (lc.gaia_for_tic) via companion_gates.rv_gate` |
| Gaia RUWE vs peers | 1.75 = 84th percentile of 842 similar stars (97.7th pct 6.4) | `gaia_peers.json` |
| LEO-Vetter qlp:all | FA flag False, FP flag False, MES 17.5 | `leo_none.json` |
| LEO-Vetter qlp:s97-s98 held out | FA flag True, FP flag False, MES 7.1 | `leo_none.json` |
| LEO-Vetter tess-spoc:all | FA flag False, FP flag False, MES 15.7 | `leo_none.json` |
| LEO-Vetter go-red: oddeven | qlp:all: FA False FP True; tess-spoc:all: FA False FP True | `leo_oddeven.json` |
| LEO-Vetter go-red: secondary | qlp:all: FA False FP True; tess-spoc:all: FA False FP True | `leo_secondary.json` |
| LEO-Vetter go-red: vshape | qlp:all: FA True FP True; tess-spoc:all: FA True FP True | `leo_vshape.json` |
| LEO-Vetter go-red: big | qlp:all: FA True FP True; tess-spoc:all: FA True FP True | `leo_big.json` |
| LEO-Vetter go-red: empty | qlp:all: error -> unmeasured; tess-spoc:all: error -> unmeasured | `leo_empty.json` |
| TRICERATOPS FPP (raw, 3 runs) | 0.872, 0.874, 0.879 | `tri_s1.json, tri_s2.json, tri_s3.json` |
| TRICERATOPS FPP after removing scenarios our tests exclude | 0.840, 0.841, 0.843 | `tri_probs_s{1,2,3}.csv` |
| Biggest TRICERATOPS scenario | SEBx2P (61%): an eclipsing pair of stars, bound to the target, at twice the period | `tri_probs_s1.csv` |
| Other TOIs/CTOIs/TCEs/VSX within 10' | 0 / 0 / 0 / 0 (TOI list 2026-11-26) | `xmatch.json` |
