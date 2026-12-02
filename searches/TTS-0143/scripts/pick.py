"""Pick for TTS-0143 (ultra-short-period planets, nearby K/M dwarfs, slice 11): the first 400 rows of
searches/TTS-0139/data/not_yet_searched.csv (sorted by distance). The rest go to data/not_yet_searched.csv."""
import pandas as pd
r = pd.read_csv('searches/TTS-0139/data/not_yet_searched.csv')
r.iloc[:400].to_csv('searches/TTS-0143/data/sample.csv', index=False)
r.iloc[400:].to_csv('searches/TTS-0143/data/not_yet_searched.csv', index=False)
