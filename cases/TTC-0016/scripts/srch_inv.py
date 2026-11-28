# Null test: identical search on flux-inverted light curves (dips <-> brightenings).
# Anything the pipeline finds here is a false alarm by construction.
import numpy as np, json, sys, os, glob
import srch3
def prep_inv(fn):
    z=np.load(fn); t=z['t'];f=2-z['f'].astype(float)
    o=np.argsort(t); t,f=t[o],f[o]
    tb,fb,c=srch3.binlc(t,f,15/1440.)
    fl=srch3.detrend(tb,fb,cad=15/1440.)
    g=np.isfinite(fl); tb,fl=tb[g],fl[g]
    sd=1.4826*np.median(np.abs(fl-np.median(fl)))
    g=(fl<1+4*sd)&(fl>1-20*sd)
    return tb[g],fl[g],sd
srch3.prep=prep_inv
if __name__=='__main__':
    from multiprocessing import Pool
    out=sys.argv[1]; done=set()
    if os.path.exists(out):
        for l in open(out): done.add(json.loads(l)['tic'])
    fs=[f for f in sorted(glob.glob('lcs/*.npz')) if int(os.path.basename(f)[:-4]) not in done]
    with Pool(int(sys.argv[2])) as p, open(out,'a') as fo:
        for r in p.imap_unordered(srch3.run,fs):
            fo.write(json.dumps(r)+'\n'); fo.flush()
    print('INVDONE',flush=True)
