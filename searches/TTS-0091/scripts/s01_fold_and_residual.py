"""BB Men = TIC 141975903: is the 2.835-d dip real, or an echo of the 0.2577-d contact binary?"""
import sys, json, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools'))
import numpy as np
from transit import data
from astropy.timeseries import BoxLeastSquares, LombScargle
T=141975903; P_EW=0.257707  # VSX / Gaia DR3 1/3.880377
out={}
for src in ['spoc2min','tess-spoc']:
    try:
        L=data.load(T,src)
    except data.Unavailable as e:
        out[src]=f'unavailable: {e}'; continue
    g=data.good(L)&np.isfinite(L['f'])
    t,f,s=L['t'][g],L['f'][g],L['s'][g]
    # normalise per sector
    for x in np.unique(s): k=s==x; f[k]=f[k]/np.nanmedian(f[k])
    secs=sorted(np.unique(s).tolist())
    # refine contact-binary period via LS on 2-harmonic
    fr=np.linspace(1/P_EW*0.999,1/P_EW*1.001,4001)
    ls=LombScargle(t,f,nterms=4); pw=ls.power(fr); P=1/fr[np.argmax(pw)]
    amp=np.nanpercentile(f,99)-np.nanpercentile(f,1)
    # per-sector binned fold model (shape can change with spots: O'Connell effect), subtract
    res=np.empty_like(f)
    nb=200
    for x in secs:
        k=s==x
        ph=((t[k]-t[k][0])/P)%1
        b=(ph*nb).astype(int)
        med=np.array([np.nanmedian(f[k][b==i]) if np.any(b==i) else np.nan for i in range(nb)])
        res[k]=f[k]-med[b]
    sd=1.4826*np.nanmedian(np.abs(res-np.nanmedian(res)))
    # search residual at 2.835 and wide
    bls=BoxLeastSquares(t,res)
    Ps=np.exp(np.linspace(np.log(0.3),np.log(15),60000))
    r=bls.power(Ps,[0.04,0.08,0.12],objective='snr')
    i=np.argmax(r.power)
    near=(Ps>2.80)&(Ps<2.87); j=np.argmax(np.where(near,r.power,-1))
    # raw data at 2.835 (before removing EW): fold depth
    bls0=BoxLeastSquares(t,f); r0=bls0.power(np.linspace(2.80,2.87,3000),[0.04,0.08,0.12],objective='snr'); j0=np.argmax(r0.power)
    out[src]=dict(sectors=secs, n=int(len(t)), P_contact=float(P), amp_peak_to_peak=float(amp), resid_sd=float(sd),
        ratio_2835_over_P=float(r0.period[j0]/P),
        raw_2835=dict(P=float(r0.period[j0]), depth=float(r0.depth[j0]), snr=float(r0.power[j0])),
        resid_best=dict(P=float(Ps[i]), depth=float(r.depth[i]), snr=float(r.power[i]), t0=float(r.transit_time[i]), dur=float(r.duration[i])),
        resid_near_2835=dict(P=float(Ps[j]), depth=float(r.depth[j]), snr=float(r.power[j])),
        resid_snr_median=float(np.median(r.power)), resid_snr_p99=float(np.percentile(r.power,99.9)))
    np.savez(f'data/{src}.npz',  # bulk light curve: local only, not committed
             t=t,f=f,res=res,s=s)
print(json.dumps(out,indent=1))
json.dump(out,open('data/fold_and_residual.json','w'),indent=1)
