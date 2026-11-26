# Numbers for the white-dwarf search (recomputed from raw output, 2026-11-26)

| Number | Value | Source file |
|---|---|---|
| Gentile Fusillo+2021 white dwarfs with Pwd>0.75 and G<18.5 | 41,018 | dl/gf21.tsv (VizieR J/MNRAS/508/3877) |
| ... of which on a TESS 2-min or 20-s target list (S1-S100, 3" match) | 26,953 | wd_sample.csv |
| ... brighter than G=17 with a consistent TIC magnitude (this sample) | 6,045 | wd_sample.csv |
| stars downloaded / no 2-min file / archive errors | 6041 / 4 / 0 | fetch_log.jsonl |
| stars searched / sectors searched | 6,041 / 26,307 | results/A_stars.csv, B_stars.csv |
| median per-point noise (2-min, after detrending) | 15.4% | results/*_stars.csv |
| upside-down (null) peaks passing the cheap gates / their max score (SDE) | 155 / 106.52 (TIC 66488952) | results/gated_A_B.csv |
| real stars above the null maximum after gates | 9 | results/gated_A_B.csv |
| WD 1856+534 b recovered blind: P / SDE | 1.40800 d / 124.9 | results/gated_A_B.csv |
| single dips: real max SES / null max SES | 91.8 / 312.0 | results/*_events.csv |
| single dips with SES>50: real / null | 9 / 33 | results/*_events.csv |
| injected 0.5 Earth radii: recovered through all gates | 9% of 94 | results/inject_2_gated.csv |
| injected 0.8 Earth radii: recovered through all gates | 17% of 93 | results/inject_2_gated.csv |
| injected 1.2 Earth radii: recovered through all gates | 53% of 97 | results/inject_2_gated.csv |
| injected 2.0 Earth radii: recovered through all gates | 59% of 109 | results/inject_2_gated.csv |
| injected 4.0 Earth radii: recovered through all gates | 68% of 99 | results/inject_2_gated.csv |
| injected 11.0 Earth radii: recovered through all gates | 64% of 108 | results/inject_2_gated.csv |
| injections lost to the sector-consistency gate (W2) | 132 of 600 | results/inject_2_gated.csv |
