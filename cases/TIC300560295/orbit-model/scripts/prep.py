"""Cut every eclipse window out of the 2-min light curve, normalise by a local quadratic fitted outside
eclipse, bin to 6 min. Output: windows.npz"""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import numpy as np, pandas as pd
z=np.load(WORK+'/lc2min.npz'); t,f,e,s=z['t'],z['f'],z['e'],z['s']
pri=pd.read_csv(WORK+'/events_free.csv')
c=np.polyfit(pri.k,pri.tc,1); P=c[0]; oc=pri.tc-np.polyval(c,pri.k)
ks=np.arange(np.floor((t.min()-c[1])/P)-1,np.ceil((t.max()-c[1])/P)+1)
HW=0.45; IN=0.15; NB=3
T,F,E,W=[],[],[],[]; cen=[]; typ=[]; kk=[]; secs=[]
for ty,off in ((0,0.0),(1,0.8105)):
    for k in ks:
        tl=c[1]+(k+off)*P; tc=tl+np.interp(tl,pri.tc,oc)
        w=np.abs(t-tc)<HW
        if w.sum()<0.75*2*HW*720: continue
        tt,ff=t[w],f[w]; inn=np.abs(tt-tc)<IN
        if inn.sum()<0.9*2*IN*720: continue
        o=~inn
        if (tt[o]<tc).sum()<60 or (tt[o]>tc).sum()<60: continue
        p=np.polyfit(tt[o]-tc,ff[o],2); fn=ff/np.polyval(p,tt-tc)
        # 6-min bins over the whole window: scatter from out-of-eclipse bins
        n=(len(tt)//NB)*NB
        tb=tt[:n].reshape(-1,NB); fb=fn[:n].reshape(-1,NB)
        good=(tb[:,-1]-tb[:,0])<(NB*2.2/1440)
        tb=tb.mean(1)[good]; fb=fb.mean(1)[good]
        ob=np.abs(tb-tc)>=IN; sig=np.std(fb[ob])
        ib=~ob
        j=len(cen); cen.append(tc); typ.append(ty); kk.append(int(k)); secs.append(int(np.median(s[w])))
        T.append(tb[ib]); F.append(fb[ib]); E.append(np.full(ib.sum(),sig)); W.append(np.full(ib.sum(),j))
T,F,E,W=map(np.concatenate,(T,F,E,W)); cen=np.array(cen); typ=np.array(typ); kk=np.array(kk); secs=np.array(secs)
o=np.argsort(cen); inv=np.empty_like(o); inv[o]=np.arange(len(o))
np.savez(WORK+'/windows.npz',t=T,f=F,e=E,w=inv[W],cen=cen[o],typ=typ[o],k=kk[o],sec=secs[o],P=P,T0=c[1])
print(len(T),'points',len(cen),'windows',(typ==0).sum(),'pri',(typ==1).sum(),'sec; median err ppt',np.median(E)*1e3)
