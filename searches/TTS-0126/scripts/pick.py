"""Pick for TTS-0126 (ultra-short-period planets, nearby K/M dwarfs, slice 4): the first 400 rows of
searches/TTS-0124/data/not_yet_searched.csv (sorted by distance, 18.9-20.7 pc). The other 8,568 go to data/not_yet_searched.csv."""
import pandas as pd
r = pd.read_csv('searches/TTS-0124/data/not_yet_searched.csv')
r.iloc[:400].to_csv('searches/TTS-0126/data/sample.csv', index=False)
r.iloc[400:].to_csv('searches/TTS-0126/data/not_yet_searched.csv', index=False)
