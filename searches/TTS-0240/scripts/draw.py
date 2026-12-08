"""Pulse third try (TTS-0240): draw the sealed Kepler-field set. Committed before the draw.

Usage: python -I draw.py <work_dir> <key_out.json> <inputs_out.csv> <exclude.csv>...
Truth comes from Kepler, which watched these stars for four years at about ten times TESS's precision:
  quiet     McQuillan, Mazeh & Aigrain 2014 (J/ApJS/211/24 table2): no rotation period found at all (blank Prot)
  rotator   McQuillan+2014 table1: rotation period 0.3-12 d (truth = Prot)
  detached  Kepler EB catalogue, Kirk+2016 (J/AJ/151/68): morphology < 0.5, period 0.15-15 d (truth = Per)
  contact   Kepler EB catalogue: morphology >= 0.7, period 0.15-15 d (truth = Per)
Every group: Kepler magnitude < 12.8 (NASA Exoplanet Archive keplerstellar), not a planet host (KOI candidate or
confirmed); quiet stars are no KOI at all; quiet and rotators are not in the EB catalogue; not in any earlier Pulse set, and a NASA TESS light curve that loads.
VizieR copy used: vizier.cfa.harvard.edu (the Strasbourg copy was down on 7 Dec 2026)."""
import csv, json, os, random, sys, hashlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
SEED, N = 20261208, dict(quiet=300, detached=40, contact=40, rotator=25)
VZ = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-out.max=unlimited&-source='
NEA = 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync?format=csv&query='
SRC = {'mcq_nonper.tsv': VZ + 'J/ApJS/211/24/table2&-out=KIC,Teff,log(g),Prot,_RA,_DE',
       'mcq_per.tsv': VZ + 'J/ApJS/211/24/table1&-out=KIC,Teff,log(g),Prot,e_Prot,Rper,_RA,_DE',
       'kebc.tsv': VZ + 'J/AJ/151/68&-out.all',
       'kstel_bright.csv': NEA + 'select+distinct+kepid,kepmag,teff,logg+from+keplerstellar+where+kepmag<12.8',
       'koi_disp.csv': NEA + 'select+kepid,koi_disposition+from+cumulative'}


def fetch(work):
    for fn, url in SRC.items():
        p = os.path.join(work, fn)
        if not os.path.exists(p):
            urllib.request.urlretrieve(url, p)


def vz(fn):
    lines = [l.rstrip('\n') for l in open(fn) if not l.startswith('#') and l.strip()]
    hdr = lines[0].split('\t')
    return [dict(zip(hdr, [x.strip() for x in l.split('\t')])) for l in lines[3:] if len(l.split('\t')) == len(hdr)]


def pools(work):
    kp = {int(r['kepid']): float(r['kepmag']) for r in csv.DictReader(open(os.path.join(work, 'kstel_bright.csv')))}
    kois = list(csv.DictReader(open(os.path.join(work, 'koi_disp.csv'))))
    koi = {int(r['kepid']) for r in kois}                                    # any KOI: never a quiet star
    host = {int(r['kepid']) for r in kois if r['koi_disposition'] in ('CONFIRMED', 'CANDIDATE')}  # planet hosts: no group
    eb = vz(os.path.join(work, 'kebc.tsv'))
    ebk = {int(r['KIC']) for r in eb}
    bright = lambda k: kp.get(k, 99) < 12.8 and k not in host
    out = dict(quiet=[], rotator=[], detached=[], contact=[])
    for r in vz(os.path.join(work, 'mcq_nonper.tsv')):
        k = int(r['KIC'])
        if not r['Prot'] and bright(k) and k not in ebk and k not in koi:
            out['quiet'].append((k, ''))
    for r in vz(os.path.join(work, 'mcq_per.tsv')):
        k = int(r['KIC'])
        if r['Prot'] and 0.3 <= float(r['Prot']) <= 12 and bright(k) and k not in ebk:
            out['rotator'].append((k, float(r['Prot'])))
    for r in eb:
        k = int(r['KIC'])
        if not (r['Per'] and r['Morph'] and bright(k)):
            continue
        per, mo = float(r['Per']), float(r['Morph'])
        if 0.15 <= per <= 15:
            if mo < 0.5:
                out['detached'].append((k, per))
            elif mo >= 0.7:
                out['contact'].append((k, per))
    for g in out:                                        # one row per star, in a fixed order before shuffling
        seen = {}
        for k, p in sorted(out[g]):
            seen.setdefault(k, p)
        out[g] = sorted(seen.items())
    return out


def tic_for(kics):
    from astroquery.mast import Catalogs
    t = Catalogs.query_criteria(catalog='Tic', KIC=[str(k) for k in kics])
    m = {}
    for row in t:
        m.setdefault(int(row['KIC']), []).append(int(row['ID']))
    return {k: v[0] for k, v in m.items() if len(v) == 1}       # a KIC matched to two TIC stars is left out


def avail(tic):
    from transit import data
    try:
        data.load(tic)
        return True
    except Exception:
        return False


def main():
    work, key_out, inputs_out = sys.argv[1:4]
    excl = set()
    for fn in sys.argv[4:]:
        excl |= {int(r['tic']) for r in csv.DictReader(open(fn))}
    fetch(work)
    P = pools(work)
    print('pool sizes', {g: len(v) for g, v in P.items()}, flush=True)
    rng = random.Random(SEED)
    chosen, used = [], set(excl)
    for g in ('detached', 'contact', 'rotator', 'quiet'):
        pool = list(P[g])
        rng.shuffle(pool)
        got, i = 0, 0
        while got < N[g] and i < len(pool):
            batch = pool[i:i + 60]; i += 60
            tics = tic_for([k for k, _ in batch])
            cand = [(k, p, tics[k]) for k, p in batch if k in tics and tics[k] not in used]
            with ThreadPoolExecutor(8) as ex:
                ok = list(ex.map(lambda c: avail(c[2]), cand))
            for (k, p, tic), good in zip(cand, ok):
                if good and got < N[g] and tic not in used:
                    chosen.append(dict(tic=tic, kic=k, group=g, truth_period=p)); used.add(tic); got += 1
        print(g, 'drawn', got, 'of', N[g], 'after', i, 'pool stars', flush=True)
    rng.shuffle(chosen)
    key = {f'PK-{j + 1:03d}': c for j, c in enumerate(chosen)}
    os.makedirs(os.path.dirname(key_out), exist_ok=True)
    with open(key_out, 'w') as fh:
        json.dump(key, fh, indent=1)
    with open(inputs_out, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['id', 'tic'])
        for i, c in key.items():
            w.writerow([i, c['tic']])
    print('key sha256', hashlib.sha256(open(key_out, 'rb').read()).hexdigest())


if __name__ == '__main__':
    main()
