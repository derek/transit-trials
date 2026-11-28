# Numbers and where each comes from (hot-subdwarf candidates, full-frame slice 1, 2026-11-27)

| Number | Value | Source |
|---|---|---|
| Culpan+2022 hotsd candidates G < 14.5 with a TIC id | 2,479 | /mnt/project-files/extra-search-b/hotsd_culpan2022_g145_tic.csv |
| ... on a TESS 2-min target list (S1-S100) | 1,403 | 2-min target lists; s01 step in README |
| ... no 2-min data and not in the earlier known-hot-subdwarf samples | 1,076 | data/sample_all_no2min.csv.gz |
| ... in at least one 10-min/200-s sector (TESScut) | 1,043 (5,059 star-sectors) | data/sample.csv.gz (n27 > 0) |
| TESS-SPOC FFI light curves | 16 stars, 29 sectors | data/fetch_log_tess-spoc.jsonl.gz |
| QLP light curves (searched) | 406 stars, 1,635 sectors | data/fetch_log_qlp.jsonl.gz, data/tics_qlp.txt |
| Stars with a usable sector / one sector only / sectors searched | 399 / 47 / 1,617 | data/F_stars.csv |
| No light curve (unmeasured) | 637 | sample minus tics_qlp |
| Upside-down maximum SDE after S1, S0r, S2 | 8.3996 (TIC 349996190, 0.0790 d) | data/gated_F.csv.gz (kind flip, ff_outcome pass) |
| Real peaks passing S1-S2 / above 8.40 | 12 / 3 stars | data/gated_F.csv.gz |
| TIC 155486257 orbit, primary, secondary | 1.190643 d, 1.31%, 0.71%, half an orbit apart | data/tic155486257_refine.txt (scripts/s10_refine_155486257.py) |
| TIC 236629800 = 1/4 of neighbour EB | 0.42099 x 4 = 1.68396 d vs ASASSN-V J210009.26+322304.1 1.6842 d, 66" | VSX via lccache.vsx_cone (120") |
| Single dips: real max / upside-down max SES | 82.74 / 263.60 | data/F_events.csv.gz (depth <= 1.2, npt >= 2) |
| Fakes: planted / found / pass at 8.40 / pass at 1354.10 | 200 / 156 / 104 / 15 | data/injections.csv, data/inj_own.txt, data/inj_1354.txt |
| Strong waves checked against VSX | 12 strongest real stars | data/known_matches_strong_waves.csv |
