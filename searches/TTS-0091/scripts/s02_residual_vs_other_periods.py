"""Box search of the residual (binary removed) at 11 x the binary period vs 141 random other periods 2.5-3.2 d, and upside-down."""
import numpy as np, json
P=0.2577053
out={}
for src in ['spoc2min','tess-spoc']:
    z=np.load(f'data/{src}.npz'); t,f,res=z['t'],z['f'],z['res']
    ok=np.isfinite(res); t,res,f=t[ok],res[ok],f[ok]
    sd=1.4826*np.median(np.abs(res-np.median(res)))
    def best(y,Pt,nph=200,w=0.012):  # w = box half-width in phase-fraction of period? use 2.5 h box
        ph=(t/Pt)%1; dur=0.1/Pt
        best=(0,0,0)
        for c in np.linspace(0,1,nph,endpoint=False):
            d=np.abs(((ph-c+0.5)%1)-0.5)<dur/2
            n=d.sum()
            if n<20: continue
            dep=-np.mean(y[d]); snr=dep/(sd/np.sqrt(n))
            if snr>best[0]: best=(snr,dep,c)
        return best
    real=best(res,11*P); 
    rng=np.random.default_rng(1)
    grid=[]
    for Pt in rng.uniform(2.5,3.2,150):
        if min(abs(Pt/P-np.round(Pt/P)),1)<0.02: continue
        grid.append(best(res,Pt)[0])
    inv=[best(-res,Pt)[0] for Pt in [11*P]+list(rng.uniform(2.5,3.2,60))]
    raw=best(f-1,11*P)
    out[src]=dict(sd_point=float(sd), at_11P=dict(snr=real[0],depth=real[1],phase=real[2]),
       raw_at_11P=dict(snr=raw[0],depth=raw[1]),
       other_periods_n=len(grid), other_max=float(max(grid)), other_median=float(np.median(grid)),
       other_p95=float(np.percentile(grid,95)), inverted_at_11P=float(inv[0]), inverted_max=float(max(inv)))
print(json.dumps(out,indent=1)); json.dump(out,open('data/residual_vs_other_periods.json','w'),indent=1)
