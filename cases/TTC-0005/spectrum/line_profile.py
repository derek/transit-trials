import numpy as np, json
from scipy.optimize import least_squares
from ccf import load, c
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
dv=1.0; n=260; vs=np.arange(-n,n+1)*dv
def prep(p,F):
    w,d,_=load(p,F); return w,d
def grid(F):
    w,d=prep('galah',F); wt,t=prep('tpl',F)
    lo=max(w[0],wt[0])+8; hi=min(w[-1],wt[-1])-8
    lw=np.arange(np.log(lo),np.log(hi),dv/c); lam=np.exp(lw)
    a=1-np.interp(lw,np.log(w),np.nan_to_num(d,nan=1)); b=1-np.interp(lw,np.log(wt),np.nan_to_num(t,nan=1))
    m=(np.abs(lam-6562.8)<12)|(np.abs(lam-4861.3)<12)|((lam>7590)&(lam<7700))
    a[m]=0;b[m]=0; a-=a.mean(); b-=b.mean(); return a,b
def xc(a,b):
    return np.array([np.sum(a[max(0,k):len(a)+min(0,k)]*b[max(0,-k):len(b)+min(0,-k)]) for k in range(-n,n+1)])/np.sum(b*b)
def run(inj=None,plot=True):
    res={}
    fig,ax=plt.subplots(2,4,figsize=(17,7))
    for i,F in enumerate("BVRI"):
        a,b=grid(F); cc=xc(a,b); ac=xc(b,b)
        global _ac; _ac=ac
        def comp(v0,sig,amp):
            # template autocorr shifted by v0 and gaussian-broadened by sig
            k=np.exp(-0.5*(np.arange(-80,81)*dv/max(sig,0.3))**2); k/=k.sum()
            return amp*np.interp(vs-v0,vs,np.convolve(ac,k,mode='same'))
        if inj is not None: cc=cc+comp(*inj)
        fitm=np.abs(vs-22)<110
        noise=np.std(cc[np.abs(vs-22)>150]-0)  # far-wing scatter (includes template sidelobes)
        def model(p,N): return sum(comp(*p[3*j:3*j+3]) for j in range(N))+p[-1]
        out={}
        for N,p0s in ((1,[[20,25,0.3,0]]),(2,[[0,5,0.3,45,5,0.3,0]]),(3,[[0,4,0.25,22,8,0.15,45,4,0.25,0],[0,4,0.25,15,15,0.1,45,4,0.25,0],[-5,6,0.2,5,6,0.2,45,5,0.3,0]])):
            best=None
            for p0 in p0s:
                lb=[];ub=[]
                for j in range(N): lb+=[-40,0.3,0]; ub+=[90,40,2]
                lb+=[-0.5];ub+=[0.5]
                r=least_squares(lambda p:(model(p,N)-cc)[fitm]/noise,p0,bounds=(lb,ub))
                if best is None or r.cost<best.cost: best=r
            out[N]=dict(chi2=float(2*best.cost),p=[float(x) for x in best.x])
            ax[0,i].plot(vs[fitm],model(best.x,N)[fitm],label=f'{N} comp',lw=1)
        ax[0,i].plot(vs[fitm],cc[fitm],'k.',ms=3); ax[0,i].set_title(F); ax[0,i].legend(fontsize=7)
        ax[1,i].plot(vs[fitm],(cc-model(np.array(out[2]['p']),2))[fitm],label='resid 2'); ax[1,i].plot(vs[fitm],(cc-model(np.array(out[3]['p']),3))[fitm],label='resid 3'); ax[1,i].legend(fontsize=7)
        res[F]=dict(noise=float(noise),npts=int(fitm.sum()),fits=out)
        if inj is None: print(F,"noise %.4f"%noise)
        for N in out: 
            p=out[N]['p']
            if inj is None: print("  N",N,"chi2 %.0f"%out[N]['chi2'],[("v %.1f sig %.1f amp %.3f"%tuple(p[3*j:3*j+3])) for j in range(N)])
    if plot and inj is None:
        json.dump(res,open('ccf_fit.json','w'),indent=1); fig.savefig('line_profile_fit.png',dpi=90)
    plt.close(fig); return res
if __name__=="__main__":
    import sys
    r0=run()
    d0={F:r0[F]['fits'][2]['chi2']-r0[F]['fits'][3]['chi2'] for F in 'BVRI'}
    out=dict(real_dchi2_by_band=d0,real_dchi2_sum=sum(d0.values()),injections=[])
    print('real',d0,sum(d0.values()))
    for sig in (3.,10.,30.):
        for v in (12.,22.,32.):
            for A in (0.05,0.1,0.15,0.2,0.3):
                r=run(inj=(v,sig,A),plot=False)
                d={F:r[F]['fits'][2]['chi2']-r[F]['fits'][3]['chi2'] for F in 'BVRI'}
                # recovered: a third component within 6 km/s of the injected velocity in at least 3 bands
                rec=sum(any(abs(r[F]['fits'][3]['p'][3*j]-v)<6 and r[F]['fits'][3]['p'][3*j+2]>0.4*A for j in range(3)) for F in 'BVRI')
                out['injections'].append(dict(v=v,sigma=sig,amp=A,dchi2_sum=sum(d.values()),bands_recovered=rec))
                print(v,sig,A,round(sum(d.values())),rec)
    realrec={}
    json.dump(out,open('third_line_injection.json','w'),indent=1)
