"""Pick for TTS-0127 (ultra-short-period planets, nearby K/M dwarfs, slice 5): the first 400 rows of
searches/TTS-0126/data/not_yet_searched.csv (sorted by distance). The rest go to data/not_yet_searched.csv."""
import pandas as pd
r = pd.read_csv('searches/TTS-0126/data/not_yet_searched.csv')
r.iloc[:400].to_csv('searches/TTS-0127/data/sample.csv', index=False)
r.iloc[400:].to_csv('searches/TTS-0127/data/not_yet_searched.csv', index=False)
