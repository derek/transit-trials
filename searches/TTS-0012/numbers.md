# Headline numbers and where each comes from

All recomputed from raw output on 26 Nov 2026.

| Number | Value | Source |
|---|---|---|
| Planets / stars in sample | 346 / 338 | `data/targets_meta.json` (from `scripts/select_targets.py`) |
| TOI list date | 2026-11-26T02:34:21Z | `data/targets_meta.json` |
| Measured / unmeasured | 318 / 28 | `data/numbers.txt` (`analyze.py score`) |
| Noise-baseline fakes | 1,634 | `data/null_calibration.json` |
| Cutoffs (wobble / curve) | 430.195 / 119.420 | `data/null_calibration.json` → `calibration/ttv_gates_v1.yaml` |
| 99th percentiles of fakes | 32.96 / 8.58 | `data/null_calibration.json` |
| QLP-only fakes maximum | 254.5 (177 fakes) | printed by the QLP check in this thread; reproduce with `analyze.py` restricted to `~/ttv/qlp_tois.txt` |
| Held-out noise passing | 0 of 1,227 | `data/numbers.txt` |
| Injection recovery 2×/4×/8×/16× | 1.3% / 23.3% / 60.6% / 75.2% (n = 234/317/315/230) | `data/numbers.txt` |
| Period within 20% when recovered | 100% / 98.6% / 96.3% / 96.5% | `data/numbers.txt` |
| Real planets passing all gates | 9 | `data/scores_real.csv` (outcome = pass) |
| Clock check: max sector offset (≥ 10 planets) | 0.49 min, 3.6σ, 93 sectors | `data/clock_check_per_sector.csv` |
| Timing amplitudes, periods of the 9 | see REPORT table | `data/scores_real.csv` (amp_min, ttv_per_d) |
| TOI-924 / TOI-1425 light-travel size, min third mass | 1.12 / 0.63 AU; 0.39 / 0.31 Msun (one possible orbit) | `data/ltte_check.json` |
| Injected-period recovery for the two leads | 1 of 4 each | `data/ltte_check.json` |
| TOI-924 Gaia SB1 | P 12.12195 d, K 24.07 km/s, e 0.33 | Gaia DR3 `nss_two_body_orbit` (Heidelberg TAP), source_id 4769649280577737728 |
| TOI-924 companion minimum mass | 0.29 Msun (primary 1.01 Msun, TIC) | computed from the SB1 orbit |
| TOI-1425 Gaia RUWE / RV robust amplitude | 19.31 / 9.42 km/s | `lc.gaia_for_tic(350132371)` |
| Overlap with Naponiello 2025 | 50; their Yes 3 → we pass 2; their No 46 → we pass 0 | `data/naponiello2025_flags.csv` + `data/scores_real.csv` |
