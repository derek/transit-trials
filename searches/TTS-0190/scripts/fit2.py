import sys, json, numpy as np
from scipy.optimize import minimize
sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts'); sys.path.insert(0,'/home/user/work/ep')
import bh_gb5 as G
from common import elements
d=dict(np.load('passes_noexs.npz')); n=len(d['t']); t_ref=float(np.mean(d['t']))
def two(d,p1,p2=None):
    M=G.design(d,p1[0],p1[1],p1[2],t_ref)
    if p2 is not None:
        M=np.hstack([M,G.design(d,p2[0],p2[1],p2[2],t_ref)[:,5:]])
    w=1/d['sig']; Mw=M*w[:,None]; yw=d['w']*w
    beta,*_=np.linalg.lstsq(Mw,yw,rcond=None); r=yw-Mw@beta
    return float(r@r),beta,r
# step 1 outer alone, from scratch fit result
fit=json.load(open('fit1.json')); P1,e1=fit['period'],fit['e']
best=None
for ph in np.linspace(0,2*np.pi,24,endpoint=False):
    r=minimize(lambda x:two(d,(np.exp(x[0]),0.98/(1+np.exp(-x[1])),x[2]*np.exp(x[0])/(2*np.pi)))[0],[np.log(P1),np.log(e1/(0.98-e1)),ph],method='Nelder-Mead',options=dict(xatol=1e-8,fatol=1e-8,maxiter=2000))
    if best is None or r.fun<best.fun: best=r
p1=(np.exp(best.x[0]),0.98/(1+np.exp(-best.x[1])),best.x[2]*np.exp(best.x[0])/(2*np.pi))
chi1,beta1,res1=two(d,p1); print('outer alone: P=%.3f e=%.3f chi2=%.1f (n=%d, dof~%d)'%(p1[0],p1[1],chi1,n,n-12))
# step 2 inner periodogram on residuals of outer fit
T=np.ptp(d['t']); 
freqs=np.linspace(1/60,1/3,3000); out=[]
for f in freqs:
    P=1/f; chi=min(two(d,p1,(P,0.0,0.0))[0],1e18); out.append(chi)
out=np.array(out); i=out.argmin(); print('inner circular periodogram best P=%.3f d chi2=%.1f (gain %.1f)'%(1/freqs[i],out[i],chi1-out[i]))
for j in np.argsort(out)[:1]: pass
# list top distinct peaks
order=np.argsort(out); pk=[]
for j in order:
    if all(abs(freqs[j]-freqs[k])>0.002 for k in pk): pk.append(j)
    if len(pk)>=6: break
print('top peaks:',[(round(1/freqs[j],3),round(chi1-out[j],1)) for j in pk])
# step 3 inner fixed to SB2 period/e, free tp
Pi,ei=17.43431,0.29794
bi=None
for ph in np.linspace(0,2*np.pi,24,endpoint=False):
    r=minimize(lambda x:two(d,p1,(Pi,ei,x[0]*Pi/(2*np.pi)))[0],[ph],method='Nelder-Mead')
    if bi is None or r.fun<bi.fun: bi=r
chi2i,beta2,res2=two(d,p1,(Pi,ei,bi.x[0]*Pi/(2*np.pi)))
A,B,F,Gg=beta2[9:13]; print('with SB2-period inner orbit: chi2=%.1f gain=%.1f; inner TI -> a0,incl,node,omega='%(chi2i,chi1-chi2i), elements(A,B,F,Gg))
# null: gain from a random-period inner orbit on shuffled residuals
rng=np.random.default_rng(5); gains=[]
for k in range(60):
    dd=dict(d); idx=rng.permutation(n); dd['w']=d['w']-0  # shuffle residuals among times
    chi,b,rr=two(d,p1); mod=d['w']-rr*d['sig']
    dd['w']=mod+rng.permutation(rr*d['sig'])
    P=rng.uniform(10,30)
    c0=two(dd,p1)[0]; c=min(two(dd,p1,(P,ei,ph*P/(2*np.pi)))[0] for ph in np.linspace(0,2*np.pi,8,endpoint=False))
    gains.append(c0-c)
print('null gain from a random 10-30 d inner orbit on shuffled residuals: median %.1f max %.1f of %d'%(np.median(gains),max(gains),len(gains)))
print('residual rms after outer fit (mas): %.3f ; after inner: %.3f; median sigma %.3f'%(np.sqrt(np.mean((res1*d['sig'])**2)),np.sqrt(np.mean((res2*d['sig'])**2)),np.median(d['sig'])))
print('outer TI -> a0,incl,node,omega', elements(*beta1[5:9]))
json.dump(dict(p1=p1,chi1=chi1,chi2i=chi2i,gains=gains),open('fit2.json','w'))
