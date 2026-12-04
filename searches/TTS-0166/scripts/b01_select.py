"""Gaia B15c slice: DR4 SB1 low-mass sample (TTS-0162 data/b15b_sb1_lowmass.csv.gz) matched to the TIC by Gaia id at MAST
(tic_ids.py, random order, 100 ids per query, time-capped), then minimum mass from the TIC host mass, dwarfs, Tmag<=11, brightest N."""
import sys, glob, numpy as np, pandas as pd
N = int(sys.argv[1]) if len(sys.argv) > 1 else 120
d = pd.read_csv('b15b_sb1_lowmass.csv.gz')
t = pd.concat([pd.read_csv(f) for f in glob.glob('tic_parts/*.csv')]).drop_duplicates('ID')
t = t[t.disposition.fillna('') != 'DUPLICATE']; t['source_id'] = t.GAIA.astype('int64')
t = t.rename(columns={'ID': 'tic', 'ra': 'tic_ra', 'dec': 'tic_dec'}).drop(columns=['GAIA'])
m = d.merge(t, on='source_id', how='inner')
print('sample', len(d), 'TIC-matched by Gaia id', len(m), f'({100*len(m)/len(d):.1f}%)')
M1 = m.mass.where(m.mass > 0); m2 = (m.fm * M1**2) ** (1/3)
for _ in range(30): m2 = (m.fm * (M1 + m2)**2) ** (1/3)
m['msini_MJ'] = m2 * 1047.57
a_rs = 215.03 * ((M1 + m2) * (m.period/365.25)**2) ** (1/3) / m.rad
m['transit_prob'] = (1 + 0.1/m.rad) / a_rs
m['period_error'] = m.period_error
m['gaia_candidate_id'] = m.source_id.astype(str); m['known_system'] = np.nan
ok = m.msini_MJ.notna() & (m.msini_MJ < 80) & (m.logg >= 3.8) & (m.Tmag <= 11) & m.rad.notna()
print('msini<80 MJ, dwarf, T<=11:', ok.sum())
s = m[ok].sort_values('Tmag')
s.head(N).to_csv('sample.csv', index=False); s.iloc[N:].to_csv('not_yet_searched.csv', index=False)
print(s.head(N)[['msini_MJ','period','Tmag','transit_prob']].describe())
