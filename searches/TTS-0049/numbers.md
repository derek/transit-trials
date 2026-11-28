# Numbers and where each comes from (hot-subdwarf candidates, TESScut slice 2, 2026-11-27)

| Number | Value | Source |
|---|---|---|
| Slice-1 candidates with no QLP/TESS-SPOC light curve | 637 | data/remaining_637.csv.gz (slice 1 data/sample.csv.gz n27 > 0, minus data/tics_qlp.txt) |
| This slice: brightest by Gaia G | 200 (G 10.85-13.85, median 13.60) | data/sample.csv.gz |
| Star-sectors with a TESScut cutout | 889 (200 stars, 0 failures after re-fetch) | data/fetch_log.jsonl |
| Stars with a usable sector / sectors searched / one sector only | 198 / 872 / 33 | data/T_stars.csv |
| Unmeasured | 2 (TIC 319013657, 243881383) | data/T_stars.csv (err "no sectors") |
| Median per-point scatter | 0.63% | data/T_stars.csv (noise) |
| Upside-down maximum SDE after S1, S0r, S2 | 9.6004 (TIC 272341329, 0.0707 d) | data/gated_T.csv.gz (kind flip, ff_outcome pass) |
| Real peaks passing S1-S2 / stars above 9.60 | 18 peaks on 13 stars / 1 star | data/gated_T.csv.gz |
| TIC 306247349 best peak | P 0.143089 d, SDE 740.4, dip/bump 21.5 | data/gated_T.csv.gz |
| TIC 306247349 refined dip period, length, t0 | 0.1430839 d, 12 min box, BTJD 2307.37309 | data/tic306247349_bls.txt (scripts/s11_bls_306247349.py) |
| Odd / even depth (3x3 px aperture) | 0.372% / 0.258% +- 0.004% | data/tic306247349_bls.txt |
| Orbit | 0.2861678 d = 6.87 h | 2 x 0.1430839 |
| Dip light offset from the star | 2-5" in 6 sectors | data/tic306247349_pixels.txt (scripts/s12_pixels_306247349.py) |
| Eclipse depths if all on the star | ~8-9% and ~5-7% | data/tic306247349_pixels.txt (7x7 px flux lost / 15000 x 10^(-0.4 (13.521-10)) e/s) |
| Nearest Gaia stars (G < 18) | 15.9" (G 17.3), 17.9" (G 16.5), 30.6" (G 11.3) | data/tic306247349_gaia90.csv |
| VSX entry for TIC 306247349 | Gaia DR3 5347227965647133184, EB, P 0.239391 d | data/known_matches.csv |
| Single dips: real max / upside-down max SES | 575.78 / 1261.01 | data/T_events.csv.gz (depth <= 1.2, npt >= 2) |
| Fakes: planted / found / pass at 9.60 / pass at 1354.10 | 200 / 156 / 102 / 28 | data/injections.csv, data/inj_own.txt, data/inj_1354.txt |
| TOI / CTOI list fetched | 2026-11-27T03:08:43Z / 2026-11-27T03:27:41Z | lccache (s04_known.py output) |
