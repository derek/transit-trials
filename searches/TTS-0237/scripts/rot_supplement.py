"""Add rotation variables to the sealed set (the first draw found none: its Gaia pool filter was too narrow and the
development set had used the matching stars). Reshuffles all ids so the new stars are not last. Key never printed.
Usage: python -I rot_supplement.py <sealed folder> <key file> <n>"""
import csv, json, random, sys, os, hashlib, requests
from transit import data
from astroquery.mast import Catalogs
folder, keyf, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
rng = random.Random(2363)
key = json.load(open(keyf))
dev = {int(r['tic']) for r in csv.DictReader(open('dev/sample.csv'))}
step1 = {int(r['tic']) for r in csv.DictReader(open('step1_sample.csv'))}
excl = dev | step1 | {v['tic'] for v in key.values()}
ESA = 'https://gea.esac.esa.int/tap-server/tap/sync'
r = requests.post(ESA, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=(
    "SELECT TOP 3000 v.source_id, v.best_rotation_period AS pr, s.ra, s.dec, s.phot_g_mean_mag AS g "
    "FROM gaiadr3.vari_rotation_modulation v JOIN gaiadr3.gaia_source s USING (source_id) "
    "WHERE s.phot_g_mean_mag BETWEEN 8 AND 11.5 AND v.best_rotation_period BETWEEN 0.3 AND 12 "
    "AND s.random_index BETWEEN 40000000 AND 120000000")), timeout=300)
r.raise_for_status()
pool = list(csv.DictReader(r.text.splitlines()))
rng.shuffle(pool)
print('pool', len(pool), flush=True)
new = []
for p in pool:
    if len(new) >= N: break
    try:
        t = Catalogs.query_region(f"{p['ra']} {p['dec']}", radius=8 / 3600., catalog='Tic')
    except Exception:
        continue
    t = [x for x in t if abs(float(x['Tmag']) - float(p['g'])) < 1.2] if len(t) else []
    if not t: continue
    tic = int(min(t, key=lambda x: float(x['Tmag']))['ID'])
    if tic in excl: continue
    try:
        st = data.star(tic)
        if int((st.get('gaia') or {}).get('source_id') or 0) != int(p['source_id']): continue
        data.load(tic)
    except Exception:
        continue
    excl.add(tic)
    new.append(dict(tic=tic, group='rotator', truth_period=float(p['pr'])))
    print('rot', len(new), flush=True)
rows = [dict(v) for v in key.values()] + new
rng.shuffle(rows)
pub = [dict(id=f'PS-{i + 1:03d}', tic=x['tic']) for i, x in enumerate(rows)]
with open(os.path.join(folder, 'inputs.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['id', 'tic']); w.writeheader(); w.writerows(pub)
json.dump({p['id']: x for p, x in zip(pub, rows)}, open(keyf, 'w'), indent=1)
h = hashlib.sha256(open(keyf, 'rb').read()).hexdigest()
open(os.path.join(folder, 'key.sha256'), 'w').write(h + '  answer_key.json\n')
print(len(rows), 'stars; key sha256', h)
