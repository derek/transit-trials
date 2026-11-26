# Numbers in REPORT.md, recomputed from raw output

- Stars: 282; unmeasured 1 (197886566) — meta_real.csv
- Star-sectors searched: 6166; median sectors 21; median eclipse-mask fraction 23.4% — meta_real.csv
- Real dips examined: 1838; pass E1-E6 241; pass E1-E9b 188 — gated2_real.csv
- Stars above cutoff: 55652896, 300446210, 350618622, 396720998 — stars_real.csv + threshold.json
- Null stars above cutoff: 0 — stars_inverted.csv
- Null max single SES 35.4; Gumbel 0.1% 15.7; multi cuts {'s2': 19.8, 's3': 21.6, 's4': 23.2, 's5': 24.1}; heavy stars [140830390, 306828113, 311925584, 364398410, 382069435] — threshold.json
- TOI-1338 b: s1 12.3, S5 23.7 vs cut 24.1, detected False — stars_real.csv
- Injections: 846; detected by depth bin {'(300, 1000]': 0.0, '(1000, 2000]': 0.015, '(2000, 3500]': 0.088, '(3500, 5000]': 0.208}; gated {'(300, 1000]': 0.038, '(1000, 2000]': 0.18, '(2000, 3500]': 0.306, '(3500, 5000]': 0.32} — recovery_final.csv
- BTJD 3062.5-3062.85: 33 of 143 stars dip > 3 sigma (13 rise) — bins/real (local; regenerate with search.py real)
