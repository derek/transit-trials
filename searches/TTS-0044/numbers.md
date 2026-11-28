# Numbers and their sources (recomputed from raw output, 2026-11-27)

| Number | Value | Source |
|---|---|---|
| Known hot subdwarfs in Culpan+2022 (VizieR J/A+A/662/A40/knownhsd) | 6,593 parsed (6,616 listed) | `dl/knownhsd.tsv` via `scripts/s01_sample.py` |
| ... on a TESS 2-min target list S1-S100 (3" either epoch) | 3,502 rows; 3,476 with Tmag within 1 mag of G; 3,446 unique TIC | `data/sdb_sample.csv.gz` (`tmag_ok`) |
| Slice searched: G < 14.5 | 1,140 stars, 5,051 sectors (973 with >= 2 sectors, 167 with 1) | `data/slice1.csv`, `data/A_stars.csv` |
| Download errors | 0 of 1,140 | `fetch_log.jsonl` (work folder) |
| Peaks kept (5 per star per orientation) | 5,700 real, 5,700 upside-down | `data/gated_A.csv.gz` |
| First failed gate, real | S0r dip/bump 4,418; S1 width 857; S2 sectors 364 (289 unmeasured: one sector); pass 61 on 33 stars | `data/gated_A.csv.gz` |
| First failed gate, upside-down | S0r 4,401; S1 914; S2 353 (269 unmeasured); pass 32 on 31 stars | `data/gated_A.csv.gz` |
| Null maximum after S1-S2 (cutoff S0) | 1354.10 (TIC 231629787, EC 21049-5649, P 0.06664 d); next 227.24 (TIC 428683815) | `data/gated_A.csv.gz`, kind == flip |
| Real peaks above the cutoff | 12 peaks on 6 stars, all known systems | `data/gated_A.csv.gz`, `data/known_matches.csv` |
| Real stars between 227.24 and 1354.10 | 7 (the 6 above plus NY Vir, TIC 175402069), all known | same |
| Single dips: upside-down max / real max SES | 727.74 / 222.29 | `data/A_events.csv.gz` (depth <= 1.2, >= 2 points) |
| Fake planets (seed 7) | 300 planted, 241 found, 43 pass at 1354.10; 103 pass at 227.24 | `data/injections.csv` (`scripts/s06_inject_eval.py`) |
| Pass at 1354.10 by size (0.8/1.5/3/6/11 Re) | 0/56, 0/50, 9/62, 15/69, 19/63 | `data/injections.csv` |
| Found by size | 18/56, 40/50, 59/62, 64/69, 60/63 | `data/injections.csv` |
| TOI / CTOI list dates used | fetched 2026-11-27T03:08:43Z / 2026-11-27T03:27:41Z | `scripts/s04_known.py` output |
| One-sector stars: real peaks passing S1 + S0r with SDE > 227 / upside-down maximum | 3 stars (all published HW Vir) / 13.03 | `data/gated_A.csv.gz`, `data/onesector_strong.csv` |
