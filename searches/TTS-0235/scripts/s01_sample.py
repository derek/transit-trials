"""Pick 25 known eclipsing binaries (TESS-EB catalogue, Prsa+2022) and 25 control stars. Seeded; writes data/sample.csv.

Controls are NOT proven quiet: they are bright TESS dwarfs that are not in the TESS-EB catalogue, are not flagged
variable in Gaia DR3, and have a 2-minute SPOC light curve. Any variability the detector finds in them is reported.
Run with the DIPLO venv:  python -I s01_sample.py <ebs.tsv> <out sample.csv>
"""
import csv, random, sys
import numpy as np
from transit import data

ebs_file, out = sys.argv[1], sys.argv[2]
rng = random.Random(233)
rows = []
for ln in open(ebs_file):
    if ln.startswith('#') or not ln.strip() or ln.startswith('TIC') or ln.startswith(' ') or ln.startswith('-'):
        continue
    p = ln.rstrip('\n').split('\t')
    try:
        rows.append(dict(tic=int(p[0]), per=float(p[1]), morph=float(p[2]), tmag=float(p[3]), nsec=len(p[4].split(','))))
    except Exception:
        pass
ebset = {r['tic'] for r in rows}
ok = [r for r in rows if r['tmag'] < 11.5 and 0.3 < r['per'] < 12 and r['nsec'] >= 2]
det = [r for r in ok if r['morph'] < 0.5]
cont = [r for r in ok if r['morph'] >= 0.7]
rng.shuffle(det); rng.shuffle(cont)
pos = det[:12] + cont[:13]
out_rows = []
for r in pos:
    out_rows.append(dict(tic=r['tic'], group='known EB', truth_period=r['per'], morph=r['morph'], tmag=r['tmag']))
# controls: MAST TIC cones
from astroquery.mast import Catalogs
ctrl = []
tries = 0
while len(ctrl) < 25 and tries < 60:
    tries += 1
    ra, dec = rng.uniform(0, 360), np.degrees(np.arcsin(rng.uniform(-0.9, 0.9)))
    try:
        t = Catalogs.query_region(f'{ra} {dec}', radius=0.3, catalog='Tic')
    except Exception as e:
        print('tic query failed', e); continue
    t = t[(t['Tmag'] > 8) & (t['Tmag'] < 10.5) & (t['lumclass'] == 'DWARF') & (t['Teff'] > 4500) & (t['Teff'] < 6500)]
    for r in t[:2]:
        tic = int(r['ID'])
        if tic in ebset or any(c['tic'] == tic for c in ctrl):
            continue
        try:
            L = data.load(tic)
            st = data.star(tic)
        except Exception as e:
            continue
        g = (st.get('gaia') or {}) if isinstance(st, dict) else {}
        if str(g.get('phot_variable_flag', '')).upper() == 'VARIABLE':
            continue
        ctrl.append(dict(tic=tic, group='control', truth_period='', morph='', tmag=float(r['Tmag'])))
        print('control', tic, len(ctrl), flush=True)
        if len(ctrl) >= 25:
            break
out_rows += ctrl
with open(out, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['tic', 'group', 'truth_period', 'morph', 'tmag'])
    w.writeheader(); w.writerows(out_rows)
print(len(out_rows), 'stars')
