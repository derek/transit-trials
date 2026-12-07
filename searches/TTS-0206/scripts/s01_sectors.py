"""H-0179 test: count TESS full-frame sectors (lccache.sectors_observed) for every star of the
TTS-0042 Gaia DR3 low-mass-companion sample (783 stars), split by which search measured it:
TTS-0042 (TESS-SPOC, 512), TTS-0155 (QLP, 241), TTS-0179 leftovers (30).
Positions for the MAST TESScut sector service come from the sample's Gaia DR3 ra/dec (patched into
lccache._coords so no TIC catalogue call is needed; a cached sector list is used as is).
Usage (repo root): python searches/TTS-0206/scripts/s01_sectors.py"""
import csv, gzip, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import lccache

D = 'searches/'
samp = {r['tic']: r for r in csv.DictReader(open(D + 'TTS-0042/data/sample_all.csv')) if r['tic']}
cov = list(csv.DictReader(open(D + 'TTS-0042/data/coverage.csv')))
grp = {r['tic']: ('TTS-0042' if r['measured'] == 'True' else None) for r in cov}
for l in gzip.open(D + 'TTS-0155/data/search.jsonl.gz'):
    r = json.loads(l)
    grp[str(r['tic'])] = 'TTS-0179' if 'error' in r else 'TTS-0155'
left = [t for t, g in grp.items() if g is None]
print('stars', len(grp), 'unassigned', len(left), file=sys.stderr)

_orig = lccache._coords
def _coords(tic):
    r = samp.get(str(int(tic)))
    if r and r['ra']:
        return float(r['ra']), float(r['dec'])
    return _orig(tic)
lccache._coords = _coords

def one(t):
    for k in range(3):
        try:
            return t, lccache.sectors_observed(int(t)), None
        except Exception as e:  # recorded, never counted as zero sectors
            err = repr(e)[:200]; time.sleep(2 * (k + 1))
    return t, None, err

t0 = time.time()
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, sorted(grp)))
lccache.flush() if hasattr(lccache, 'flush') else None
out = [{'tic': t, 'group': grp[t], 'sectors': s, 'error': e} for t, s, e in res]
json.dump(out, open(D + 'TTS-0206/data/sectors_all.json', 'w'))
print('done in %.0f s, errors %d' % (time.time() - t0, sum(1 for r in out if r['error'])), file=sys.stderr)
