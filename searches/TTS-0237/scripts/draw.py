"""Draw the Pulse development set and the sealed blind set (non-planet stars with settled answers).

Groups (per set): detached EB 40, contact-like EB 40, rotation variable 40, quiet control 80.
Truth: EB period = TESS-EB catalogue (Prsa+2022, VizieR); rotation period = Gaia DR3 vari_rotation_modulation
best_rotation_period (ESA TAP; the Heidelberg copy does not hold the DR3 variability tables); quiet = Gaia DR3
phot_variable_flag != VARIABLE, RUWE < 1.4, not in the TESS-EB catalogue, not in Gaia DR3 vari_summary, no Gaia DR3
two-body orbit, Tmag 8-11.5, dwarf, 4500-6500 K, and a SPOC 2-minute light curve.
Disjoint from TTS-0235's 50 stars and from each other. Seeds fixed. The sealed set's key goes only to the key file.
Usage (DIPLO venv): python -I draw.py dev|sealed <out folder>
"""
import csv, json, random, sys, os, hashlib, requests
import numpy as np
from transit import data

MODE, OUT = sys.argv[1], sys.argv[2]
SEED = {'dev': 2361, 'sealed': 2362}[MODE]
N = dict(detached=40, contact=40, rotator=40, quiet=80)
rng = random.Random(SEED)
HERE = os.path.dirname(os.path.abspath(__file__))
step1 = {int(r['tic']) for r in csv.DictReader(open(os.path.join(HERE, 'step1_sample.csv')))}
other = set()
if MODE == 'sealed':                                  # disjoint from the dev set
    other = {int(r['tic']) for r in csv.DictReader(open(os.path.join(HERE, 'dev', 'sample.csv')))}
excl = step1 | other

ebs = []
for ln in open(os.path.join(HERE, 'prsa_ebs.tsv')):
    if ln.startswith('#') or not ln.strip() or ln.startswith('TIC') or ln.startswith(' ') or ln.startswith('-'):
        continue
    p = ln.rstrip('\n').split('\t')
    try:
        ebs.append(dict(tic=int(p[0]), per=float(p[1]), morph=float(p[2]), tmag=float(p[3])))
    except Exception:
        pass
ebset = {r['tic'] for r in ebs}


def avail(tic):
    try:
        data.load(tic); return True
    except Exception:
        return False


def take(pool, n, kind):
    rng.shuffle(pool)
    out = []
    for r in pool:
        if r['tic'] in excl:
            continue
        if avail(r['tic']):
            out.append(r); excl.add(r['tic'])
            print(kind, len(out), flush=True)
            if len(out) >= n:
                break
    return out

okp = [r for r in ebs if 7 <= r['tmag'] <= 12 and 0.15 <= r['per'] <= 15]
det = take([r for r in okp if r['morph'] < 0.5], N['detached'], 'det')
con = take([r for r in okp if r['morph'] >= 0.7], N['contact'], 'con')
rows = [dict(tic=r['tic'], group='detached', truth_period=r['per']) for r in det] + \
       [dict(tic=r['tic'], group='contact', truth_period=r['per']) for r in con]

ESA = 'https://gea.esac.esa.int/tap-server/tap/sync'


def tap(q):
    r = requests.post(ESA, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=300)
    r.raise_for_status()
    return list(csv.DictReader(r.text.splitlines()))

# rotation variables
rot = tap("SELECT TOP 4000 v.source_id, v.best_rotation_period AS pr, s.ra, s.dec, s.phot_g_mean_mag AS g "
          "FROM gaiadr3.vari_rotation_modulation v JOIN gaiadr3.gaia_source s USING (source_id) "
          "WHERE s.phot_g_mean_mag BETWEEN 8 AND 11.5 AND v.best_rotation_period BETWEEN 0.3 AND 12 "
          "AND s.random_index < 40000000")
rng.shuffle(rot)
from astroquery.mast import Catalogs
rrows = []
for r in rot:
    if len(rrows) >= N['rotator']:
        break
    try:
        t = Catalogs.query_region(f"{r['ra']} {r['dec']}", radius=8 / 3600., catalog='Tic')
    except Exception:
        continue
    t = [x for x in t if abs(float(x['Tmag']) - float(r['g'])) < 1.2] if len(t) else []
    if not t:
        continue
    tic = int(min(t, key=lambda x: float(x['Tmag']))['ID'])
    if tic in excl or tic in ebset:
        continue
    try:
        st = data.star(tic)
        if int((st.get('gaia') or {}).get('source_id') or 0) != int(r['source_id']):
            continue
    except Exception:
        continue
    if not avail(tic):
        continue
    excl.add(tic)
    rrows.append(dict(tic=tic, group='rotator', truth_period=float(r['pr'])))
    print('rot', len(rrows), flush=True)
rows += rrows

# quiet controls
vari = set()
qrows, tries = [], 0
while len(qrows) < N['quiet'] and tries < 400:
    tries += 1
    ra, dec = rng.uniform(0, 360), float(np.degrees(np.arcsin(rng.uniform(-0.9, 0.9))))
    try:
        t = Catalogs.query_region(f'{ra} {dec}', radius=0.3, catalog='Tic')
    except Exception:
        continue
    t = [x for x in t if 8 < float(x['Tmag']) < 11.5 and str(x['lumclass']) == 'DWARF' and 4500 < float(x['Teff']) < 6500]
    rng.shuffle(t)
    for x in t[:2]:
        tic = int(x['ID'])
        if tic in excl or tic in ebset:
            continue
        try:
            st = data.star(tic); g = st.get('gaia') or {}
            if not g or str(g.get('phot_variable_flag', '')).upper() == 'VARIABLE':
                continue
            if g.get('ruwe') is None or float(g['ruwe']) >= 1.4:
                continue
            sid = int(g['source_id'])
            if tap(f"SELECT source_id FROM gaiadr3.vari_summary WHERE source_id={sid}"):
                continue
            if tap(f"SELECT source_id FROM gaiadr3.nss_two_body_orbit WHERE source_id={sid}"):
                continue
        except Exception:
            continue
        if not avail(tic):
            continue
        excl.add(tic)
        qrows.append(dict(tic=tic, group='quiet', truth_period=''))
        print('quiet', len(qrows), flush=True)
        if len(qrows) >= N['quiet']:
            break
rows += qrows

os.makedirs(OUT, exist_ok=True)
if MODE == 'dev':
    with open(os.path.join(OUT, 'sample.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['tic', 'group', 'truth_period']); w.writeheader(); w.writerows(rows)
else:                                                 # sealed: public file has shuffled ids only; key written apart
    keyfile = sys.argv[3]
    rng.shuffle(rows)
    pub = [dict(id=f'PS-{i + 1:03d}', tic=r['tic']) for i, r in enumerate(rows)]
    with open(os.path.join(OUT, 'inputs.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['id', 'tic']); w.writeheader(); w.writerows(pub)
    os.makedirs(os.path.dirname(keyfile), exist_ok=True)
    json.dump({p['id']: dict(tic=r['tic'], group=r['group'], truth_period=r['truth_period']) for p, r in zip(pub, rows)},
              open(keyfile, 'w'), indent=1)
    h = hashlib.sha256(open(keyfile, 'rb').read()).hexdigest()
    open(os.path.join(OUT, 'key.sha256'), 'w').write(h + '  answer_key.json\n')
    print('key sha256', h)
print(len(rows), 'stars', {g: sum(1 for r in rows if r['group'] == g) for g in N})
