# Numbers and where each comes from (hot-subdwarf candidates, TESScut slice 3a, 2026-11-27)

| Number | Value | Source |
|---|---|---|
| Sample | rows 201-400 of slice 2's remaining_637.csv.gz, 200 stars, G 13.85-14.23 (median 14.07) | data/sample.csv.gz |
| Star-sectors with a TESScut cutout | 929 (200 stars, 0 failures) | data/fetch_log.jsonl |
| Stars with a usable sector / sectors searched / one sector only | 196 / 880 / 28 | data/T_stars.csv |
| Unmeasured | 4 (TIC 376502594, 404505165, 154370328, 173471839) | data/T_stars.csv (err "no sectors") |
| Median per-point scatter | 0.82% | data/T_stars.csv (noise) |
| Upside-down maximum SDE after S1, S0r, S2 | 82.828 (TIC 341475471, 1.000899 d); next 12.82 (TIC 128387567) | data/gated_T.csv.gz (kind flip, ff_outcome pass) |
| Real peaks passing S1-S2 / stars / stars above 82.83 | 21 / 15 / 1 | data/gated_T.csv.gz |
| TIC 33743252 best peak | P 0.244173 d, SDE 2004.9, dip/bump 66.1 | data/gated_T.csv.gz |
| TIC 33743252 refined period, box, t0 | 0.2441821 d, 20 min, BTJD 2201.94514 | data/tic33743252_bls.txt (scripts/s11_bls_33743252.py) |
| Odd / even depth (3x3 px aperture) | 7.967% / 0.262% (+- 0.020%) | data/tic33743252_bls.txt |
| Orbit | 0.488364 d = 11.72 h | 2 x 0.2441821 |
| Published | Sahoo+2020 MNRAS 499, 5508 table 4: HW Vir candidate, P 0.4886 d; 2025A&A...693A.268: HW Vir, P 11.720704 h; VSX VAR P 0.488362 d | VizieR (Harvard mirror) J/MNRAS/499/5508, J/A+A/693/A268; data/known_matches.csv |
| Single dips: real max / upside-down max SES | 511.90 / 1096.86 | data/T_events.csv.gz (depth <= 1.2, npt >= 2) |
| Fakes: planted / found / pass at 82.83 / pass at 1354.10 | 200 / 154 / 82 / 20 | data/injections.csv, data/inj_own.txt, data/inj_1354.txt |
| TOI / CTOI list fetched | 2026-11-27T03:08:43Z / 2026-11-27T03:27:41Z | lccache (s04_known.py output) |
