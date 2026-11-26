# Run the identical gates on the flux-inverted null: vetting also sees the inverted light curve.
import sys,numpy as np,srch2,srch3
def prep_inv(fn):
    z=np.load(fn); t=z['t'];f=2-z['f'].astype(float); o=np.argsort(t); t,f=t[o],f[o]
    tb,fb,c=srch2.binlc(t,f,15/1440.); fl=srch2.detrend(tb,fb,cad=15/1440.)
    g=np.isfinite(fl); tb,fl=tb[g],fl[g]; sd=1.4826*np.median(np.abs(fl-np.median(fl)))
    g=(fl<1+4*sd)&(fl>1-20*sd); return tb[g],fl[g],sd
srch2.prep=prep_inv
sys.argv=['gates.py','shortlist10_inv.csv','vet10_inv.jsonl','gate_log_inv.csv']
exec(open('gates.py').read())
