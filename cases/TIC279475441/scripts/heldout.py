# Held-out check: QLP sectors 97-98 are newer than the s1-s96 QLP search that produced the TOI.
# Is the dip there at the predicted time with the predicted depth? Box depth (1 h) and a timing scan.
import numpy as np, json
P,T0=2.6812207710,2460931.895775-2457000
z=np.load('lc_qlp.npz'); t,f,s=z['t'],z['f'],z['sector']
out={}
for lab,m in [('s1-s96',s<=96),('s97-s98',s>=97)]:
    tt,ff=t[m],f[m]; x=(((tt-T0)/P+0.5)%1-0.5)*P
    out_=(np.abs(x)>0.2)&(np.abs(x)<0.6); base=np.median(ff[out_]); sd=np.std(ff[out_])
    k=np.abs(x)<0.5/24; dep=base-ff[k].mean(); e=sd/np.sqrt(k.sum())
    sh=np.arange(-0.1,0.1001,0.0025); d=[base-ff[np.abs(x-q)<0.5/24].mean() for q in sh]
    out[lab]=dict(depth_ppm=float(dep*1e6),err_ppm=float(e*1e6),snr=float(dep/e),best_shift_min=float(sh[int(np.argmax(d))]*1440),n_in=int(k.sum()),
                  n_transits=int(len(np.unique(np.round((tt[k]-T0)/P)))))
out['depth_difference_sigma']=float((out['s97-s98']['depth_ppm']-out['s1-s96']['depth_ppm'])/np.hypot(out['s97-s98']['err_ppm'],out['s1-s96']['err_ppm']))
print(json.dumps(out,indent=1)); json.dump(out,open('heldout.json','w'),indent=1)
