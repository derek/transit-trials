# Gaia DR3 binarity diagnostics of TIC 38699429 compared with 'peers': stars of similar G (16.3-17.3),
# colour (G-RP 1.34-1.43) and distance (parallax 12-25 mas), queried from the Heidelberg Gaia TAP mirror.
import numpy as np, pandas as pd, json
p=pd.read_csv('../data/peers.csv'); tid=4676612253064169344
p=p[p.source_id!=tid]
def cstar(C,x):
    f=np.where(x<0.5,1.154360+0.033772*x+0.032277*x**2,np.where(x<4,1.162004+0.011464*x+0.049255*x**2-0.005879*x**3,1.057572+0.140537*x))
    return C-f
tgt=dict(ruwe=1.0873411,ipd_frac_multi_peak=0,ipd_gof_harmonic_amplitude=0.027469702,astrometric_excess_noise_sig=11.363372,
         cstar=float(cstar(1.5961548,3.624631)))
p['cstar']=cstar(p.phot_bp_rp_excess_factor,p.bp_rp)
out={'n_peers':int(len(p))}
for k in tgt:
    v=p[k].dropna().values; out[k]=dict(target=tgt[k],peer_median=float(np.median(v)),percentile=float((v<tgt[k]).mean()*100),
        peer_p84=float(np.percentile(v,84)),peer_p97=float(np.percentile(v,97.7)))
out['frac_peers_ipdfmp_gt0']=float((p.ipd_frac_multi_peak>0).mean())
for k,v in out.items(): print(k,v)
json.dump(out,open('../data/gaia_peers.json','w'),indent=1)
