"""Step 4b: known-system cross-match for every star with a peak passing S1-S2 (real or upside-down):
published lists of variable/binary hot subdwarfs (dl/lit/, 5" from the J2000 position), AAVSO VSX (60"),
TOI/CTOI lists and SPOC TCEs. Writes known_matches.csv (TESScut slice 2: gated_T.csv) (one row per star x source, with any period)."""
import sys, glob, re, json, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
a = pd.read_csv('results/gated_T.csv'); s = pd.read_csv('sample.csv').drop_duplicates('tic').set_index('tic')
s['Name'] = 'Gaia EDR3 ' + s.GaiaEDR3.astype(str)
# TESScut slice 3a: stars above this slice's own null (10.47) after S1-S2, plus the 10 strongest real signals of any kind
r0 = a[(a.kind == 'real') & (a['rank'] == 0)].sort_values('sde', ascending=False)
tics = sorted(set(a[(a.ff_outcome == 'pass') & (a.sde > 10.47)].tic) | set(r0.tic[:10]))
rows = []
lit = {}
for f in glob.glob('dl/lit/*.csv'):
    d = pd.read_csv(f, low_memory=False); lit[f.split('/')[-1][:-4]] = d
def per_cols(d): return [c for c in d.columns if re.fullmatch(r'(P|Per|Period|Porb|PerG|PerT)', c)]
for tic in tics:
    ra, de = s.loc[tic, '_RA.icrs'], s.loc[tic, '_DE.icrs']
    for name, d in lit.items():
        sep = np.hypot((d._RAJ2000 - ra) * np.cos(np.radians(de)), d._DEJ2000 - de) * 3600
        for i in np.where(sep < 5)[0]:
            r = d.iloc[i]; pc = per_cols(d)
            rows.append(dict(tic=tic, source=name, sep=round(sep.iloc[i], 1), period=';'.join(str(r[c]) for c in pc) or '',
                             note=' '.join(str(r[c]) for c in d.columns if c in ('Type', 'Class', 'Remarks', 'Alias', 'Name', 'Object', 'Target'))[:120]))
    try:
        v = lc.vsx_cone(ra=ra, dec=de, radius_arcsec=60)
        for r in v.itertuples():
            sep = np.hypot((r.ra - ra) * np.cos(np.radians(de)), r.dec - de) * 3600
            rows.append(dict(tic=tic, source='VSX', sep=round(sep, 1), period=str(getattr(r, 'period', '')), note=f"{r.name} {getattr(r, 'var_type', '')}"))
    except Exception as e:
        rows.append(dict(tic=tic, source='VSX', note='UNMEASURED ' + repr(e)[:80]))
toi = lc.toi_table(); ctoi = lc.ctoi_table()
tcol = [c for c in toi.columns if 'TIC' in c][0]; ccol = [c for c in ctoi.columns if 'TIC' in c][0]
pcol = [c for c in toi.columns if c.lower().startswith('period')][0]
for tic in tics:
    for r in toi[toi[tcol] == tic].itertuples(): rows.append(dict(tic=tic, source='TOI', period=str(getattr(r, pcol.replace(' ', '_'), '')), note=str(r)[:100]))
    for r in ctoi[ctoi[ccol] == tic].itertuples(): rows.append(dict(tic=tic, source='CTOI', note=str(r)[:100]))
try:
    tce = lc.tce_tables()
    tc = [c for c in tce.columns if c.lower() in ('ticid', 'tic', 'tic_id')][0]
    pc = [c for c in tce.columns if 'period' in c.lower()][0]
    for r in tce[tce[tc].isin(tics)].itertuples(): rows.append(dict(tic=getattr(r, tc), source='SPOC TCE', period=str(getattr(r, pc))))
except Exception as e:
    print('TCE look-up', repr(e)[:200])
k = pd.DataFrame(rows); k['name'] = k.tic.map(s.Name); k.to_csv('known_matches.csv', index=False)
print(toi.attrs.get('fetched_utc'), ctoi.attrs.get('fetched_utc'))
print(k.to_string())
