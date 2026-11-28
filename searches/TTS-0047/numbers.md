# Numbers and their sources (hot subdwarfs slice 2b)

| Number | Value | Source |
|---|---|---|
| Stars in slice (known hsd, tmag_ok, G >= 15.5, unique TIC) | 1,315 (G 15.50-20.01, 1,223 with G < 17) | data/slice2b.csv |
| Sector light curves | 5,438 (0 fetch errors, 0 stars without data) | data/slice2b.csv `n2m`; data/B_stars.csv |
| Upside-down max SDE after S1/S0r/S2 | 269.12 (TIC 440171028, 0.09670 d) | data/gated_B_passing_or_unmeasured.csv.gz (kind=flip, ff_outcome=pass) |
| Null peaks passing S1-S2 | 45 | data/gate_counts.csv |
| Real peaks passing S1-S2 | 77 (53 stars) | data/gate_counts.csv |
| Real stars above frozen cutoff 1354.10 | 2 | gated file (kind=real, pass, sde > 1354.10) |
| Real stars above own null 269.12 | 5, all at n/m of a catalogued period | gated file; data/known_matches.csv |
| TOI in slice | TOI-464.01 (TIC 398733009, 0.81857 d, TFOPWG FP): found at 0.8186 d, SDE 98.4 | gated file; TOI list 2026-11-27T03:08Z |
| Fakes found / passed (cutoff 1354.10) | 110 / 6 of 200 | data/injections.csv, data/inj_1354.txt |
| Fakes passed (cutoff 269.12) | 27 of 200 | data/inj_269.txt |
| Single dips: real max SES / upside-down max | 176.8 / 153.7 (both TIC 25476142, depth > 100%) | data/B_events.csv.gz (depth <= 1.2, npt >= 2) |
| One-sector stars | 263 | data/B_stars.csv (nsec = 1) |
| One-sector: real max SDE / upside-down max (passing S1+S0r) | 1069.7 (TIC 442519020) / 193.6 | gated file (S2 unmeasured) |
