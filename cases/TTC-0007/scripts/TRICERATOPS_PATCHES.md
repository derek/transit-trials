TRICERATOPS (pip, 2026-11-25) needed two local patches to run in this environment:
1. likelihoods.py: pytransit 2.12 removed evaluate_pv; replaced with tm.evaluate(k, ldc, t0, P, a, i, e, w) using the columns of pvp.
2. funcs.py query_gaia_background: the ESA Gaia archive was down for DR4 preparation, so the field-star population is read from Gaia DR3 on the VizieR mirror (vizier.cfa.harvard.edu, I/355/gaiadr3) with the same columns and magnitude limit.
Apertures were built in TRICERATOPS's own pixel frame: pixels within 1.5 px of the target in sectors 31, 64 and 90.
