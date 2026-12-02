"""Pick for TTS-0146 (ultra-short-period planets, nearby K/M dwarfs, slice 12): the first 300 rows of
searches/TTS-0143/data/not_yet_searched.csv (sorted by distance; 300 not 400 so the run fits its hour, slice 11
took ~65 min for 400). The rest go to data/not_yet_searched.csv.
As run: this wrote the 300 picked rows (kept as data/picked.csv). The search was stopped at 10:20 UTC to stay inside the
hour after 210 of them; data/sample.csv was then cut to those 210, and the 90 not searched were put back at the front of
data/not_yet_searched.csv (sorted by distance). The fake planets (inject_run.py) drew from all 300 picked stars."""
import pandas as pd
r = pd.read_csv('searches/TTS-0143/data/not_yet_searched.csv')
r.iloc[:300].to_csv('searches/TTS-0146/data/sample.csv', index=False)
r.iloc[300:].to_csv('searches/TTS-0146/data/not_yet_searched.csv', index=False)
