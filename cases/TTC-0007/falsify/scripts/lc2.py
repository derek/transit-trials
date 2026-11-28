import numpy as np, sys, json
sys.path.insert(0,'scripts'); from common import *
z=np.load('lc_psf.npz'); info=json.load(open('psfinfo.json'))
def build(P=P0,t0=T0,mask=1.0,arr=None,drop=(3,87)):
    t,f,q,s=z['t'],(z['a'] if arr is None else arr),z['q'],z['s']
    m=(q==0)&np.isfinite(f)&~np.isin(s,drop); t,f,s=t[m],f[m],s[m]
    T=[];F=[];S=[];E=[]
    for sec in np.unique(s):
        k=s==sec; tt=t[k]; med=np.median(f[k]); ff=f[k]/med
        fd=detr(tt,ff,np.abs(phase(tt,P,t0))<mask*D)
        e=1.4826*np.nanmedian(np.abs(fd-1)); ok=np.isfinite(fd)&(np.abs(fd-1)<6*e)
        T.append(tt[ok]);F.append(fd[ok]);S.append(s[k][ok]);E.append(np.full(ok.sum(),e))
    return map(np.concatenate,(T,F,S,E))
if __name__=='__main__':
    t,f,s,e=build(); np.savez('lc_psf_det.npz',t=t,f=f,s=s,e=e)
    x=phase(t); ine=np.abs(x)<0.35*D; oot=(np.abs(x)>D)&(np.abs(x)<5*D); w=1/e**2
    def dep(m):
        a=ine&m; b=oot&m; return np.average(f[b],weights=w[b])-np.average(f[a],weights=w[a]),1/np.sqrt(w[a].sum()),a.sum()
    print('PSF-phot ALL depth %.4f +- %.4f n=%d'%dep(np.ones(len(t),bool)))
    for lab,m in [('30min S1-12',s<=13),('10min S27-39',(s>=27)&(s<=39)),('200s S61-69',(s>=61)&(s<=69)),('200s S87-98',s>=87)]:
        print(lab,'depth %.4f +- %.4f n=%d'%dep(m))
    for sec in np.unique(s):
        d=dep(s==sec); print('S%02d depth %.4f +- %.4f  abs %.2f e/s (target %.0f e/s) pt-sd %.3f'%(sec,d[0],d[1],d[0]*info[str(sec)]['tf'],info[str(sec)]['tf'],e[s==sec][0]))
