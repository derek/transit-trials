# Scripts

Research scripts, kept as they were run (terse, not packaged). Rough order:

1. `tic.py`: pick red dwarfs from the TESS Input Catalog
2. `fetch.py`: download TESS-SPOC light curves
3. `srch.py` → `srch2.py` → `srch3.py`: the transit search (later versions are faster, numba)
4. `triage.py`, `filt.py`, `vet.py`, `runvet.py`: remove known planets, automatic vetting
5. `inv.py`: flipped-data (inverted flux) test
6. `pix.py`, `pix2.py`, `comb.py`, `gaia.py`: pixel-level "which star is it?" tests
7. `oos.py`: out-of-sample check on newer TESScut sectors
8. `fit.py`: MCMC transit fit; `extra.py`: leave-one-season-out, aliases, aperture tests
9. `figs.py`: figures
10. `tri.py` (+ `TRICERATOPS_PATCHES.md`): false-positive probability; `dssplot.py`: archival photo check; `second.py`: second-planet and timing search

The independent falsification pass has its own scripts in `../falsify/scripts/`.

Requires Python 3 with numpy, scipy, pandas, astropy, astroquery, numba, wotan, batman-package, emcee, matplotlib, requests.
