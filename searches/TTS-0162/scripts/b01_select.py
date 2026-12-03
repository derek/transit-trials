"""Slice selection for Gaia B15b (wider DR4 speed-only sample). Input: cand_tic.parquet = DR4 nss_two_body_orbit rows
of type SB1/AstroSpectroSB1 with 0.5 <= P < 30 d, mass function < 3.85e-4 Msun (minimum companion mass under ~80 MJ for a
1 Msun host), K/sigma_K >= 5, not on the Gaia-RVOI list (searched in TTS-0161), matched to the TIC by Gaia id.
Here: minimum mass from the TIC host mass; keep msini < 80 MJ, dwarfs (logg >= 3.8), Tmag <= 11; slice = brightest N."""
import sys, numpy as np, pandas as pd
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
m = pd.read_parquet('cand_tic.parquet')
m = m[m.ID.notna()].drop_duplicates('source_id')
M1 = m.mass.where(m.mass > 0)
# solve fm = m2^3 / (M1+m2)^2 for m2 (Msun) by iteration
m2 = (m.fm * M1**2) ** (1/3)
for _ in range(30): m2 = (m.fm * (M1 + m2)**2) ** (1/3)
m['msini_MJ'] = m2 * 1047.57
a_rs = 215.03 * ((M1 + m2) * (m.period/365.25)**2) ** (1/3) / m.rad
m['transit_prob'] = (1 + 0.1/m.rad) / a_rs   # Jupiter-size companion
ok = m.msini_MJ.notna() & (m.msini_MJ < 80) & (m.logg >= 3.8) & (m.Tmag <= 11)
print('TIC matched', len(m), '; msini<80 MJ, dwarf, T<=11:', ok.sum())
s = m[ok].sort_values('Tmag')
s.rename(columns={'ID':'tic'}).head(N).to_csv('sample.csv', index=False)
s.rename(columns={'ID':'tic'}).iloc[N:].to_csv('not_yet_searched.csv', index=False)
print(s.head(N)[['msini_MJ','period','Tmag','transit_prob']].describe())
