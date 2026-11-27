# Paper draft: TIC 38699429.01

`TIC38699429_paper.pdf` is a short AASTeX paper on the candidate, credited to Derek Gathright,
modelled on Rabtsevich (2026, Zenodo 10.5281/zenodo.22967456). Written 26 Nov 2026, revised 27 Nov 2026 after a referee-style review
(`numbers.md` lists what changed and what is still open). Not submitted anywhere. The AI disclosure is in the acknowledgements.

- `TIC38699429_paper.tex`: source (`pdflatex` twice; needs `aastex631.cls`, from the `texlive-publishers` package).
- `figures/fig1.*`: the one figure, made by `scripts/fig.py`.
- `numbers.md`: where every number in the paper comes from.
- `PROCESS_NOTES.md`: the new steps this run added to the process, with thresholds and costs.
- `scripts/`, `data/`: every new test. Paths are relative to `scripts/`, and they assume the same layout as this case folder (`../../falsify/data/lc_psf_det.npz`, `../../scripts/srch3.py`).

Not committed (too large, can be rebuilt):
- `data/tfit_chain.npy` (6.6 MB MCMC chain): rerun `python3 tfit.py 16000`.
- `../falsify/data/lc_psf_det.npz`: see `../falsify/REPORT.md`.
- TESS-SPOC light curves used by `cdpp.py` (they go in `/tmp/claude-0/spoc/`) and by `nullfetch.py`: both scripts download them again.
