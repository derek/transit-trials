# Numbers and where each comes from (hot-subdwarf candidates, TESScut slice 3b, 2026-11-27)

| Number | Value | Source |
|---|---|---|
| Sample | rows 401-637 of slice 2's remaining_637.csv.gz, 237 stars, G 14.23-14.50 (median 14.37) | data/sample.csv.gz |
| Star-sectors with a TESScut cutout | 1,148 (237 stars, 0 failures) | data/fetch_log.jsonl |
| Stars with a usable sector / sectors searched / one sector only | 235 / 1,109 / 22 | data/T_stars.csv |
| Unmeasured | 2 (TIC 315630592, 71841866) | data/T_stars.csv (err "no sectors") |
| Median per-point scatter | 0.76% | data/T_stars.csv (noise) |
| Upside-down maximum SDE after S1, S0r, S2 | 10.4696 (TIC 271205915, 4.397 d) | data/gated_T.csv.gz (kind flip, ff_outcome pass) |
| Real peaks passing S1-S2 / stars / stars above 10.47 | 10 / 10 / 1 | data/gated_T.csv.gz |
| TIC 389742049 passing peak | P 0.328930 d, SDE 155.08, dip/bump 3.32, 28 sectors (rank 0: 0.164476 d, SDE 353.6, fails S1) | data/gated_T.csv.gz |
| Neighbour EB | Gaia DR3 4659995265132170496, G 17.662, BP-RP 1.49, 36.4", vari_eclipsing_binary frequency 3.0402039858767322 /d (P 0.328925 d) | Gaia DR3 via Heidelberg TAP (gaiadr3.gaia_source, gaiadr3.vari_eclipsing_binary); VSX P 0.328925 d in data/known_matches.csv |
| TIC 220490049 wave | P 0.069700 d, SDE 815.98, dip/bump 1.10 (fails S0r), 7 sectors | data/gated_T.csv.gz |
| Single dips: real max / upside-down max SES | 331.04 (TIC 137965683) / 1662.32 (TIC 389742049) | data/T_events.csv.gz (depth <= 1.2, npt >= 2) |
| Fakes: planted / found / pass at 10.47 / pass at 1354.10 | 200 / 165 / 104 / 25 | data/injections.csv, data/inj_own.txt, data/inj_1354.txt |
| Literature matches within 5" | 0 | data/known_matches.csv (non-VSX rows) |
| TOI / CTOI list fetched | 2026-11-27T03:08:43Z / 2026-11-27T03:27:41Z | lccache (s04_known.py output) |
