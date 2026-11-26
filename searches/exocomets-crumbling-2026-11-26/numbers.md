# Headline numbers and where they come from

All recomputed by [`scripts/headline.py`](scripts/headline.py) from the raw search outputs; its output is [`data/headline.json`](data/headline.json).

| Number | Value | Source |
|---|---|---|
| A/F stars in sample | 8,371 | `data/targets_E.csv`; headline.json `E_targets` |
| ... searched / no TESS-SPOC data | 7,800 / 571 | E_real.jsonl; `E_searched`, `E_no_data` |
| Star-sectors searched (exocomets) | 36,974 | `E_sectors_searched` |
| Median per-bin scatter (30 min) | 150 ppm | `E_median_sector_noise_ppm` |
| Real / upside-down events measured (SES >= 6.5) | 3,736 / 3,546 | `data/E_events.csv.gz`; `E_real_events_measured`, `E_inverted_events_measured` |
| Passed every gate: real / upside-down | 12 / 56 | `E_real_pass_gates`, `E_inverted_pass_gates` |
| Exocomet cutoff (null max) | SES 52.1 (52.06, TIC 231061242 s3) | `E_null_top2`; `calibration/exocomet_gates_v1.yaml` |
| Second-highest null | 27.95 (TIC 272713187 s15) | `E_null_top2` |
| Strongest real event passing gates | 33.7 (TIC 347465421 = V0923 Sco) | `E_real_max_ses_passing`, `E_real_above_28` |
| Real events above cutoff | 0 | `E_real_above_cutoff_52.1` |
| Injected comet dips recovered at 52.1 | 0 / 400 | `data/inj_E_result.csv`; `E_inj_recovered_cut52.1` |
| ... at 28 | 9 / 106 at 0.3-1% depth, 0 shallower | `data/inj_E_result_28.csv`; `E_inj_recovered_cut28` |
| Beta Pic 2018 comet (2-min data) | SES 11.1, start BTJD 1485.96, 1,205 ppm, dchi2 vs reverse 240 | `E_betapic_2min_event` |
| K dwarfs in sample / searched | 1,795 / 1,792 | `data/targets_D.csv`; `D_targets`, `D_searched` |
| Star-sectors searched (crumbling) | 39,517 | `D_sectors_searched` |
| Crumbling cutoff (null max ratio) | 4.33 (4.326, TIC 240181989); next 2.14 | `data/D_null.csv`; `D_null_max_ratio`, `D_null_2nd_ratio` |
| Signals / stars above cutoff | 179 / 44 | `data/D_peaks_above_cutoff.csv`; `D_peaks_above_cutoff`, `D_stars_above_cutoff` |
| ... first failed gate | known 60, secondary 57, single event 44, out-of-transit 18 | `D_first_fail` |
| Signals passing every gate | 0 | `D_first_fail` |
| Injected crumbling planets recovered | 145 / 200 (0.05-0.1%: 31/40, 0.1-0.2%: 53/61, 0.2-0.5%: 32/49, 0.5-1%: 29/50) | `data/inj_D_result.csv`; `D_inj_recovered` |
| Known TOIs at 0.33-3 d in the sample detected | 0 / 7 (200-730 ppm) | `data/D_known_tois.csv` |
| BD+05 4868 Ab (TIC 466376085) | P 1.27188 d, transit depth chi2/dof 534, tail 25 sigma, passes all gates, class variable | `D_bd05_4868`, `data/bd_gates.json` |

Lists used for novelty: ExoFOP TOI fetched 2026-11-26T02:34:21Z, CTOI 2026-11-26T02:34:22Z, SPOC TCE table (shared cache, 2026-11-26).
