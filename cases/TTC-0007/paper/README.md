# Round-3 tests for TIC 38699429.01

This folder holds the tests, data and figure behind the paper draft on this candidate, written 26 Nov 2026 and
revised 27 Nov 2026 after a referee-style review. The draft text itself is kept outside the public repository and
has not been submitted anywhere.

- `figures/fig1.*`: the folded transit and model fit, made by `scripts/fig.py`.
- `numbers.md`: where every fitted number comes from, what changed in the revision and what is still open.
- `PROCESS_NOTES.md`: the new steps this run added to the process, with thresholds and costs.
- `scripts/`, `data/`: every new test. Paths are relative to `scripts/`, and they assume the same layout as this case folder (`../../falsify/data/lc_psf_det.npz`, `../../scripts/srch3.py`).

Not committed (too large, can be rebuilt):
- `data/tfit_chain.npy` (6.6 MB MCMC chain): rerun `python3 tfit.py 16000`.
- `../falsify/data/lc_psf_det.npz`: see `../falsify/REPORT.md`.
- TESS-SPOC light curves used by `cdpp.py` and by `nullfetch.py`: both scripts download them again.
