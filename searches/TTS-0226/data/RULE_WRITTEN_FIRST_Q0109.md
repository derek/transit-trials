# Rule written before the TESS search results were read (7 Dec 2026, 05:30 UTC; search had run, analysis not)
Q-0109: the 40 stars of TTS-0225/data/few_dip_non_dippers.csv, searched in TESS with DIPLO 0.11.1's full-range periodic search
(real and upside-down, periodic_gates_v10 cleaning; cutoffs from pipeline.null_cutoffs on this sample, never below the frozen
values). For every real signal above the cutoff (any gate outcome: a real eclipse counts as "real dip at another rhythm"),
refine the TESS rhythm from per-dip times and place the star's Gaia in-dip snapshots on it (scripts/gaia_on_tess.py).
A star "dips at another rhythm, with Gaia's dips on it" if ALL its Gaia in-dip snapshots fall within half the TESS dip length
plus 3 x the timing error carried back, and that error is under a quarter of the TESS period.
Report: that count out of the 40 (95% Wilson range), and separately the stars too faint to tell (fewer than 1 in 4 of the
Gaia-depth fakes found in their brightness bin, scripts/inject_gaia.py).
Reading for the headline: if at least 1 in 4 of the measurable stars dip at another rhythm with Gaia's dips on it, "Gaia's
rhythms are often off" is supported for these 3-dip stars; if under 1 in 10 (and the fakes show TESS could see them), the
3-dip "nothing in TESS" stars are mostly noise; between is inconclusive.
