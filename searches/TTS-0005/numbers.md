# Headline numbers and where they come from

All produced by `python3 -I scripts/headline.py` from the raw files in `data/` (output saved as `data/headline_numbers.txt`).

| Number | Value | Source |
|---|---|---|
| Stars searched / errors | 4,557 / 0 | `data/res_K.jsonl.gz` |
| Null maximum dip/bump ratio (cutoff) | 37.2 (fair-clipped null: 36.7) | `data/res_K_inv.jsonl.gz`, `data/res_K_inv2.jsonl.gz` vs `res_K` |
| Signals above cutoff / stars / new | 13 / 7 / 0 | `data/allpeaks.csv` |
| Signals ratio > 2 passing search cuts: known / new | 151 / 171 | `data/allpeaks.csv` |
| New-at-the-time signals vetted / passing | 195 / 0 | `data/gate_r2.csv` |
| Known planets/candidates through the gates | 43 of 69 pass | `data/gate_known.csv` |
| Median/mean single-dip depth of passing known planets | 0.87-1.10 | `data/gate_known.csv` |
| Strongest stars (best-peak ratio > 5): known at that period | 57 of 84 | `data/allpeaks.csv` |
| TOI planet candidates in sample recovered in top 5 peaks | 68 of 102 | `data/toi_used.csv`, `data/allpeaks.csv` |
