# Numbers and their sources (hot subdwarfs slice 2a)

| Number | Value | Source |
|---|---|---|
| Stars in slice (known hsd, tmag_ok, 14.5 <= G < 15.5, unique TIC) | 991 | data/slice2a.csv |
| Sector light curves | 4,581 (0 fetch errors, 0 stars without data) | data/slice2a.csv `n2m`; data/B_stars.csv |
| Upside-down max SDE after S1/S0r/S2 | 215.05 (TIC 55753808, 0.1039 d) | data/gated_B_passing_or_unmeasured.csv.gz (kind=flip, ff_outcome=pass) |
| Null peaks passing S1-S2 | 35 | data/gate_counts.csv |
| Real peaks passing S1-S2 | 56 | data/gate_counts.csv |
| Real stars above frozen cutoff 1354.10 | 3 | gated file (kind=real, pass, sde > 1354.10) |
| Real stars above own null 215.05 | 9, all at n/m of a catalogued period | gated file; data/known_matches.csv |
| Fakes found / passed (cutoff 1354.10) | 128 / 10 of 200 | data/injections.csv, data/inj_1354.txt |
| Fakes passed (cutoff 215.05) | 45 of 200 | data/inj_215.txt |
| Single dips: real max SES / upside-down max | 74.9 / 313.9 | data/B_events.csv.gz (depth <= 1.2, npt >= 2) |
| One-sector: real max SDE / upside-down max (passing S1+S0r) | 53.4 (TIC 256844683) / 575.4 | gated file (S2 unmeasured) |
