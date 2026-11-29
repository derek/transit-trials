"""Sample: the 400 brightest K dwarfs (Teff 3900-5200 K, within 150 pc, >= 10 TESS-SPOC sectors) from planet run 3's
target list (/mnt/project-files/discovery-tess-planets/candidate3/data/targets3.csv, 4,557 stars). Run 3 searched
these stars for REPEATING dips only; this run looks for SINGLE dips (one transit of a long-period planet).
   python3 searches/TTS-0072/scripts/s01_sample.py   -> searches/TTS-0072/data/sample.csv"""
import os
import pandas as pd
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = '/mnt/project-files/discovery-tess-planets/candidate3/data/targets3.csv'
N = 400
d = pd.read_csv(SRC).sort_values('Tmag')
cols = ['tic', 'Tmag', 'Teff', 'rad', 'mass', 'd', 'contratio', 'ra', 'dec', 'nsec']
d.iloc[:N][cols].to_csv(os.path.join(HERE, 'data', 'sample.csv'), index=False)
d.iloc[N:][cols].to_csv(os.path.join(HERE, 'data', 'not_yet_searched.csv'), index=False)
print('sample', N, 'Tmag', d.Tmag.iloc[0], '-', d.Tmag.iloc[N - 1], '; left', len(d) - N)
