"""TTS-0147 (slice 8) did not re-run this: its data/sample.csv is the first 16 rows of searches/TTS-0144/data/not_yet_searched.csv
(brightest first) and data/not_yet_searched.csv the other 209. TTS-0144 (slice 7) did not re-run this: its data/sample.csv is the first 16 rows of searches/TTS-0141/data/not_yet_searched.csv
(brightest first) and data/not_yet_searched.csv the other 225. TTS-0141 (slice 6) did not re-run this: its data/sample.csv is the first 16 rows of searches/TTS-0130/data/not_yet_searched.csv
(brightest first) and data/not_yet_searched.csv the other 241. TTS-0130 (slice 5) did not re-run this: its data/sample.csv is the first 16 rows of searches/TTS-0128/data/not_yet_searched.csv
(brightest first) and data/not_yet_searched.csv the other 257. TTS-0128 (slice 4) did not re-run this: its data/sample.csv is the first 16 rows of searches/TTS-0121/data/not_yet_searched.csv
(brightest first) and data/not_yet_searched.csv the other 273. TTS-0121 (slice 3) likewise used the first 16 rows of searches/TTS-0118/data/not_yet_searched.csv
(brightest first) and data/not_yet_searched.csv the other 289. Original slice-1 notes follow.
Pick for TTS-0116 (re-search of planet run 1's red dwarfs near the north ecliptic pole, slice 1).
The 348 run-1 stars are the TIC ids with search.screened rows in sample planets-run1-mdwarfs-20sec of the shared verdicts
table, matched to searches/TTS-0018/data/already_searched_run1_run2.csv for their TIC data; stars already screened by a
later toolkit search (any other sample, real data) are left out (11). Sorted by brightness (T mag); 40 picked, of which
the first 16 were searched (each star took ~5 min real + upside-down on one core, so 40 did not fit an hourly run;
scripts/stop_after4.sh stopped each of the 4 workers after 4 stars). The other 321 are data/not_yet_searched.csv."""
import sys, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
r = pd.read_csv('already_searched_run1_run2.csv')
T = vd.table()
run1 = set(T[(T.test == 'search.screened') & (T['sample'] == 'planets-run1-mdwarfs-20sec')].tic.astype(int))
s = T[(T.test == 'search.screened') & (T['sample'] != 'planets-run1-mdwarfs-20sec')]
if 'data_kind' in s: s = s[s.data_kind == 'real']
other = set(s.tic.astype(int))
r = r[r.ID.astype(int).isin(run1)].copy(); r['prior_toolkit'] = r.ID.astype(int).isin(other)
print(len(r), 'run1 stars;', r.prior_toolkit.sum(), 'already screened by a toolkit search')
r = r[~r.prior_toolkit].sort_values('Tmag')
N = 40
r.head(N).to_csv('sample.csv', index=False); r.iloc[N:].to_csv('not_yet_searched.csv', index=False)
print(N, 'picked, Tmag', r.head(N).Tmag.min(), '-', r.head(N).Tmag.max(), ';', len(r) - N, 'left')
