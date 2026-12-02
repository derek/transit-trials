# Run from the repository root with the pinned DIPLO installed: python3 searches/TTS-0138/scripts/<name>.py
import json, numpy as np
import transit.data as d
L=d.load(138588540,'spoc2min')
t=np.asarray(L['t']); f=np.asarray(L['f']); q=np.asarray(L['q'])
ok=np.isfinite(f)&(q==0)
P=29.871853; T0=1703.408327; dur=4.696/24
out={}
for n in [0,1,6,24,31,55]:
    tc=T0+n*P
    sel=ok&(np.abs(t-tc)<2.5)
    tt=t[sel]; ff=f[sel]
    # detrend: fit 2nd order poly excluding nothing (robust-ish median filter 1 d)
    from scipy.ndimage import median_filter
    best=[]
    for sh in np.arange(-1.5,1.5001,0.02):
        c=tc+sh
        inn=np.abs(tt-c)<dur/2*0.8
        oot=(np.abs(tt-c)>dur/2*1.3)&(np.abs(tt-c)<dur/2*1.3+0.6)
        if inn.sum()<30 or oot.sum()<100: best.append((sh,np.nan,np.nan));continue
        cf=np.polyfit(tt[oot]-c,ff[oot],1); r=ff/np.polyval(cf,tt-c)
        dep=(1-r[inn].mean())*1e6; err=np.std(r[oot])*1e6/np.sqrt(inn.sum())
        best.append((sh,dep,dep/err))
    b=np.array(best); i=np.nanargmax(b[:,2])
    out[n]=dict(tc_pred=round(tc,3),best_shift_h=round(b[i,0]*24,1),depth=round(b[i,1]),snr=round(b[i,2],1),
                at_pred=dict(depth=round(b[np.argmin(abs(b[:,0]))][1]),snr=round(b[np.argmin(abs(b[:,0]))][2],1)),
                coverage_frac=round(float(sel.sum())/ (5*720),2))
    print(n,out[n])
json.dump(out,open('searches/TTS-0138/data/timing_scan.json','w'),indent=1)
