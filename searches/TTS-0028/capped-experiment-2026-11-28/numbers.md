# Numbers in REPORT.md, recomputed from raw output

Written by `scripts/summarize.py` from the per-star lines in `data/`; never edited by hand.

- Stars: 282; could not be measured: 12 (349480752, 142105299, 323292655, 38699825, 287351976, 257691369, 358457398, 220420534, 309792357, 41591173, 261261490, 64143368) — data/real_vetted.jsonl.gz
- Star-sectors searched: 5928; median sectors per star 21; median share of each light curve cut out as eclipse 10.6% — data/real_vetted.jsonl.gz
- Upside-down (null) maximum, 3-4 passages: 25.52 (TIC 177077475, P = 201.92 d); cutoff 25.53 — data/inverted_vetted.jsonl.gz
- Upside-down (null) maximum, 5 or more passages: 27.92 (TIC 238196979, P = 106.10 d); cutoff 27.93 — data/inverted_vetted.jsonl.gz
- Null signals passing every gate but the cutoff: 260; ten strongest: [27.92, 27.39, 25.52, 24.57, 23.19, 23.18, 21.87, 20.69, 20.54, 20.42] — data/inverted_vetted.jsonl.gz
- Lists used for the 'already known' gates, fetched: {'toi': '2026-11-28T04:12:21.645825+00:00', 'ctoi': '2026-11-28T04:12:24.403914+00:00', 'tce': 'file date 2026-11-26T02:54:23Z', 't16': '2026-11-26T20:49:44Z', 'nasa_ps': '2026-11-27T21:07:45.168462+00:00'} — data/real_vetted.jsonl.gz
- Real pass: 270 stars measured; 2160 signals examined; 242 pass every gate but 'already a TOI/CTOI host' and the cutoff; stars above the cutoff: [140760434, 260128333]; of those not a TOI/CTOI host: [] — data/real_vetted.jsonl.gz
- Real signals above the cutoff (star, period, swing, signal, passages, passages seen, known names, own null: any / through the gates) — data/real_vetted.jsonl.gz, data/inverted_vetted.jsonl.gz:
  - TIC 260128333: P = 94.141 d, A = +0.96 d, 28.5, 10, 10, ['TOI 1338.01', 'T16 Roth+2026 P=7.2988', 'NASA confirmed planet of TOI-1338 A P=95.4', 'NASA confirmed planet of TOI-1338 A P=215.79'], 16.36 / 16.36
  - TIC 140760434: P = 275.723 d, A = +0.00 d, 26.3, 3, 3, ['TOI 1229.01'], 16.74 / 15.36
- Stars with a signal stronger than 27.93 stopped by the TCE-multiple gate K1: [140760434, 350622185, 364395234] — data/real_vetted.jsonl.gz
- Planted planets: 265 (one per star; 17 stars could not take one); recovered 11 (4%) — data/injected_vetted.jsonl.gz
  - by depth: 300-1000 ppm: 0 of 102; 1000-2000 ppm: 1 of 73; 2000-3500 ppm: 6 of 56; 3500-5000 ppm: 4 of 34
  - by depth, 5 or more crossings on data: 300-1000 ppm: 0 of 74; 1000-2000 ppm: 1 of 50; 2000-3500 ppm: 6 of 44; 3500-5000 ppm: 4 of 18
  - by number of crossings on data: 0-2: 0 of 39; 3-5: 0 of 65; 6-10: 2 of 64; 11+: 9 of 97
  - by binary period: under 3 d: 4 of 98; 3-8 d: 3 of 88; 8 d or longer: 4 of 79
  - outcome: picked out, below the null cutoff: 51; the search did not pick it out: 184; recovered: 11; picked out, stopped by gate C_single: 1; picked out, stopped by gate C_phase: 1; picked out, stopped by gate C_ntr: 13; picked out, stopped by gate C_consistency: 1; picked out, stopped by gate C_seen: 2; picked out, stopped by gate C_missing: 1
  - not picked out by the search: 184; of those, stars where one lone strong event takes over the list of peaks: 96; of those 184, planted signal would be above 30 in white noise (depth / 30-min scatter x sqrt(points in all crossings)): 32
- Known circumbinary planets (name, data, published period, found, our period, signal, passages, swing, own null through the gates) — data/known_answers.json:
  - TOI-1338 b (spoc2min): 95.2 d, found, 94.14 d, 27.62, 10, 0.96, 14.68
  - Kepler-16 b (kepler): 228.8 d, found, 225.88 d, 12.35, 6, 2.20, 12.45
  - Kepler-34 b (kepler): 288.8 d, found, 281.01 d, 17.09, 4, -3.12, 11.98
  - Kepler-35 b (kepler): 131.5 d, not found, none d, none, None, none, 0.00
  - Kepler-38 b (kepler): 105.6 d, found, 103.73 d, 18.48, 11, 1.04, 0.00
  - Kepler-47 b (kepler): 49.5 d, not found, 46.64 d, 22.09, 29, 0.10, 11.49
  - Kepler-64 b (kepler): 138.5 d, found, 135.57 d, 16.50, 10, 1.33, 0.00
  - Kepler-413 b (kepler): 66.3 d, not found, none d, none, None, none, 0.00
  - Kepler-453 b (kepler): 240.5 d, not found, none d, none, None, none, 10.70
  - Kepler-1661 b (kepler): 175.1 d, not found, none d, none, None, none, 10.51
