"""B23 step 1 (cheap): for each of the 15 TTS-0152 leads, fold the TESS light curve on Gaia's DR4 orbit period and
measure primary eclipse depth, depth at phase 0.5, odd/even, number of eclipses seen; Gaia neighbours within 63" and
the largest dip each could cause if it vanished completely (its share of the light)."""
import sys, json, numpy as np, pandas as pd
from multiprocessing import Pool
import lccache as lc
from transit import data, periodic, vet
S = pd.read_csv('stars.csv'); S = S[S.cls.str.startswith('uncat')]
import gzip
PK = {}
for l in gzip.open('search.jsonl.gz','rt'):
    r_ = json.loads(l)
    if not r_['invert'] and 'peaks' in r_: PK[r_['tic']] = r_['peaks']
def job(tic):
    r = S[S.tic == tic].iloc[0]
    out = dict(tic=int(tic), gaia_P=r.gaia_P, which=r.which, G=r.G)
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        half = r.which == 'P/2'
        pk = [p for p in PK[tic] if abs(p['P'] / r.P_tess - 1) < 3e-3]
        pk = max(pk, key=lambda p: p['sde'])
        V = vet.measure(L, st, pk)
        out.update({k: V[k] for k in ('P', 't0', 'dur_h', 'depth_ppm', 'snr', 'sd', 'depth', 'depth_e', 'odd', 'odd_e', 'even', 'even_e', 'sec05', 'sec05_e', 'ntr', 'oe_sig_scatter', 'season_snr', 'oot_chi2_red', 'max_ev_frac', 'rotP', 'rotPow')})
        out['peak_P'] = pk['P']; out['peak_sde'] = pk['sde']; out['mode'] = pk['mode']
    except Exception as ex:
        import traceback; out['error'] = f'{type(ex).__name__}: {ex}'[:200]
    return out
if __name__ == '__main__':
    tics = S.tic.astype(int).tolist()
    with Pool(4) as p, open('out/step1.jsonl', 'w') as fh:
        for o in p.imap_unordered(job, tics):
            fh.write(json.dumps(o, default=float) + '\n'); fh.flush(); print(o['tic'], o.get('error', 'ok'), o.get('neigh_error', ''), flush=True)
