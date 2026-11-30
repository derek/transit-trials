"""Sample, slice 7: the next 400 brightest K dwarfs of planet run 3's list, i.e. the first 400 rows (by TESS magnitude)
of searches/TTS-0094/data/not_yet_searched.csv (slices 1-6 = TTS-0072, TTS-0081, TTS-0084, TTS-0089, TTS-0093, TTS-0094 took the 2,400 brightest). Run 3 searched these stars
for REPEATING dips only; this run looks for SINGLE dips. Stars already in the verdicts table for this kind of search
(sample single-transit-k-dwarfs-*) are skipped.
   python3 searches/TTS-0095/scripts/s01_sample.py   -> searches/TTS-0095/data/sample.csv, not_yet_searched.csv"""
import os
import pandas as pd
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, '..', 'TTS-0094', 'data', 'not_yet_searched.csv')
N = 400
d = pd.read_csv(SRC).sort_values('Tmag', kind='stable')
d.iloc[:N].to_csv(os.path.join(HERE, 'data', 'sample.csv'), index=False)
d.iloc[N:].to_csv(os.path.join(HERE, 'data', 'not_yet_searched.csv'), index=False)
print('sample', N, 'Tmag', d.Tmag.iloc[0], '-', d.Tmag.iloc[N - 1], '; left', len(d) - N)
