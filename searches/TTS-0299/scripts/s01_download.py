"""Slow nearby disc stars from Gaia DR4 (PLAN.md): parallax > 5 mas, parallax_over_error > 5, v_tan <= 85 km/s, bp_rp present.
ESA Gaia archive TAP, one HEALPix level-2 source_id range per query (192 pieces); the main-sequence line is applied later in pandas
(log of a negative parallax and a division by a zero parallax both fail inside the archive query, so the speed cut is written without a division)."""
import io, sys, time, os
import requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
URL = 'https://gea.esac.esa.int/tap-server/tap/sync'
W = 2 ** 55
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/fp3/dr4'
os.makedirs(OUT, exist_ok=True)


def piece(k, lo=None, hi=None, depth=0):
    lo = k * W if lo is None else lo; hi = (k + 1) * W if hi is None else hi
    sql = f"""SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,pmra_error,pmdec_error,phot_g_mean_mag,bp_rp
FROM gaiadr4.gaia_source WHERE source_id>={lo} AND source_id<{hi} AND parallax>5 AND parallax_over_error>5 AND bp_rp IS NOT NULL
AND (pmra*pmra+pmdec*pmdec)<=(85.0*parallax/4.74047)*(85.0*parallax/4.74047)"""
    for att in range(8):
        try:
            r = requests.post(URL, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql), timeout=170)
            if r.status_code == 200 and r.text.startswith('source_id'):
                d = pd.read_csv(io.StringIO(r.text))
                if len(d) >= 49999 and depth < 3:         # hit a row cap: split the range in two
                    mid = (lo + hi) // 2
                    return pd.concat([piece(k, lo, mid, depth + 1), piece(k, mid, hi, depth + 1)])
                return d
            print('retry', k, r.status_code, r.text[:80].replace('\n', ' '), flush=True)
        except Exception as e:
            print('retry exc', k, e, flush=True)
        time.sleep(10)
    raise RuntimeError(f'piece {k} failed')


def one(k):
    f = f'{OUT}/p{k:03d}.csv'
    if os.path.exists(f):
        return k, -1
    d = piece(k); d.to_csv(f, index=False); return k, len(d)


if __name__ == '__main__':
    t = time.time(); tot = 0
    with ThreadPoolExecutor(4) as ex:
        for k, n in ex.map(one, range(192)):
            tot += max(n, 0)
            if k % 10 == 0:
                print(k, n, tot, round(time.time() - t), flush=True)
    print('done', tot)
