# Where each headline number comes from (all files in data/ unless noted)

| Number | Source |
|---|---|
| A per-event depths, mid-times, O−C (own photometry) | evfit_A_tc.json |
| A QLP S102 1601±91, S100 partial coverage | evfit_A_qlp.json; scripts/qlpcols.py output |
| A TESS-SPOC S39 2191±84, S66 1642±199 | evfit_A_tess-spoc.json |
| A/B/C fold depth, SNR, odd/even, secondary, P/2-P/5, per-sector (S110) | vet_{A,B,C}_tc.json; vet_B_{qlp,tess-spoc,spoc2min}.json; vet_C_qlp.json |
| Transit fits (k, b, density, T14, Rp) | fit_A_tc.json, fit_B_tc.json, fit_B_pipe.json, fit_C_tc.json |
| Own stellar parameters | star.json |
| Pixel centroids / host fits | diffcen_*_summary.json, hostfit_*_none.csv, hostfit_*_persec.json |
| Faint-neighbour limits | faint_neighbour.json, gaia_120_*.csv |
| LEO-Vetter (real + go-red) | leo_{A,B,C}_none.json, leo_*_{empty,oddeven,secondary,vshape,big}.json |
| TRICERATOPS FPP | tri/tri_{A,B,C}_s{1,2,3}.json |
| Gaia peers, RV limit | gaia_peers.json, rvlimit.json |
| Plates | plates.json |
| Null baseline | nullbase.json |
| Fixed-period noise test (28 Nov, prereg_null_v1) | prereg/prereg_null.json (scripts/prereg_null.py) |
| Asteroids | skybot_A.json |
| TOI-7930 rows | lc.toi_table(), fetched_utc 2026-11-26T02:34:21Z |
| Verdicts | shared-data/verdicts, run 2026-11-26_external-zenodo_d6f9b9; null.prereg rows: run 2026-11-28_external-zenodo_7ef948 |
