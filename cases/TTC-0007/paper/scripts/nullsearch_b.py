# Rebuild the search null: run the ORIGINAL search code (scripts/srch3.py, unchanged) on inverted light
# curves (2 - flux) of random sample stars. Dips become bumps, so the top SDE of each inverted search is a
# draw from the noise-only distribution. Also re-runs the normal search as a consistency check vs res_M.jsonl.
import numpy as np, sys, json, glob, os
sys.path.insert(0,'../../scripts'); import srch3
from multiprocessing import Pool
def run(fn):
    tic=int(os.path.basename(fn)[:-4])
    try:
        t,f,sd=srch3.prep(fn)
        P,tot,_=srch3.search(t,f,sd); z=srch3.sde(tot)
        P2,tot2,_=srch3.search(t,2-f,sd); z2=srch3.sde(tot2)
        return dict(tic=tic,sde=float(z.max()),P=float(P[np.argmax(z)]),inv_sde=float(z2.max()),inv_P=float(P2[np.argmax(z2)]))
    except Exception as e: return dict(tic=tic,err=str(e))
if __name__=='__main__':
    fs=sorted(glob.glob('/tmp/claude-0/null/lcs/*.npz'))[::-1]
    with Pool(int(sys.argv[1])) as p, open('../data/null_search_b.jsonl','w') as fo:
        for r in p.imap_unordered(run,fs): fo.write(json.dumps(r)+'\n'); fo.flush()
