"""Pick for TTS-0122 (ultra-short-period planets, nearby K/M dwarfs, slice 2): rows 501-900 of
searches/TTS-0021/data/tic_raw.csv (sorted by distance; slice 1 = rows 1-500). The other 9,361 go to data/not_yet_searched.csv."""
import pandas as pd
r = pd.read_csv('searches/TTS-0021/data/tic_raw.csv')
r.iloc[500:900][['ID', 'Tmag', 'Teff', 'rad', 'd']].to_csv('searches/TTS-0122/data/sample.csv', index=False)
r.iloc[900:][['ID', 'Tmag', 'Teff', 'rad', 'd']].to_csv('searches/TTS-0122/data/not_yet_searched.csv', index=False)
