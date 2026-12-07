"""Second-try draw, one group per process. Usage: python -I draw_group.py <group> <n> <seed> <out.jsonl>
Excludes every star of TTS-0235, the first dev set and the first (spent) sealed set. Same filters as draw.py."""
import csv, json, random, sys, os
import numpy as np, requests
from transit import data
group, N, seed, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rng = random.Random(seed)
HERE = os.path.dirname(os.path.abspath(__file__))
excl = {int(r['tic']) for r in csv.DictReader(open(os.path.join(HERE, 'step1_sample.csv')))}
excl |= {int(r['tic']) for r in csv.DictReader(open(os.path.join(HERE, 'dev', 'sample.csv')))}
excl |= {v['tic'] for v in json.load(open(os.path.join(HERE, 'sealed_private', 'answer_key.json'))).values()}
for f in os.listdir(HERE):                                  # other processes of this draw: avoid duplicates at assembly
    pass
ebs = []
for ln in open(os.path.join(HERE, 'prsa_ebs.tsv')):
    if ln.startswith(('#', 'TIC', ' ', '-')) or not ln.strip(): continue
    p = ln.rstrip('\n').split('\t')
    try: ebs.append(dict(tic=int(p[0]), per=float(p[1]), morph=float(p[2]), tmag=float(p[3])))
    except Exception: pass
ebset = {r['tic'] for r in ebs}
def avail(tic):
    try: data.load(tic); return True
    except Exception: return False
def emit(fh, **r): fh.write(json.dumps(r) + '\n'); fh.flush()
ESA = 'https://gea.esac.esa.int/tap-server/tap/sync'
def tap(q):
    import time
    for k in range(5):
        try:
            r = requests.post(ESA, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=300); r.raise_for_status()
            return list(csv.DictReader(r.text.splitlines()))
        except Exception:
            if k == 4: raise
            time.sleep(20)
n = 0
with open(out, 'a') as fh:
    if group in ('detached', 'contact'):
        pool = [r for r in ebs if 7 <= r['tmag'] <= 12 and 0.15 <= r['per'] <= 15 and ((r['morph'] < 0.5) if group == 'detached' else (r['morph'] >= 0.7)) and r['tic'] not in excl]
        rng.shuffle(pool)
        for r in pool:
            if n >= N: break
            if avail(r['tic']): emit(fh, tic=r['tic'], group=group, truth_period=r['per']); n += 1
    elif group == 'rotator':
        from astroquery.mast import Catalogs
        lo, hi = 40000000, 120000000
        pool = tap("SELECT TOP 3000 v.source_id, v.best_rotation_period AS pr, s.ra, s.dec, s.phot_g_mean_mag AS g FROM gaiadr3.vari_rotation_modulation v JOIN gaiadr3.gaia_source s USING (source_id) WHERE s.phot_g_mean_mag BETWEEN 8 AND 11.5 AND v.best_rotation_period BETWEEN 0.3 AND 12 AND s.random_index BETWEEN %d AND %d" % (lo, hi))
        rng.shuffle(pool)
        for p in pool:
            if n >= N: break
            try:
                t = Catalogs.query_region(f"{p['ra']} {p['dec']}", radius=8 / 3600., catalog='Tic')
                t = [x for x in t if abs(float(x['Tmag']) - float(p['g'])) < 1.2]
                if not t: continue
                tic = int(min(t, key=lambda x: float(x['Tmag']))['ID'])
                if tic in excl or tic in ebset: continue
                if int((data.star(tic).get('gaia') or {}).get('source_id') or 0) != int(p['source_id']): continue
                if not avail(tic): continue
            except Exception: continue
            excl.add(tic); emit(fh, tic=tic, group='rotator', truth_period=float(p['pr'])); n += 1
    else:
        from astroquery.mast import Catalogs
        tries = 0
        while n < N and tries < 800:
            tries += 1
            ra, dec = rng.uniform(0, 360), float(np.degrees(np.arcsin(rng.uniform(-0.9, 0.9))))
            try: t = Catalogs.query_region(f'{ra} {dec}', radius=0.3, catalog='Tic')
            except Exception: continue
            t = [x for x in t if 8 < float(x['Tmag']) < 11.5 and str(x['lumclass']) == 'DWARF' and 4500 < float(x['Teff']) < 6500]
            rng.shuffle(t)
            for x in t[:2]:
                tic = int(x['ID'])
                if tic in excl or tic in ebset: continue
                try:
                    g = data.star(tic).get('gaia') or {}
                    if not g or str(g.get('phot_variable_flag', '')).upper() == 'VARIABLE': continue
                    if g.get('ruwe') is None or float(g['ruwe']) >= 1.4: continue
                    sid = int(g['source_id'])
                    if tap(f"SELECT source_id FROM gaiadr3.vari_summary WHERE source_id={sid}"): continue
                    if tap(f"SELECT source_id FROM gaiadr3.nss_two_body_orbit WHERE source_id={sid}"): continue
                    if not avail(tic): continue
                except Exception: continue
                excl.add(tic); emit(fh, tic=tic, group='quiet', truth_period=''); n += 1
                if n >= N: break
print('done', group, n)
