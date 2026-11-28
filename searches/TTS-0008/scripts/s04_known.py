"""Known transiting / debris / eclipsing white dwarfs: positions via SIMBAD (Harvard mirror) and
whether each is in this sample. Output known_systems.csv"""
import requests, pandas as pd, numpy as np, io
NAMES = {'WD 1856+534': 'transiting giant planet (Vanderburg+2020)', 'WD 1145+017': 'transiting debris (Vanderburg+2015)',
         'ZTF J013906.17+524536.89': 'transiting debris (Vanderbosch+2020)', 'ZTF J032833.52-121945.27': 'transiting debris (Vanderbosch+2021)',
         'WD 1054-226': 'transiting debris (Farihi+2022)', 'SBSS 1232+563': 'transiting debris (Hermes+2025)',
         'WD 0145+234': 'debris disc outburst', 'GD 394': '1.1 d variability (Wilson+2020)', 'WD J091405.30+191412.25': 'evaporating planet (no transit)'}
CAV = [450781262, 53206761, 2041210548, 1000635787, 1883504789, 610682128, 600854869, 1201294971, 1936725512, 1506668467, 60040774]
rows = []
for n, note in NAMES.items():
    q = f"SELECT main_id, ra, dec FROM basic JOIN ident ON oidref=oid WHERE id='{n}'"
    try:
        r = requests.get('https://simbad.harvard.edu/simbad/sim-tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=60)
        d = pd.read_csv(io.StringIO(r.text))
        rows.append(dict(name=n, note=note, ra=d.ra[0], dec=d.dec[0], lookup='ok') if len(d) else dict(name=n, note=note, lookup='not found'))
    except Exception as e:
        rows.append(dict(name=n, note=note, lookup='error ' + repr(e)[:80]))
k = pd.DataFrame(rows)
m = pd.read_csv('wd_sample.csv')
def near(ra, dec):
    if not np.isfinite(ra): return None, None
    d = np.hypot((m.RA_ICRS - ra) * np.cos(np.radians(dec)), m.DE_ICRS - dec) * 3600
    i = d.idxmin(); return (int(m.tic[i]), round(d[i], 1), m.Gmag[i]) if d[i] < 10 else (None, None, None)
k[['tic', 'sep', 'G']] = [near(r.ra, r.dec) if r.lookup == 'ok' else (None, None, None) for r in k.itertuples()]
c = pd.DataFrame(dict(name=['Cavalier+2026 WD+dM'] * len(CAV), note='eclipsing WD + M dwarf (arXiv:2606.03850)', tic=CAV))
c = c.merge(m[['tic', 'Gmag']], on='tic', how='left').rename(columns={'Gmag': 'G'})
out = pd.concat([k, c]); out['in_sample_G17'] = out.G < 17
out.to_csv('known_systems.csv', index=False); print(out[['name', 'tic', 'G', 'in_sample_G17', 'lookup']].to_string())
