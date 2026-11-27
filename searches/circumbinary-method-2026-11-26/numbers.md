# Numbers in REPORT.md, recomputed from raw output

Written by `scripts/summarize.py` from the per-star lines in `data/`; never edited by hand.

- Stars: 282; could not be measured: 12 (349480752, 142105299, 323292655, 38699825, 287351976, 257691369, 358457398, 220420534, 309792357, 41591173, 261261490, 64143368) — data/real_vetted.jsonl.gz
- Star-sectors searched: 5928; median sectors per star 21; median share of each light curve cut out as eclipse 10.6% — data/real_vetted.jsonl.gz
- Upside-down (null) maximum, 3-4 passages: 51.69 (TIC 238196979, P = 59.68 d); cutoff 51.7 — data/inverted_vetted.jsonl.gz
- Upside-down (null) maximum, 5 or more passages: 19.37 (TIC 260128333, P = 184.46 d); cutoff 19.38 — data/inverted_vetted.jsonl.gz
- Null signals passing every gate but the cutoff: 144; ten strongest: [51.69, 34.02, 32.42, 19.78, 19.73, 19.37, 19.36, 18.78, 18.27, 18.03] — data/inverted_vetted.jsonl.gz
- Lists used for the 'already known' gates, fetched: {'toi': '2026-11-27T03:08:43.272164+00:00', 'ctoi': '2026-11-27T03:27:41.644258+00:00', 'tce': 'file date 2026-11-26T02:54:23Z'} — data/real_vetted.jsonl.gz
- Real pass: 270 stars measured; 2160 signals examined; 148 pass every gate but 'already a TOI/CTOI host' and the cutoff; stars above the cutoff: [140760434, 260128333, 261332760, 308851582, 350141132]; of those not a TOI/CTOI host: [261332760, 350141132] — data/real_vetted.jsonl.gz
- Real signals above the cutoff (star, period, swing, signal, passages, passages seen, known names, own null: any / through the gates) — data/real_vetted.jsonl.gz, data/inverted_vetted.jsonl.gz:
  - TIC 308851582: P = 22.409 d, A = +0.67 d, 21.5, 6, 3, ['CTOI 308851582.01', 'CTOI 308851582.02'], 21.83 / none
  - TIC 260128333: P = 94.141 d, A = +0.96 d, 30.3, 10, 10, ['TOI 1338.01'], 19.37 / 19.37
  - TIC 140760434: P = 265.122 d, A = +0.00 d, 158.3, 3, 3, ['TOI 1229.01'], 18.19 / 15.69
  - TIC 140760434: P = 243.908 d, A = +0.00 d, 133.8, 4, 3, ['TOI 1229.01'], 18.19 / 15.69
  - TIC 350141132: P = 30.901 d, A = +0.16 d, 28.1, 5, 4, not a TOI/CTOI host, 18.78 / 18.78
  - TIC 350141132: P = 18.636 d, A = -0.49 d, 29.6, 7, 6, not a TOI/CTOI host, 18.78 / 18.78
  - TIC 350141132: P = 20.207 d, A = +0.00 d, 29.0, 7, 5, not a TOI/CTOI host, 18.78 / 18.78
  - TIC 261332760: P = 55.911 d, A = +1.14 d, 23.4, 6, 3, not a TOI/CTOI host, 28.86 / none
- Stars with a signal stronger than 19.38 stopped by the TCE-multiple gate K1: [31273263, 140760434, 278956474, 280095254, 300446210, 350622185, 364395234] — data/real_vetted.jsonl.gz
- Planted planets: 265 (one per star; 17 stars could not take one); recovered 23 (9%) — data/injected_vetted.jsonl.gz
  - by depth: 300-1000 ppm: 1 of 102; 1000-2000 ppm: 4 of 73; 2000-3500 ppm: 10 of 56; 3500-5000 ppm: 8 of 34
  - by depth, 5 or more crossings on data: 300-1000 ppm: 1 of 74; 1000-2000 ppm: 4 of 50; 2000-3500 ppm: 10 of 44; 3500-5000 ppm: 8 of 18
  - by number of crossings on data: 0-2: 0 of 39; 3-5: 1 of 65; 6-10: 4 of 64; 11+: 18 of 97
  - by binary period: under 3 d: 5 of 98; 3-8 d: 11 of 88; 8 d or longer: 7 of 79
  - outcome: picked out, below the null cutoff: 30; the search did not pick it out: 187; recovered: 23; picked out, stopped by gate C_ntr: 19; picked out, stopped by gate C_phase: 1; picked out, stopped by gate C_seen: 3; picked out, stopped by gate C_missing: 1; picked out, stopped by gate C_single: 1
  - not picked out by the search: 187; of those, stars where one lone strong event takes over the list of peaks: 114; of those 187, planted signal would be above 30 in white noise (depth / 30-min scatter x sqrt(points in all crossings)): 34
- Known circumbinary planets (name, data, published period, found, our period, signal, passages, swing, own null through the gates) — data/known_answers.json:
  - TOI-1338 b (spoc2min): 95.2 d, found, 94.14 d, 30.50, 10, 0.96, 17.54
  - Kepler-16 b (kepler): 228.8 d, found, 225.88 d, 92.79, 6, 2.37, 0.00
  - Kepler-34 b (kepler): 288.8 d, not found, none d, none, None, none, 12.23
  - Kepler-35 b (kepler): 131.5 d, not found, none d, none, None, none, 0.00
  - Kepler-38 b (kepler): 105.6 d, found, 103.73 d, 18.54, 11, 1.04, 0.00
  - Kepler-47 b (kepler): 49.5 d, not found, 46.64 d, 22.42, 29, 0.10, 11.65
  - Kepler-64 b (kepler): 138.5 d, found, 135.57 d, 18.05, 10, 1.33, 0.00
  - Kepler-413 b (kepler): 66.3 d, not found, none d, none, None, none, 0.00
  - Kepler-453 b (kepler): 240.5 d, not found, none d, none, None, none, 11.25
  - Kepler-1661 b (kepler): 175.1 d, not found, none d, none, None, none, 11.19
